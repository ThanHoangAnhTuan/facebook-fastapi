"""
Media model for post service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp, get_current_utc_datetime


class MediaType(str, Enum):
    """Media types"""

    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    DOCUMENT = "document"
    GIF = "gif"
    STICKER = "sticker"
    EMOJI = "emoji"


class PostMedia(BaseDocument):
    """
    Post media model for managing media files
    """

    # Basic information
    post_id = fields.ObjectIdField(required=True)
    uploader_id = fields.ObjectIdField(required=True)

    # Media details
    media_type = fields.StrField(required=True)
    file_name = fields.StrField(required=True)
    file_size = fields.IntField(required=True)  # in bytes
    mime_type = fields.StrField(required=True)

    # File paths and URLs
    file_path = fields.StrField(required=True)
    thumbnail_path = fields.StrField(allow_none=True)
    preview_path = fields.StrField(allow_none=True)
    cdn_url = fields.StrField(allow_none=True)
    thumbnail_url = fields.StrField(allow_none=True)
    preview_url = fields.StrField(allow_none=True)

    # Media dimensions and properties
    width = fields.IntField(allow_none=True)
    height = fields.IntField(allow_none=True)
    duration = fields.FloatField(allow_none=True)  # for video/audio in seconds
    bitrate = fields.IntField(allow_none=True)  # for video/audio
    fps = fields.FloatField(allow_none=True)  # for video

    # Media metadata
    title = fields.StrField(max_length=200, allow_none=True)
    description = fields.StrField(max_length=1000, allow_none=True)
    alt_text = fields.StrField(max_length=500, allow_none=True)
    tags = fields.ListField(fields.StrField(), default=list)

    # Media status
    is_processed = fields.BoolField(default=False)
    processing_status = fields.StrField(
        default="pending"
    )  # "pending", "processing", "completed", "failed"
    processing_error = fields.StrField(allow_none=True)
    processing_started_at = fields.DateTimeField(allow_none=True)
    processing_completed_at = fields.DateTimeField(allow_none=True)

    # Media quality and versions
    quality = fields.StrField(default="original")  # "original", "high", "medium", "low"
    versions = fields.DictField(default=dict)  # Different quality versions

    # Media analytics
    view_count = fields.IntField(default=0)
    download_count = fields.IntField(default=0)
    share_count = fields.IntField(default=0)

    # Media settings
    is_public = fields.BoolField(default=True)
    is_downloadable = fields.BoolField(default=True)
    is_shareable = fields.BoolField(default=True)

    # Content moderation
    is_moderated = fields.BoolField(default=False)
    moderation_status = fields.StrField(allow_none=True)
    moderation_notes = fields.StrField(allow_none=True)
    moderated_by = fields.ObjectIdField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)

    # Media storage
    storage_provider = fields.StrField(
        default="local"
    )  # "local", "aws", "gcp", "azure"
    storage_bucket = fields.StrField(allow_none=True)
    storage_key = fields.StrField(allow_none=True)

    # Media expiration
    expires_at = fields.DateTimeField(allow_none=True)
    is_temporary = fields.BoolField(default=False)

    # Media encryption
    is_encrypted = fields.BoolField(default=False)
    encryption_key = fields.StrField(allow_none=True)

    class Meta:
        collection_name = "post_media"
        indexes = [
            "post_id",
            "uploader_id",
            "media_type",
            "is_processed",
            "processing_status",
            "is_public",
            "expires_at",
            "created_at",
        ]

    def is_image(self) -> bool:
        """Check if media is an image"""
        return self.media_type == MediaType.IMAGE

    def is_video(self) -> bool:
        """Check if media is a video"""
        return self.media_type == MediaType.VIDEO

    def is_audio(self) -> bool:
        """Check if media is audio"""
        return self.media_type == MediaType.AUDIO

    def is_document(self) -> bool:
        """Check if media is a document"""
        return self.media_type == MediaType.DOCUMENT

    def is_gif(self) -> bool:
        """Check if media is a GIF"""
        return self.media_type == MediaType.GIF

    def is_expired(self) -> bool:
        """Check if media has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def start_processing(self):
        """Start media processing"""
        self.processing_status = "processing"
        self.processing_started_at = get_current_utc_datetime()

    def complete_processing(self):
        """Complete media processing"""
        self.processing_status = "completed"
        self.is_processed = True
        self.processing_completed_at = get_current_utc_datetime()

    def fail_processing(self, error: str):
        """Fail media processing"""
        self.processing_status = "failed"
        self.processing_error = error
        self.processing_completed_at = get_current_utc_datetime()

    def set_dimensions(self, width: int, height: int):
        """Set media dimensions"""
        self.width = width
        self.height = height

    def set_duration(self, duration: float):
        """Set media duration"""
        self.duration = duration

    def set_quality(self, quality: str):
        """Set media quality"""
        self.quality = quality

    def add_version(self, quality: str, file_path: str, url: str):
        """Add media version"""
        if not self.versions:
            self.versions = {}
        self.versions[quality] = {
            "file_path": file_path,
            "url": url,
            "created_at": get_current_timestamp(),
        }

    def get_version(self, quality: str) -> dict[str, Any] | None:
        """Get media version"""
        if not self.versions:
            return None
        return self.versions.get(quality)

    def remove_version(self, quality: str):
        """Remove media version"""
        if self.versions and quality in self.versions:
            del self.versions[quality]

    def add_tag(self, tag: str):
        """Add tag to media"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove tag from media"""
        if tag in self.tags:
            self.tags.remove(tag)

    def increment_view(self):
        """Increment view count"""
        self.view_count += 1

    def increment_download(self):
        """Increment download count"""
        self.download_count += 1

    def increment_share(self):
        """Increment share count"""
        self.share_count += 1

    def set_public(self, is_public: bool):
        """Set media as public/private"""
        self.is_public = is_public

    def set_downloadable(self, is_downloadable: bool):
        """Set media as downloadable/not downloadable"""
        self.is_downloadable = is_downloadable

    def set_shareable(self, is_shareable: bool):
        """Set media as shareable/not shareable"""
        self.is_shareable = is_shareable

    def moderate(self, status: str, notes: str, moderated_by: str):
        """Moderate the media"""
        self.is_moderated = True
        self.moderation_status = status
        self.moderation_notes = notes
        self.moderated_by = moderated_by
        self.moderated_at = get_current_utc_datetime()

    def set_temporary(self, duration_hours: int):
        """Set media as temporary"""
        self.is_temporary = True
        self.expires_at = get_current_utc_datetime() + timedelta(hours=duration_hours)

    def make_permanent(self):
        """Make media permanent"""
        self.is_temporary = False
        self.expires_at = None

    def encrypt(self, encryption_key: str):
        """Encrypt media"""
        self.is_encrypted = True
        self.encryption_key = encryption_key

    def decrypt(self):
        """Decrypt media"""
        self.is_encrypted = False
        self.encryption_key = None

    def get_file_size_mb(self) -> float:
        """Get file size in MB"""
        return self.file_size / (1024 * 1024)

    def get_file_size_gb(self) -> float:
        """Get file size in GB"""
        return self.file_size / (1024 * 1024 * 1024)

    def get_aspect_ratio(self) -> float | None:
        """Get aspect ratio"""
        if self.width and self.height:
            return self.width / self.height
        return None

    def get_duration_formatted(self) -> str | None:
        """Get formatted duration"""
        if not self.duration:
            return None

        hours = int(self.duration // 3600)
        minutes = int((self.duration % 3600) // 60)
        seconds = int(self.duration % 60)

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"

    def to_dict(self) -> dict[str, Any]:
        """Convert media to dictionary"""
        return {
            'id': str(self.id),
            'post_id': str(self.post_id),
            'uploader_id': str(self.uploader_id),
            'media_type': self.media_type,
            'file_name': self.file_name,
            'file_size': self.file_size,
            'mime_type': self.mime_type,
            'file_path': self.file_path,
            'thumbnail_path': self.thumbnail_path,
            'preview_path': self.preview_path,
            'cdn_url': self.cdn_url,
            'thumbnail_url': self.thumbnail_url,
            'preview_url': self.preview_url,
            'width': self.width,
            'height': self.height,
            'duration': self.duration,
            'bitrate': self.bitrate,
            'fps': self.fps,
            'title': self.title,
            'description': self.description,
            'alt_text': self.alt_text,
            'tags': self.tags,
            'is_processed': self.is_processed,
            'processing_status': self.processing_status,
            'processing_error': self.processing_error,
            'processing_started_at': (
                self.processing_started_at.isoformat()
                if self.processing_started_at
                else None
            ),
            'processing_completed_at': (
                self.processing_completed_at.isoformat()
                if self.processing_completed_at
                else None
            ),
            'quality': self.quality,
            'versions': self.versions,
            'view_count': self.view_count,
            'download_count': self.download_count,
            'share_count': self.share_count,
            'is_public': self.is_public,
            'is_downloadable': self.is_downloadable,
            'is_shareable': self.is_shareable,
            'is_moderated': self.is_moderated,
            'moderation_status': self.moderation_status,
            'moderation_notes': self.moderation_notes,
            'moderated_by': str(self.moderated_by) if self.moderated_by else None,
            'moderated_at': (
                self.moderated_at.isoformat() if self.moderated_at else None
            ),
            'storage_provider': self.storage_provider,
            'storage_bucket': self.storage_bucket,
            'storage_key': self.storage_key,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'is_temporary': self.is_temporary,
            'is_encrypted': self.is_encrypted,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_post(cls, post_id: str):
        """Find media by post"""
        return cls.find({'post_id': post_id})

    @classmethod
    async def find_by_uploader(cls, uploader_id: str, limit: int = 50, skip: int = 0):
        """Find media by uploader"""
        return cls.find({'uploader_id': uploader_id}).limit(limit).skip(skip)

    @classmethod
    async def find_by_type(cls, media_type: str, limit: int = 50, skip: int = 0):
        """Find media by type"""
        return cls.find({'media_type': media_type}).limit(limit).skip(skip)

    @classmethod
    async def find_processed_media(cls, limit: int = 100):
        """Find processed media"""
        return cls.find({'is_processed': True}).limit(limit)

    @classmethod
    async def find_pending_processing(cls, limit: int = 50):
        """Find media pending processing"""
        return cls.find({'processing_status': 'pending'}).limit(limit)

    @classmethod
    async def find_failed_processing(cls, limit: int = 50):
        """Find media with failed processing"""
        return cls.find({'processing_status': 'failed'}).limit(limit)

    @classmethod
    async def find_expired_media(cls):
        """Find expired media"""
        return cls.find(
            {'expires_at': {'$lte': get_current_utc_datetime()}, 'is_temporary': True}
        )

    @classmethod
    async def find_public_media(cls, limit: int = 100, skip: int = 0):
        """Find public media"""
        return cls.find({'is_public': True}).limit(limit).skip(skip)

    @classmethod
    async def find_trending_media(cls, limit: int = 20):
        """Find trending media based on views"""
        return (
            cls.find({'is_public': True, 'is_processed': True})
            .sort([('view_count', -1)])
            .limit(limit)
        )

    @classmethod
    async def cleanup_expired_media(cls):
        """Clean up expired media"""
        expired_media = await cls.find_expired_media().to_list(None)
        for media in expired_media:
            await media.delete()

        return len(expired_media)

    @classmethod
    async def get_media_stats(cls, post_id: str) -> dict[str, int]:
        """Get media statistics for a post"""
        # This would need to be implemented with MongoDB aggregation
        # This would need to be implemented with MongoDB aggregation
        # For now, return empty dict
        return {}
