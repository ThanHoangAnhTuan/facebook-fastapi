from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp, get_current_utc_datetime


class MediaType(str, Enum):
    """Media file types"""

    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    DOCUMENT = "document"
    ARCHIVE = "archive"
    OTHER = "other"


class MediaStatus(str, Enum):
    """Media processing status"""

    UPLOADING = "uploading"
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"
    DELETED = "deleted"


class MediaVisibility(str, Enum):
    """Media visibility levels"""

    PUBLIC = "public"
    FRIENDS = "friends"
    PRIVATE = "private"
    UNLISTED = "unlisted"


class MediaFile(BaseDocument):
    """
    Media file model for storing and managing uploaded media files
    """

    # Basic information
    filename = fields.StrField(required=True, help_text="Original filename")
    original_filename = fields.StrField(
        required=True, help_text="Original filename before processing"
    )
    file_extension = fields.StrField(required=True, help_text="File extension")
    mime_type = fields.StrField(required=True, help_text="MIME type of the file")
    file_size = fields.IntField(required=True, help_text="File size in bytes")

    # Media type and category
    media_type = fields.StrField(
        required=True, choices=MediaType, help_text="Type of media"
    )
    category = fields.StrField(
        help_text="Media category (e.g., profile_picture, post_image)"
    )
    tags = fields.ListField(fields.StrField(), default=list, help_text="Media tags")

    # Upload information
    uploader_id = fields.ObjectIdField(
        required=True, help_text="User who uploaded the file"
    )
    upload_session_id = fields.StrField(help_text="Upload session identifier")
    upload_source = fields.StrField(help_text="Source of upload (web, mobile, api)")

    # File storage
    storage_provider = fields.StrField(
        required=True, help_text="Storage provider (s3, gcs, local)"
    )
    storage_bucket = fields.StrField(help_text="Storage bucket name")
    storage_path = fields.StrField(required=True, help_text="Storage path/key")
    storage_url = fields.StrField(help_text="Public URL to access the file")
    cdn_url = fields.StrField(help_text="CDN URL for faster access")

    # File processing
    status = fields.StrField(
        required=True,
        choices=MediaStatus,
        default=MediaStatus.UPLOADING,
        help_text="Processing status",
    )
    processing_job_id = fields.StrField(help_text="Processing job identifier")
    processing_errors = fields.ListField(
        fields.StrField(), default=list, help_text="Processing error messages"
    )

    # Media metadata
    width = fields.IntField(help_text="Image/video width in pixels")
    height = fields.IntField(help_text="Image/video height in pixels")
    duration = fields.FloatField(help_text="Video/audio duration in seconds")
    bitrate = fields.IntField(help_text="Video/audio bitrate")
    fps = fields.FloatField(help_text="Video frames per second")
    color_space = fields.StrField(help_text="Color space (RGB, CMYK, etc.)")
    has_audio = fields.BoolField(
        default=False, help_text="Whether video has audio track"
    )

    # Thumbnails and variants
    thumbnail_url = fields.StrField(help_text="Thumbnail image URL")
    preview_url = fields.StrField(help_text="Preview image URL")
    variants = fields.DictField(
        default=dict, help_text="Different size/quality variants"
    )

    # Security and access
    visibility = fields.StrField(
        choices=MediaVisibility,
        default=MediaVisibility.PRIVATE,
        help_text="Media visibility",
    )
    access_token = fields.StrField(help_text="Access token for private media")
    password_protected = fields.BoolField(
        default=False, help_text="Whether media is password protected"
    )
    password_hash = fields.StrField(help_text="Hashed password for protected media")

    # Usage tracking
    download_count = fields.IntField(default=0, help_text="Number of downloads")
    view_count = fields.IntField(default=0, help_text="Number of views")
    share_count = fields.IntField(default=0, help_text="Number of shares")
    last_accessed = fields.DateTimeField(help_text="Last access timestamp")

    # Content moderation
    moderation_status = fields.StrField(
        default="pending", help_text="Content moderation status"
    )
    moderation_score = fields.FloatField(
        help_text="Content moderation confidence score"
    )
    moderation_flags = fields.ListField(
        fields.StrField(), default=list, help_text="Moderation flags"
    )
    is_safe = fields.BoolField(default=True, help_text="Whether content is safe")

    # Expiration and cleanup
    expires_at = fields.DateTimeField(help_text="Expiration timestamp")
    auto_delete = fields.BoolField(
        default=False, help_text="Whether to auto-delete after expiration"
    )

    # Related entities
    post_id = fields.ObjectIdField(help_text="Associated post ID")
    comment_id = fields.ObjectIdField(help_text="Associated comment ID")
    album_id = fields.ObjectIdField(help_text="Associated album ID")

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "media_files"
        indexes = [
            "uploader_id",
            "media_type",
            "status",
            "visibility",
            "upload_session_id",
            "storage_provider",
            "post_id",
            "comment_id",
            "album_id",
            "expires_at",
            "moderation_status",
            ("uploader_id", "media_type"),
            ("status", "created_at"),
            ("visibility", "created_at"),
            ("media_type", "file_size"),
            ("uploader_id", "status"),
        ]

    def get_file_size_mb(self) -> float:
        """Get file size in MB"""
        return self.file_size / (1024 * 1024)

    def get_file_size_gb(self) -> float:
        """Get file size in GB"""
        return self.file_size / (1024 * 1024 * 1024)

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

    def get_aspect_ratio(self) -> float | None:
        """Get aspect ratio for images/videos"""
        if self.width and self.height:
            return self.width / self.height
        return None

    def is_landscape(self) -> bool:
        """Check if image/video is landscape"""
        return self.width and self.height and self.width > self.height

    def is_portrait(self) -> bool:
        """Check if image/video is portrait"""
        return self.width and self.height and self.height > self.width

    def is_square(self) -> bool:
        """Check if image/video is square"""
        return self.width and self.height and self.width == self.height

    def get_duration_formatted(self) -> str | None:
        """Get formatted duration string"""
        if not self.duration:
            return None

        hours = int(self.duration // 3600)
        minutes = int((self.duration % 3600) // 60)
        seconds = int(self.duration % 60)

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"

    def is_expired(self) -> bool:
        """Check if media has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def is_accessible_by(self, user_id: ObjectId) -> bool:
        """Check if user can access this media"""
        if self.visibility == MediaVisibility.PUBLIC:
            return True
        elif self.visibility == MediaVisibility.PRIVATE:
            return self.uploader_id == user_id
        # Add more complex access logic based on friends, groups, etc.
        return False

    def increment_view_count(self):
        """Increment view count and update last accessed"""
        self.view_count += 1
        self.last_accessed = get_current_utc_datetime()

    def increment_download_count(self):
        """Increment download count"""
        self.download_count += 1

    def increment_share_count(self):
        """Increment share count"""
        self.share_count += 1

    def add_processing_error(self, error: str):
        """Add processing error"""
        if error not in self.processing_errors:
            self.processing_errors.append(error)

    def clear_processing_errors(self):
        """Clear all processing errors"""
        self.processing_errors = []

    def set_processing_status(self, status: MediaStatus, job_id: str | None = None):
        """Set processing status and job ID"""
        self.status = status
        if job_id:
            self.processing_job_id = job_id

    def add_variant(
        self,
        name: str,
        url: str,
        width: int | None = None,
        height: int | None = None,
    ):
        """Add media variant"""
        if not self.variants:
            self.variants = {}

        self.variants[name] = {
            "url": url,
            "width": width,
            "height": height,
            "created_at": get_current_timestamp(),
        }

    def get_variant(self, name: str) -> dict[str, Any] | None:
        """Get media variant by name"""
        return self.variants.get(name) if self.variants else None

    def get_available_variants(self) -> list[str]:
        """Get list of available variant names"""
        return list(self.variants.keys()) if self.variants else []

    def set_moderation_result(
        self, status: str, score: float, flags: list[str], is_safe: bool
    ):
        """Set content moderation result"""
        self.moderation_status = status
        self.moderation_score = score
        self.moderation_flags = flags
        self.is_safe = is_safe

    def is_moderated(self) -> bool:
        """Check if media has been moderated"""
        return self.moderation_status != "pending"

    def is_approved(self) -> bool:
        """Check if media is approved by moderation"""
        return self.moderation_status == "approved"

    def is_rejected(self) -> bool:
        """Check if media is rejected by moderation"""
        return self.moderation_status == "rejected"

    def set_analytics_data(self, key: str, value: Any):
        """Set analytics data"""
        if not self.analytics_data:
            self.analytics_data = {}
        self.analytics_data[key] = value

    def get_analytics_data(self, key: str, default: Any = None) -> Any:
        """Get analytics data"""
        return self.analytics_data.get(key, default) if self.analytics_data else default

    def to_public_dict(self) -> dict[str, Any]:
        """Convert to public dictionary, excluding sensitive information"""
        data = self.to_dict(
            exclude_fields=[
                'storage_path',
                'access_token',
                'password_hash',
                'processing_errors',
                'moderation_flags',
                'analytics_data',
            ]
        )

        # Add computed fields
        data['file_size_mb'] = self.get_file_size_mb()
        data['aspect_ratio'] = self.get_aspect_ratio()
        data['duration_formatted'] = self.get_duration_formatted()
        data['is_expired'] = self.is_expired()

        return data
