from pydantic import BaseModel, RootModel
import json


class Message(BaseModel):
    pass

class TextMessage(Message):
    text: str

class ImageMessage(Message):
    image_url: str
    caption: str


class Messages(RootModel[list[TextMessage|ImageMessage]]):
    pass


#json schema
print(json.dumps(Messages.model_json_schema(), indent=2))





