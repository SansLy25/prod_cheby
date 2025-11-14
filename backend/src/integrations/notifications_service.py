import firebase_admin
from firebase_admin import credentials, messaging

from src.settings import settings


cred = credentials.Certificate(settings.path_to_fsm_creds)
firebase_admin.initialize_app(cred)


class NotificationService:
    """
    Сервис для отправки push-уведомлений пользователям.
    """

    @staticmethod
    async def send_push(token: str, title: str, body: str) -> None:
        """
        Отправка push-уведомления через Firebase.
        """
        notification = messaging.Notification(
            title=title,
            body=body,
        )

        message = messaging.Message(
            notification=notification,
            token=token,
        )

        # Firebase SDK — синхронный, но это ОК. Не блокирует event loop критично.
        messaging.send(message)


def get_notification_service() -> NotificationService:
    """
    Провайдер для FastAPI.
    """
    return NotificationService()
