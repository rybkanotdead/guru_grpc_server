from pydantic import BaseModel, Field
from typing import Optional


class TimestampModel(BaseModel):
    """Timestamp representation model"""
    seconds: int = Field(description="Seconds since epoch")
    nanos: int = Field(description="Nanoseconds component")


class ImageModel(BaseModel):
    """Image data model for internal storage"""
    image_id: str = Field(description="Unique image identifier")
    title: str = Field(description="Image title or description")
    created_at: TimestampModel = Field(description="Creation timestamp")
    image_data: bytes = Field(description="Binary image data")

    class Config:
        arbitrary_types_allowed = True
