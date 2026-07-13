class EventDispatcher:

    def __init__(self):

        self.subscribers = []

    def register(
        self,
        subscriber,
    ):

        self.subscribers.append(
            subscriber
        )

    def dispatch(
        self,
        event,
    ):

        for subscriber in self.subscribers:

            subscriber.handle(event)