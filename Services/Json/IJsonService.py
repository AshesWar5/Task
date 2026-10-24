from abc import ABC, abstractmethod

from pydantic import BaseModel


class IJsonService(ABC):
    @abstractmethod
    def convert_to_json(self, data: BaseModel) -> str:
        raise NotImplementedError

    @abstractmethod
    def convert_to_object(self, data: str, model: BaseModel) -> BaseModel:
        raise NotImplementedError