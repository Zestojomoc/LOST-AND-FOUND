from .models import ActivityLog


def log_activity(user, action, description=''):
    """Utility to create an activity log entry."""
    ActivityLog.objects.create(
        user=user if user and user.is_authenticated else None,
        action=action,
        description=description,
    )
