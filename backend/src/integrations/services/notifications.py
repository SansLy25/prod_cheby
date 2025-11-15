from firebase_admin import messaging


class NotificationService:
    @staticmethod
    async def send_push(token: str, body: str, title: str = "T-trip") -> None:
        message = messaging.Message(
            data={"title": title, "body": body},
            token=token,
        )

        messaging.send(message)

