from typing import Annotated, List, Literal, Optional, Union

from pydantic import BaseModel, Field

# --- Shared Models ---


class Metadata(BaseModel):
    display_phone_number: str
    phone_number_id: str


class Profile(BaseModel):
    name: str


class Contact(BaseModel):
    profile: Profile
    wa_id: str


# --- Message Type Models ---


class TextObject(BaseModel):
    body: str


class AudioObject(BaseModel):
    id: str
    mime_type: Optional[str] = None
    sha256: Optional[str] = None


class ImageObject(BaseModel):
    id: str
    mime_type: Optional[str] = None
    sha256: Optional[str] = None
    caption: Optional[str] = None


class DocumentObject(BaseModel):
    id: str
    mime_type: Optional[str] = None
    sha256: Optional[str] = None
    filename: Optional[str] = None


class VideoObject(BaseModel):
    id: str
    mime_type: Optional[str] = None
    sha256: Optional[str] = None
    caption: Optional[str] = None


# --- Message Models for Discriminated Union ---


class BaseMessage(BaseModel):
    from_: str = Field(..., alias="from")
    id: str
    timestamp: str
    type: str


class TextMessage(BaseMessage):
    type: Literal["text"] = "text"
    text: TextObject


class AudioMessage(BaseMessage):
    type: Literal["audio"] = "audio"
    audio: AudioObject


class ImageMessage(BaseMessage):
    type: Literal["image"] = "image"
    image: ImageObject


class DocumentMessage(BaseMessage):
    type: Literal["document"] = "document"
    document: DocumentObject


class VideoMessage(BaseMessage):
    type: Literal["video"] = "video"
    video: VideoObject


MessageUnion = Union[
    TextMessage, AudioMessage, ImageMessage, DocumentMessage, VideoMessage
]

DiscriminatedMessageUnion = Annotated[
    Union[TextMessage, AudioMessage, ImageMessage, DocumentMessage, VideoMessage],
    Field(discriminator="type"),
]

# --- Value, Change, Entry, and Webhook Payload Models ---


class Value(BaseModel):
    messaging_product: str
    metadata: Metadata
    contacts: Optional[List[Contact]] = None
    messages: Optional[List[DiscriminatedMessageUnion]] = None


class Change(BaseModel):
    value: Value
    field: str


class Entry(BaseModel):
    id: str
    changes: List[Change]


class WebhookPayload(BaseModel):
    object: str
    entry: List[Entry]
