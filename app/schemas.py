"""Request/response models for the JSON API."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    bar_enrolment_no: str = Field(default="", max_length=64)
    state_bar: str = Field(default="", max_length=80)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    bar_enrolment_no: str
    state_bar: str


class MatterIn(BaseModel):
    title: str = Field(default="Untitled matter", max_length=200)
    state: str = Field(default="", max_length=80)
    court_level: str = Field(default="", max_length=80)
    side: str = Field(default="defence")
    offence_date: str = Field(default="", max_length=20)
    narrative: str = Field(default="", max_length=100_000)

    @field_validator("side")
    @classmethod
    def _side(cls, v: str) -> str:
        if v not in {"defence", "complainant"}:
            raise ValueError("side must be 'defence' or 'complainant'")
        return v


class MatterPatch(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    state: str | None = Field(default=None, max_length=80)
    court_level: str | None = Field(default=None, max_length=80)
    side: str | None = None
    offence_date: str | None = Field(default=None, max_length=20)
    narrative: str | None = Field(default=None, max_length=100_000)

    @field_validator("side")
    @classmethod
    def _side(cls, v: str | None) -> str | None:
        if v is not None and v not in {"defence", "complainant"}:
            raise ValueError("side must be 'defence' or 'complainant'")
        return v


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    filename: str
    kind: str
    content_type: str
    size_bytes: int
    has_text: bool = False
    created_at: datetime


class AnalysisOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    version: int
    status: str
    error: str
    model: str
    prompt_version: str
    output: dict
    sources: list
    verification: dict
    is_demo: bool
    input_tokens: int
    output_tokens: int
    duration_ms: int
    created_at: datetime


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    role: str
    content: str
    sources: list
    model: str
    created_at: datetime


class MatterSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    side: str
    state: str
    status: str
    updated_at: datetime


class MatterOut(MatterSummary):
    court_level: str
    offence_date: str
    narrative: str
    created_at: datetime
    documents: list[DocumentOut] = []
    latest_analysis: AnalysisOut | None = None  # latest completed analysis
    active_job: AnalysisOut | None = None  # analysis currently pending/running, if any
    messages: list[MessageOut] = []


class ChatIn(BaseModel):
    question: str = Field(min_length=2, max_length=8000)
