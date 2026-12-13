from pydantic import BaseModel, ConfigDict
from typing import Optional

class MunicipalityCreate(BaseModel):
    name: str

class WardCreate(BaseModel):
    municipality_id: int
    ward_number: int
    name: str

class ServiceCreate(BaseModel):
    municipality_id: int
    ward_id: Optional[int] = None
    title: str
    description: str
    required_documents: Optional[str] = None
    fee: Optional[str] = None
    source: Optional[str] = None

class ServiceOut(ServiceCreate):
    id: int
    verified: bool
    model_config = ConfigDict(from_attributes=True)

class NoticeCreate(BaseModel):
    municipality_id: int
    ward_id: Optional[int] = None
    title: str
    body: str

class NoticeOut(NoticeCreate):
    id: int
    published: bool
    model_config = ConfigDict(from_attributes=True)

class ChatQuestion(BaseModel):
    question: str
    municipality_id: int
    ward_id: Optional[int] = None
