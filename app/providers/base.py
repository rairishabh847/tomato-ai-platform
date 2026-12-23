from abc import ABC, abstractmethod
class ProviderError(Exception):
    pass
class BaseProvider(ABC):
    name: str
    @abstractmethod
    async def chat(self, payload: dict) -> dict: ...
