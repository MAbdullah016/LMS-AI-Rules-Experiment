from apps.backend.user_authentication.domain.application.interfaces.message_data import MessageDataInterface


class MessageBoundaries:

    @classmethod
    def output_boundary(cls, message: str):
        return MessageDataInterface(message=message)