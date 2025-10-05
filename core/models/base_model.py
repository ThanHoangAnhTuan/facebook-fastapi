"""
Base document model for MongoDB using uMongo
Provides common fields and methods for all documents
"""

from typing import Any

from bson import ObjectId
from umongo import Document, fields

from core.utils import get_current_utc_datetime


class BaseDocument(Document):
    """
    Base document class that all models inherit from
    Provides common fields: id, created_at, updated_at, is_deleted, metadata, version, created_by, updated_by
    """

    # Timestamps
    created_at = fields.DateTimeField(default=get_current_utc_datetime)
    updated_at = fields.DateTimeField(default=get_current_utc_datetime)

    # Audit trail - track who created and updated
    created_by = fields.ObjectIdField(allow_none=True)
    updated_by = fields.ObjectIdField(allow_none=True)

    # Version control for optimistic locking
    version = fields.IntField(default=1)

    # Soft delete
    is_deleted = fields.BoolField(default=False)
    deleted_at = fields.DateTimeField(allow_none=True)
    deleted_by = fields.ObjectIdField(allow_none=True)

    # Metadata for additional flexible data
    metadata = fields.DictField(default=dict)

    class Meta:
        abstract = True

    def pre_update(self, updated_by: str | ObjectId | None = None):
        """Hook called before update"""
        self.updated_at = get_current_utc_datetime()
        self.version += 1
        if updated_by:
            self.updated_by = (
                ObjectId(updated_by) if isinstance(updated_by, str) else updated_by
            )

    def soft_delete(self, deleted_by: str | ObjectId | None = None):
        """Soft delete the document"""
        self.is_deleted = True
        self.deleted_at = get_current_utc_datetime()
        if deleted_by:
            self.deleted_by = (
                ObjectId(deleted_by) if isinstance(deleted_by, str) else deleted_by
            )

    def restore(self):
        """Restore a soft-deleted document"""
        self.is_deleted = False
        self.deleted_at = None
        self.deleted_by = None

    def set_metadata(self, key: str, value: Any):
        """Set a metadata value"""
        if not self.metadata:
            self.metadata = {}
        self.metadata[key] = value

    def get_metadata(self, key: str, default: Any = None) -> Any:
        """Get a metadata value"""
        if not self.metadata:
            return default
        return self.metadata.get(key, default)

    def remove_metadata(self, key: str):
        """Remove a metadata key"""
        if self.metadata and key in self.metadata:
            del self.metadata[key]

    def to_dict(self) -> dict[str, Any]:
        """Convert document to dictionary"""
        result = self.dump()
        if '_id' in result:
            result['id'] = str(result.pop('_id'))
        return result

    def to_public_dict(self) -> dict[str, Any]:
        """
        Convert to public dictionary, excluding internal/sensitive fields
        Override in subclasses to exclude additional sensitive fields
        """
        data = self.to_dict()
        # Remove internal fields
        internal_fields = [
            'is_deleted',
            'deleted_at',
            'deleted_by',
            'metadata',
            'created_by',
            'updated_by',
            'version',
        ]
        for field in internal_fields:
            data.pop(field, None)
        return data

    @classmethod
    async def find_by_id(cls, doc_id: str | ObjectId):
        """Find document by ID"""
        if isinstance(doc_id, str):
            doc_id = ObjectId(doc_id)
        return await cls.find_one({'_id': doc_id, 'is_deleted': False})

    @classmethod
    async def find_all(cls, query: dict | None = None, include_deleted: bool = False):
        """Find all documents matching query"""
        if query is None:
            query = {}
        if not include_deleted:
            query['is_deleted'] = False
        return cls.find(query)

    @classmethod
    async def count_documents(
        cls, query: dict | None = None, include_deleted: bool = False
    ):
        """Count documents matching query"""
        if query is None:
            query = {}
        if not include_deleted:
            query['is_deleted'] = False
        return await cls.count(query)

    async def save(self, updated_by: str | ObjectId | None = None, *args, **kwargs):
        """Override save to update timestamp and version"""
        self.updated_at = get_current_utc_datetime()
        self.version += 1
        if updated_by:
            self.updated_by = (
                ObjectId(updated_by) if isinstance(updated_by, str) else updated_by
            )
        return await super().commit(*args, **kwargs)

    async def delete(self, soft: bool = True, deleted_by: str | ObjectId | None = None):
        """
        Delete document (soft delete by default)
        Set soft=False for hard delete
        """
        if soft:
            self.soft_delete(deleted_by=deleted_by)
            await self.save()
        else:
            await super().delete()

    def __repr__(self) -> str:
        """String representation of the document"""
        return f"<{self.__class__.__name__}(id={self.id})>"
