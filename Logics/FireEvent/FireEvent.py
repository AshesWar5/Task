from typing import Callable, Coroutine


class FireEvent:
    def __init__(self):
        self.listeners: list[Callable[..., Coroutine[..., ..., ...]]] = []

    def subscribe(self, event: Callable[..., Coroutine[..., ..., ...]]):
        if event not in self.listeners:
            self.listeners.append(event)

    def unsubscribe(self, event: Callable[..., Coroutine[..., ..., ...]]):
        if event in self.listeners:
            self.listeners.remove(event)

    def clear(self):
        self.listeners.clear()

    async def send(self, **kwargs):
        # A copy so that a listener can unsubscribe during sending.
        for event in list(self.listeners):
            await event(**kwargs)