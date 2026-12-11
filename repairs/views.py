from uuid import uuid4

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from accounts.roles import is_handler

from .forms import TicketNoteForm, TicketSubmissionForm, TicketVersionForm
from .guards import handle_locked_database
from .models import NOTE_LIMIT
from .queries import ticket_history, ticket_list_page, tickets_reported_by, tickets_visible_to
from .services import (
    TicketWriteConflict, TicketWriteUnavailable, append_progress, claim_ticket,
    confirm_closed, create_ticket, ensure_ticket_action_allowed, return_for_repair, submit_result,
)


TICKET_ACTIONS = {
    'progress': (TicketNoteForm, append_progress, '处理进度已更新。'),
    'submit-result': (TicketNoteForm, submit_result, '已提交验收，请报修人确认。'),
    'close': (TicketVersionForm, confirm_closed, '工单已关闭。'),
    'return': (TicketNoteForm, return_for_repair, '已退回原负责人继续处理。'),
}


_handle_locked_write = handle_locked_database()
_handle_locked_read = handle_locked_database(
    heading='页面暂时不可用',
    message='数据库暂时繁忙，请稍后刷新重试。',
)


@never_cache
@_handle_locked_write
@login_required
@require_http_methods(['GET', 'HEAD', 'POST'])
def submit_repair(request):
    form = TicketSubmissionForm(request.POST) if request.method == 'POST' else TicketSubmissionForm(
        initial={'submission_id': uuid4()},
    )
    if request.method == 'POST' and form.is_valid():
        try:
            ticket = create_ticket(reporter=request.user, **form.cleaned_data)
        except TicketWriteUnavailable:
            form.add_error(None, '暂时无法提交报修，请稍后重试。')
            return render(request, 'repairs/submit.html', {'form': form}, status=503)
        except TicketWriteConflict:
            form.add_error(None, '这份表单已提交。请重新打开报修表单，再填写另一张工单。')
            return render(request, 'repairs/submit.html', {
                'form': form,
                'fresh_submit_url': reverse('submit-repair'),
            }, status=409)
        messages.success(request, f'报修已提交。工单 #{ticket.pk}，状态：{ticket.get_status_display()}。')
        return redirect('home')
    return render(request, 'repairs/submit.html', {'form': form})


@never_cache
@_handle_locked_read
@login_required
@require_safe
def my_tickets(request):
    page = ticket_list_page(tickets_reported_by(request.user), request.GET.get('page'))
    return render(request, 'repairs/my_tickets.html', {'page': page, 'tickets': page.object_list})


@never_cache
@_handle_locked_read
@login_required
@require_safe
def ticket_detail(request, ticket_id):
    handler = is_handler(request.user)
    visible = tickets_visible_to(request.user, include_handler_queues=handler)
    ticket = visible.select_related('assignee').filter(pk=ticket_id).first()
    if ticket is None:
        return render(request, 'repairs/ticket_unavailable.html', status=404)
    events, latest_progress = ticket_history(ticket)
    return render(request, 'repairs/ticket_detail.html', {
        'ticket': ticket, 'is_handler': handler, 'events': events, 'latest_progress': latest_progress,
        'note_limit': NOTE_LIMIT,
    })


@never_cache
@_handle_locked_write
@login_required
@require_POST
def claim_repair(request, ticket_id):
    if not is_handler(request.user):
        raise PermissionDenied
    form = TicketVersionForm(request.POST)
    if not form.is_valid():
        return render(request, 'repairs/claim_error.html', {
            'message': '接单请求缺少有效的工单版本，请重新打开待接单工单。',
        }, status=400)
    try:
        claim_ticket(ticket_id=ticket_id, handler=request.user, expected_version=form.cleaned_data['version'])
    except TicketWriteConflict:
        return render(request, 'repairs/claim_error.html', {
            'message': '工单已变化或不可接单，请刷新待接单列表。',
        }, status=409)
    except TicketWriteUnavailable:
        return render(request, 'repairs/claim_error.html', {
            'message': '暂时无法接单，请稍后重试。',
        }, status=503)
    messages.success(request, '接单成功。')
    return redirect('handler-assigned')


@never_cache
@_handle_locked_write
@login_required
@require_POST
def update_ticket(request, ticket_id, operation):
    form_class, write, success_message = TICKET_ACTIONS[operation]
    try:
        ensure_ticket_action_allowed(ticket_id=ticket_id, actor=request.user, operation=operation)
    except PermissionDenied:
        return render(request, 'repairs/ticket_action_error.html', {
            'message': '你无权执行这项工单操作。',
        }, status=403)
    form = form_class(request.POST)
    valid = form.is_valid()
    draft_content = form.cleaned_data.get('content')
    draft_truncated = False
    if not valid and draft_content is None and 'content' in form.fields:
        raw_content = request.POST.get('content', '')
        if raw_content.strip() and len(raw_content) > NOTE_LIMIT:
            draft_content = raw_content[:NOTE_LIMIT]
            draft_truncated = True
    recovery = {
        'draft_content': draft_content,
        'draft_truncated': draft_truncated,
        'note_limit': NOTE_LIMIT,
        'detail_url': reverse('ticket-detail', args=[ticket_id]),
    }
    if not valid:
        return render(request, 'repairs/ticket_action_error.html', {**recovery, 'form': form}, status=400)

    fields = form.cleaned_data.copy()
    version = fields.pop('version')
    try:
        write(ticket_id=ticket_id, actor=request.user, expected_version=version, **fields)
    except PermissionDenied:
        return render(request, 'repairs/ticket_action_error.html', {
            'message': '你无权执行这项工单操作。',
        }, status=403)
    except TicketWriteConflict:
        return render(request, 'repairs/ticket_action_error.html', {
            **recovery, 'message': '工单已变化，请刷新详情后再试。',
        }, status=409)
    except TicketWriteUnavailable:
        return render(request, 'repairs/ticket_action_error.html', {
            **recovery, 'message': '暂时无法更新工单，请稍后重试。',
        }, status=503)
    messages.success(request, success_message)
    return redirect('ticket-detail', ticket_id=ticket_id)

