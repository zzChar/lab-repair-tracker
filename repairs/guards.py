from functools import wraps

from django.db import OperationalError
from django.shortcuts import render

from .services import is_sqlite_lock_error


def handle_locked_database(
    *,
    heading='工单操作未完成',
    message='暂时无法更新工单，请稍后重试。',
):
    """在身份解析与视图执行外层仅捕获 SQLite 锁超时并返回 503，其余异常继续抛出。"""
    def decorator(view):
        @wraps(view)
        def guarded(request, *args, **kwargs):
            try:
                return view(request, *args, **kwargs)
            except OperationalError as error:
                if not is_sqlite_lock_error(error):
                    raise
                return render(request, 'repairs/ticket_action_error.html', {
                    'heading': heading,
                    'message': message,
                }, status=503)
        return guarded
    return decorator
