from .models import Notification

class NotificationService:
    @staticmethod
    def notify_user(*, recipient, title: str, message: str, severity: str = "INFO", category: str = "CLINICAL", resource_type: str = "", resource_id: str = ""):
        return Notification.objects.create(
            recipient=recipient, title=title, message=message, severity=severity,
            category=category, resource_type=resource_type, resource_id=str(resource_id) if resource_id else "",
        )
