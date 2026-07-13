from app.communications.email_service import (
    EmailService,
)


class EmailSender:

    def send(

        self,

        to: str,

        subject: str,

        body: str,

    ):

        EmailService.send(

            to,

            subject,

            body,

        )