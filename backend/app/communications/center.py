from sqlalchemy.orm import Session

from app.services.notification_service import NotificationService

from app.communications.email.sender import (
    EmailSender,
)


class CommunicationCenter:

    def __init__(
        self,
        db: Session,
    ):

        self.db = db

        self.notification = NotificationService(
            db
        )

        self.email = EmailSender()

    # ==========================================
    # MÉTODO PRINCIPAL
    # ==========================================

    def send(

        self,

        usuario,

        titulo: str,

        mensaje: str,

        tipo: str = "INFO",

        enviar_email: bool = True,

    ):

        # -------------------------------
        # Notificación interna
        # -------------------------------

        self.notification.notificar(

            usuario_id=usuario.id,

            titulo=titulo,

            mensaje=mensaje,

            tipo=tipo,

        )

        # -------------------------------
        # Email
        # -------------------------------

        if (

            enviar_email

            and usuario.correo

        ):

            self.email.send(

                to=usuario.correo,

                subject=titulo,

                body=mensaje,

            )