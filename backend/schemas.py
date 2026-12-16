from pydantic import BaseModel, ConfigDict, Field, field_validator
import math


class PromptCreate(BaseModel):
    title: str
    category: str
    content: str
    embedding: list[float] | None = Field(
        default=None,
        min_length=384,
        max_length=384
    )

    @field_validator("embedding")
    @classmethod
    def validate_embedding(cls, value):
        if value is None:
            return value

        if not all(math.isfinite(number) for number in value):
            raise ValueError(
                "Embedding must contain only finite numbers"
            )

        return value


class PromptPinUpdate(BaseModel):
    is_pinned: bool

class PromptRenameUpdate(BaseModel):
    title: str

class UserCreate(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=30,
        pattern=r"^[A-Za-z0-9_]+$"
    )

    password: str = Field(
        min_length=12
    )

class UserResponse(BaseModel):
    id: int
    username: str

    model_config = ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    username: str
    password: str


class SemanticSearchRequest(BaseModel):
    embedding: list[float] = Field(
        min_length=384,
        max_length=384
    )
    limit: int = Field(default=10, ge=1, le=50)

    @field_validator("embedding")
    @classmethod
    def validate_embedding(cls, values):
        if not all(math.isfinite(value) for value in values):
            raise ValueError("Embedding values must be finite")

        return values