from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib

from app.config.settings import settings


class EmailService:

    def enviar(
        self,
        destinatarios: list[str],
        asunto: str,
        html: str,
    ) -> bool:

        if not settings.SMTP_USER:

            print()
            print("===================================")
            print("EMAIL DESHABILITADO")
            print(asunto)
            print(destinatarios)
            print("===================================")
            print()

            return True

        mensaje = MIMEMultipart("alternative")

        mensaje["Subject"] = asunto

        mensaje["From"] = settings.SMTP_FROM

        mensaje["To"] = ",".join(
            destinatarios
        )

        mensaje.attach(
            MIMEText(
                html,
                "html",
            )
        )

        servidor = smtplib.SMTP(
            settings.SMTP_HOST,
            settings.SMTP_PORT,
        )

        servidor.starttls()

        servidor.login(
            settings.SMTP_USER,
            settings.SMTP_PASSWORD,
        )

        servidor.sendmail(

            settings.SMTP_FROM,

            destinatarios,

            mensaje.as_string(),

        )

        servidor.quit()

        return True