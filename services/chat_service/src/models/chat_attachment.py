from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class AttachmentType(str, Enum):
    """Attachment types"""

    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    DOCUMENT = "document"
    LOCATION = "location"
    CONTACT = "contact"
    LINK = "link"
    POLL = "poll"
    STICKER = "sticker"
    GIF = "gif"
    VOICE_MESSAGE = "voice_message"
    VIDEO_MESSAGE = "video_message"
    FILE = "file"


class AttachmentStatus(str, Enum):
    """Attachment status"""

    UPLOADING = "uploading"
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"
    DELETED = "deleted"


class ChatAttachment(BaseDocument):
    """
    Chat attachment model for managing file attachments in messages
    """

    # Basic information
    message_id = fields.ObjectIdField(required=True, help_text="Message ID")
    conversation_id = fields.ObjectIdField(required=True, help_text="Conversation ID")
    attachment_type = fields.StrField(
        required=True, choices=AttachmentType, help_text="Type of attachment"
    )
    status = fields.StrField(
        choices=AttachmentStatus,
        default=AttachmentStatus.UPLOADING,
        help_text="Attachment status",
    )

    # File information
    filename = fields.StrField(required=True, help_text="Original filename")
    original_filename = fields.StrField(
        required=True, help_text="Original filename before processing"
    )
    file_extension = fields.StrField(required=True, help_text="File extension")
    mime_type = fields.StrField(required=True, help_text="MIME type")
    file_size = fields.IntField(required=True, help_text="File size in bytes")

    # Storage information
    storage_provider = fields.StrField(required=True, help_text="Storage provider")
    storage_bucket = fields.StrField(help_text="Storage bucket name")
    storage_path = fields.StrField(required=True, help_text="Storage path/key")
    storage_url = fields.StrField(help_text="Public URL to access the file")
    cdn_url = fields.StrField(help_text="CDN URL for faster access")

    # Media metadata
    width = fields.IntField(help_text="Image/video width in pixels")
    height = fields.IntField(help_text="Image/video height in pixels")
    duration = fields.FloatField(help_text="Video/audio duration in seconds")
    bitrate = fields.IntField(help_text="Video/audio bitrate")
    fps = fields.FloatField(help_text="Video frames per second")
    has_audio = fields.BoolField(default=False, help_text="Whether video has audio")

    # Thumbnails and previews
    thumbnail_url = fields.StrField(help_text="Thumbnail image URL")
    preview_url = fields.StrField(help_text="Preview image URL")
    preview_text = fields.StrField(help_text="Preview text for links")

    # Content information
    title = fields.StrField(help_text="Attachment title")
    description = fields.StrField(help_text="Attachment description")
    caption = fields.StrField(help_text="Attachment caption")
    alt_text = fields.StrField(help_text="Alt text for accessibility")

    # Location information (for location attachments)
    latitude = fields.FloatField(help_text="Latitude coordinate")
    longitude = fields.FloatField(help_text="Longitude coordinate")
    address = fields.StrField(help_text="Location address")
    place_name = fields.StrField(help_text="Place name")

    # Contact information (for contact attachments)
    contact_name = fields.StrField(help_text="Contact name")
    contact_phone = fields.StrField(help_text="Contact phone number")
    contact_email = fields.StrField(help_text="Contact email")
    contact_avatar_url = fields.StrField(help_text="Contact avatar URL")

    # Link information (for link attachments)
    link_url = fields.StrField(help_text="Link URL")
    link_domain = fields.StrField(help_text="Link domain")
    link_title = fields.StrField(help_text="Link title")
    link_description = fields.StrField(help_text="Link description")
    link_image_url = fields.StrField(help_text="Link preview image URL")
    link_favicon_url = fields.StrField(help_text="Link favicon URL")

    # Poll information (for poll attachments)
    poll_question = fields.StrField(help_text="Poll question")
    poll_options = fields.ListField(
        fields.StrField(), default=list, help_text="Poll options"
    )
    poll_type = fields.StrField(help_text="Poll type (single/multiple)")
    poll_allow_multiple = fields.BoolField(
        default=False, help_text="Whether poll allows multiple choices"
    )
    poll_votes = fields.DictField(default=dict, help_text="Poll votes by option")
    poll_total_votes = fields.IntField(default=0, help_text="Total poll votes")
    poll_expires_at = fields.DateTimeField(help_text="Poll expiration timestamp")

    # Processing information
    processing_job_id = fields.StrField(help_text="Processing job ID")
    processing_errors = fields.ListField(
        fields.StrField(), default=list, help_text="Processing errors"
    )
    processing_metadata = fields.DictField(
        default=dict, help_text="Processing metadata"
    )

    # Security and access
    is_encrypted = fields.BoolField(
        default=False, help_text="Whether attachment is encrypted"
    )
    encryption_key_id = fields.StrField(help_text="Encryption key ID")
    access_token = fields.StrField(help_text="Access token for private attachments")
    password_protected = fields.BoolField(
        default=False, help_text="Whether attachment is password protected"
    )

    # Moderation
    moderation_status = fields.StrField(
        default="pending", help_text="Content moderation status"
    )
    moderation_score = fields.FloatField(help_text="Moderation confidence score")
    moderation_flags = fields.ListField(
        fields.StrField(), default=list, help_text="Moderation flags"
    )
    is_safe = fields.BoolField(default=True, help_text="Whether content is safe")

    # Usage tracking
    download_count = fields.IntField(default=0, help_text="Number of downloads")
    view_count = fields.IntField(default=0, help_text="Number of views")
    share_count = fields.IntField(default=0, help_text="Number of shares")
    last_accessed = fields.DateTimeField(help_text="Last access timestamp")

    # Expiration
    expires_at = fields.DateTimeField(help_text="Attachment expiration timestamp")
    auto_delete = fields.BoolField(
        default=False, help_text="Whether to auto-delete after expiration"
    )

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "chat_attachments"
        indexes = [
            "message_id",
            "conversation_id",
            "attachment_type",
            "status",
            "storage_provider",
            "moderation_status",
            "expires_at",
            ("message_id", "attachment_type"),
            ("conversation_id", "attachment_type"),
            ("attachment_type", "status"),
            ("storage_provider", "status"),
        ]

    def get_file_size_mb(self) -> float:
        """Get file size in MB"""
        return self.file_size / (1024 * 1024)

    def get_file_size_gb(self) -> float:
        """Get file size in GB"""
        return self.file_size / (1024 * 1024 * 1024)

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

    def is_image(self) -> bool:
        """Check if attachment is an image"""
        return self.attachment_type == AttachmentType.IMAGE

    def is_video(self) -> bool:
        """Check if attachment is a video"""
        return self.attachment_type == AttachmentType.VIDEO

    def is_audio(self) -> bool:
        """Check if attachment is audio"""
        return self.attachment_type == AttachmentType.AUDIO

    def is_document(self) -> bool:
        """Check if attachment is a document"""
        return self.attachment_type == AttachmentType.DOCUMENT

    def is_location(self) -> bool:
        """Check if attachment is a location"""
        return self.attachment_type == AttachmentType.LOCATION

    def is_contact(self) -> bool:
        """Check if attachment is a contact"""
        return self.attachment_type == AttachmentType.CONTACT

    def is_link(self) -> bool:
        """Check if attachment is a link"""
        return self.attachment_type == AttachmentType.LINK

    def is_poll(self) -> bool:
        """Check if attachment is a poll"""
        return self.attachment_type == AttachmentType.POLL

    def is_voice_message(self) -> bool:
        """Check if attachment is a voice message"""
        return self.attachment_type == AttachmentType.VOICE_MESSAGE

    def is_video_message(self) -> bool:
        """Check if attachment is a video message"""
        return self.attachment_type == AttachmentType.VIDEO_MESSAGE

    def is_media(self) -> bool:
        """Check if attachment is media (image, video, audio)"""
        return self.attachment_type in [
            AttachmentType.IMAGE,
            AttachmentType.VIDEO,
            AttachmentType.AUDIO,
        ]

    def is_expired(self) -> bool:
        """Check if attachment has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def mark_as_uploaded(self):
        """Mark attachment as uploaded"""
        self.status = AttachmentStatus.UPLOADED

    def mark_as_processing(self, job_id: str):
        """Mark attachment as processing"""
        self.status = AttachmentStatus.PROCESSING
        self.processing_job_id = job_id

    def mark_as_processed(self, metadata: dict[str, Any] | None = None):
        """Mark attachment as processed"""
        self.status = AttachmentStatus.PROCESSED
        if metadata:
            self.processing_metadata = metadata

    def mark_as_failed(self, error: str):
        """Mark attachment as failed"""
        self.status = AttachmentStatus.FAILED
        self.add_processing_error(error)

    def add_processing_error(self, error: str):
        """Add processing error"""
        if error not in self.processing_errors:
            self.processing_errors.append(error)

    def clear_processing_errors(self):
        """Clear all processing errors"""
        self.processing_errors = []

    def add_poll_vote(self, user_id: ObjectId, option_index: int):
        """Add vote to poll"""
        if not self.is_poll():
            return False

        option_key = str(option_index)
        if option_key not in self.poll_votes:
            self.poll_votes[option_key] = []

        if user_id not in self.poll_votes[option_key]:
            self.poll_votes[option_key].append(user_id)
            self.poll_total_votes += 1
            return True
        return False

    def remove_poll_vote(self, user_id: ObjectId, option_index: int):
        """Remove vote from poll"""
        if not self.is_poll():
            return False

        option_key = str(option_index)
        if option_key in self.poll_votes and user_id in self.poll_votes[option_key]:
            self.poll_votes[option_key].remove(user_id)
            self.poll_total_votes -= 1
            return True
        return False

    def get_poll_results(self) -> dict[str, Any]:
        """Get poll results"""
        if not self.is_poll():
            return {}

        results = {}
        for i, option in enumerate(self.poll_options):
            option_key = str(i)
            vote_count = len(self.poll_votes.get(option_key, []))
            results[option] = {
                'index': i,
                'votes': vote_count,
                'percentage': (
                    (vote_count / self.poll_total_votes * 100)
                    if self.poll_total_votes > 0
                    else 0
                ),
            }

        return results

    def is_poll_expired(self) -> bool:
        """Check if poll has expired"""
        if not self.is_poll() or not self.poll_expires_at:
            return False
        return get_current_utc_datetime() > self.poll_expires_at

    def increment_download_count(self):
        """Increment download count"""
        self.download_count += 1
        self.last_accessed = get_current_utc_datetime()

    def increment_view_count(self):
        """Increment view count"""
        self.view_count += 1
        self.last_accessed = get_current_utc_datetime()

    def increment_share_count(self):
        """Increment share count"""
        self.share_count += 1

    def set_moderation_result(
        self, status: str, score: float, flags: list[str], is_safe: bool
    ):
        """Set content moderation result"""
        self.moderation_status = status
        self.moderation_score = score
        self.moderation_flags = flags
        self.is_safe = is_safe

    def is_moderated(self) -> bool:
        """Check if attachment has been moderated"""
        return self.moderation_status != "pending"

    def is_approved(self) -> bool:
        """Check if attachment is approved by moderation"""
        return self.moderation_status == "approved"

    def is_rejected(self) -> bool:
        """Check if attachment is rejected by moderation"""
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
                'encryption_key_id',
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
        data['is_media'] = self.is_media()

        # Add poll results if it's a poll
        if self.is_poll():
            data['poll_results'] = self.get_poll_results()
            data['is_poll_expired'] = self.is_poll_expired()

        return data
