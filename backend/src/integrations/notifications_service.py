import firebase_admin
from firebase_admin import credentials, messaging

from src.settings import settings


cred = credentials.Certificate(settings.path_to_fsm_creds)
firebase_admin.initialize_app(cred)


class NotificationService:
    @staticmethod
    async def send_push(token: str, body: str, title: str = "T-trip") -> None:
        notification = messaging.Notification(
            title=title,
            body=body,
        )

        message = messaging.Message(
            notification=notification,
            token=token,
        )

        messaging.send(message)


def get_notification_service() -> NotificationService:
    return NotificationService()
