from __future__ import annotations

from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib

from app.config.settings import settings


class PurchaseOrderMailer:
    def send(
        self,
        *,
        to: str,
        cc: list[str],
        subject: str,
        html: str,
        pdf_content: bytes,
        pdf_filename: str,
    ) -> str:
        recipients = [to, *cc]

        if not settings.SMTP_USER:
            print("=" * 68)
            print("SGG ERP - EMAIL SIMULADO (SMTP no configurado)")
            print(f"PARA: {to}")
            print(f"CC: {', '.join(cc) if cc else '—'}")
            print(f"ASUNTO: {subject}")
            print(f"ADJUNTO: {pdf_filename}")
            print("=" * 68)
            return "SIMULADO"

        message = MIMEMultipart("mixed")
        message["Subject"] = subject
        message["From"] = settings.SMTP_FROM or settings.SMTP_USER
        message["To"] = to

        if cc:
            message["Cc"] = ", ".join(cc)

        alternative = MIMEMultipart("alternative")
        alternative.attach(
            MIMEText(html, "html", "utf-8")
        )
        message.attach(alternative)

        attachment = MIMEApplication(
            pdf_content,
            _subtype="pdf",
        )
        attachment.add_header(
            "Content-Disposition",
            "attachment",
            filename=pdf_filename,
        )
        message.attach(attachment)

        with smtplib.SMTP(
            settings.SMTP_HOST,
            settings.SMTP_PORT,
            timeout=30,
        ) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(
                settings.SMTP_USER,
                settings.SMTP_PASSWORD,
            )
            server.sendmail(
                message["From"],
                recipients,
                message.as_string(),
            )

        return "ENVIADO"
