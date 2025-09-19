from .base import *
from typing import TYPE_CHECKING, List, Optional
from pydantic import BaseModel, Field


if TYPE_CHECKING:
    from .user_auth import User


class GeneratedImage(Base):
    __tablename__ = "generated_images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    prompt = Column(Text, nullable=False)
    s3_url = Column(Text, nullable=False)
    fal_url = Column(Text)  # Existing field
    created_at = Column(TIMESTAMP, default=datetime.utcnow)


class GeneratedImageCreateSchema(BaseModel):
    id: int = Field(..., example="12")
    username: str = Field(..., example="admin")
    room_length: str = Field(..., example="15.0")
    room_breadth: str = Field(..., example="12.0")
    room_type: str = Field(..., example="Living Room")
    adjective: str = Field(..., example="Cozy")
    style: str = Field(..., example="Modern")
    primary_color: str = Field(..., example="Beige")
    wood_finish: str = Field(..., example="Oak")
    wall_color: str = Field(..., example="White")
    tile_type: str = Field(..., example="Marble")
    num_images: int = Field(..., example=1)  # Changed from str to int
    additional_prompt: str = Field(..., example="Add warm lighting and minimal furniture.")

    class Config:
        from_attributes = True  # or orm_mode = True

class GeneratedImageGetAllSchema(BaseModel):
    id: int = Field(..., example=12)
    username: str = Field(..., example="admin")
    
    class Config:
        from_attributes = True


class GeneratedImageGetAllResponse(BaseModel):
    s3_url: List[str] = Field(None, example="https://example.com/image.jpg")  # Fixed incorrect usage of Column
    prompt: List[datetime] = Field(..., example="2023-01-01T00:00:00Z")  # Fixed incorrect usage of Column
    status: List[int] = Field(..., example=1)

    class Config:
        from_attributes = True