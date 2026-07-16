from fastapi_mail import FastMail, ConnectionConfig, MessageSchema, MessageType
from src.books.config import Config
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

mail_config = ConnectionConfig(
    MAIL_USERNAME = Config.MAIL_USERNAME,
    MAIL_PASSWORD = Config.MAIL_PASSWORD,

    MAIL_FROM = Config.MAIL_FROM,
    MAIL_FROM_NAME = Config.MAIL_FROM_NAME,

    MAIL_SERVER = Config.MAIL_SERVER,
    MAIL_PORT = Config.MAIL_PORT,  # 587 | 465 | 1025
    
    MAIL_STARTTLS = Config.MAIL_STARTTLS,
    MAIL_SSL_TLS = Config.MAIL_SSL_TLS,
    
    
    USE_CREDENTIALS = Config.USE_CREDENTIALS,
    VALIDATE_CERTS = Config.VALIDATE_CERTS,  # to check if the mail server's SSL certificate is valid

    TEMPLATE_FOLDER = Path(BASE_DIR, 'templates') # to send HTML emails

    #MAIL_DEBUG = 0,  # outputs detailed connection logs in terminal.
    #SUPPRESS_SEND = 0,  # no emails are actually sent.
)


mail = FastMail(mail_config)

def create_message_for_mail(
    recipients: list[str], subject: str, body: str
) -> MessageSchema:
    
    message = MessageSchema(
        recipients = recipients,
        subject = subject,
        body = body,
        subtype = MessageType.html
    )

    return message