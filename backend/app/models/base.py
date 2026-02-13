"""
CodeQuest AI - Base Document Models
====================================
Base classes and mixins for MongoDB documents using Beanie ODM.
"""

from datetime import datetime
from typing import Optional, Any
from beanie import Document, PydanticObjectId
from pydantic import Field


class TimestampMixin:
    """Mixin that adds created_at and updated_at timestamps."""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class SoftDeleteMixin:
    """Mixin for soft delete functionality."""
    is_deleted: bool = Field(default=False)
    deleted_at: Optional[datetime] = Field(default=None)


class BaseDocument(Document, TimestampMixin):
    """
    Abstract base document class for all MongoDB documents.
    
    All models should inherit from this class to ensure consistency.
    Provides common fields, timestamps, and utility methods.
    """
    
    class Settings:
        use_revision = True  # Enable optimistic locking
        validate_on_save = True  # Validate documents before saving
    
    def update_timestamp(self) -> None:
        """Update the updated_at timestamp."""
        self.updated_at = datetime.utcnow()
    
    async def save_with_timestamp(self, *args, **kwargs):
        """Save document with automatic timestamp update."""
        self.update_timestamp()
        return await self.save(*args, **kwargs)
    
    def to_dict(self) -> dict[str, Any]:
        """Convert document to dictionary."""
        data = self.model_dump()
        # Convert ObjectId to string for JSON serialization
        if "_id" in data and data["_id"]:
            data["id"] = str(data["_id"])
        return data
    
    @property
    def id_str(self) -> str:
        """Return string representation of the document ID."""
        return str(self.id) if self.id else ""
    
    def __repr__(self) -> str:
        """String representation of the document."""
