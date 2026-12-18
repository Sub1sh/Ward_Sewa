
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


# Common configuration for database response models
class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# Municipality Schemas
class MunicipalityCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)


class MunicipalityOut(BaseSchema):
    id: int
    name: str


# Ward Schemas
class WardCreate(BaseModel):
    municipality_id: int = Field(..., gt=0)
    ward_number: int = Field(..., ge=1)
    name: str = Field(..., min_length=2, max_length=150)


class WardOut(BaseSchema):
    id: int
    municipality_id: int
    ward_number: int
    name: str


# Service Schemas
class ServiceCreate(BaseModel):
    municipality_id: int = Field(..., gt=0)
    ward_id: Optional[int] = Field(default=None, gt=0)
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=5)
    required_documents: Optional[str] = None
    fee: Optional[str] = None
    source: Optional[str] = None


class ServiceOut(ServiceCreate, BaseSchema):
    id: int
    verified: bool


# Notice Schemas
class NoticeCreate(BaseModel):
    municipality_id: int = Field(..., gt=0)
    ward_id: Optional[int] = Field(default=None, gt=0)
    title: str = Field(..., min_length=3, max_length=200)
    body: str = Field(..., min_length=5)


class NoticeOut(NoticeCreate, BaseSchema):
    id: int
    published: bool


# Chatbot Schemas
class ChatQuestion(BaseModel):
    question: str = Field(..., min_length=2, max_length=2000)
    municipality_id: int = Field(..., gt=0)
    ward_id: Optional[int] = Field(default=None, gt=0)


class ChatAnswer(BaseModel):
    answer: str
    sources: list[str] = []
