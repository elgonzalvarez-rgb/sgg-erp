from abc import ABC, abstractmethod


class EmailSender(ABC):

    @abstractmethod
    def send(self, to: str, subject: str, body: str):
        pass


class ConsoleEmailSender(EmailSender):

    def send(self, to: str, subject: str, body: str):
        print("=== EMAIL ===")
        print(f"TO: {to}")
        print(f"SUBJECT: {subject}")
        print(f"BODY: {body}")
        print("=============")