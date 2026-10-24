from pydantic import BaseModel

from Services.Json.IJsonService import IJsonService


class JsonService(IJsonService):
    def convert_to_json(self, data: BaseModel) -> str:
        return data.model_dump_json()

    def convert_to_object(self, data: str, model: BaseModel) -> BaseModel:
        return model.parse_raw(data)