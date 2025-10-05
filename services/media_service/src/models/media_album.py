from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class AlbumType(str, Enum):
    """Album types"""

    USER = "user"
    POST = "post"
    EVENT = "event"
    COLLECTION = "collection"
    SHARED = "shared"


class AlbumStatus(str, Enum):
    """Album status"""

    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"
    PRIVATE = "private"


class AlbumVisibility(str, Enum):
    """Album visibility levels"""

    PUBLIC = "public"
    FRIENDS = "friends"
    PRIVATE = "private"
    UNLISTED = "unlisted"


class MediaAlbum(BaseDocument):
    """
    Media album model for organizing and grouping media files
    """

    # Basic information
    name = fields.StrField(required=True, help_text="Album name")
    description = fields.StrField(help_text="Album description")
    slug = fields.StrField(help_text="URL-friendly album identifier")

    # Album type and category
    album_type = fields.StrField(
        required=True, choices=AlbumType, help_text="Type of album"
    )
    category = fields.StrField(help_text="Album category")
    tags = fields.ListField(fields.StrField(), default=list, help_text="Album tags")

    # Ownership and permissions
    owner_id = fields.ObjectIdField(required=True, help_text="User who owns the album")
    collaborators = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Users who can edit the album"
    )
    viewers = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Users who can view the album"
    )

    # Album settings
    status = fields.StrField(
        choices=AlbumStatus, default=AlbumStatus.ACTIVE, help_text="Album status"
    )
    visibility = fields.StrField(
        choices=AlbumVisibility,
        default=AlbumVisibility.PRIVATE,
        help_text="Album visibility",
    )
    is_featured = fields.BoolField(default=False, help_text="Whether album is featured")
    is_pinned = fields.BoolField(default=False, help_text="Whether album is pinned")

    # Media files
    media_files = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Media file IDs in this album"
    )
    media_count = fields.IntField(default=0, help_text="Total number of media files")
    total_size = fields.IntField(
        default=0, help_text="Total size of all media files in bytes"
    )

    # Cover and thumbnails
    cover_media_id = fields.ObjectIdField(help_text="Cover media file ID")
    cover_url = fields.StrField(help_text="Cover image URL")
    thumbnail_url = fields.StrField(help_text="Album thumbnail URL")

    # Organization
    sort_order = fields.StrField(
        default="created_at", help_text="Default sort order for media"
    )
    sort_direction = fields.StrField(
        default="desc", help_text="Sort direction (asc/desc)"
    )
    custom_order = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Custom media order"
    )

    # Sharing and collaboration
    share_token = fields.StrField(help_text="Share token for album sharing")
    allow_comments = fields.BoolField(
        default=True, help_text="Whether comments are allowed"
    )
    allow_downloads = fields.BoolField(
        default=False, help_text="Whether downloads are allowed"
    )
    allow_sharing = fields.BoolField(
        default=True, help_text="Whether sharing is allowed"
    )

    # Usage tracking
    view_count = fields.IntField(default=0, help_text="Number of album views")
    download_count = fields.IntField(default=0, help_text="Number of album downloads")
    share_count = fields.IntField(default=0, help_text="Number of album shares")
    comment_count = fields.IntField(default=0, help_text="Number of comments")
    last_accessed = fields.DateTimeField(help_text="Last access timestamp")

    # Related entities
    post_id = fields.ObjectIdField(help_text="Associated post ID")
    event_id = fields.ObjectIdField(help_text="Associated event ID")
    group_id = fields.ObjectIdField(help_text="Associated group ID")

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    # Expiration
    expires_at = fields.DateTimeField(help_text="Album expiration timestamp")

    class Meta:
        collection = "media_albums"
        indexes = [
            "owner_id",
            "album_type",
            "status",
            "visibility",
            "is_featured",
            "is_pinned",
            "post_id",
            "event_id",
            "group_id",
            "expires_at",
            ("owner_id", "album_type"),
            ("status", "visibility"),
            ("owner_id", "status"),
            ("album_type", "created_at"),
            ("visibility", "created_at"),
        ]

    def add_media_file(self, media_id: ObjectId):
        """Add media file to album"""
        if media_id not in self.media_files:
            self.media_files.append(media_id)
            self.media_count = len(self.media_files)

    def remove_media_file(self, media_id: ObjectId):
        """Remove media file from album"""
        if media_id in self.media_files:
            self.media_files.remove(media_id)
            self.media_count = len(self.media_files)

            # Remove from custom order if present
            if media_id in self.custom_order:
                self.custom_order.remove(media_id)

            # Update cover if it was the removed media
            if self.cover_media_id == media_id:
                self.cover_media_id = None
                self.cover_url = None

    def set_cover_media(self, media_id: ObjectId, cover_url: str):
        """Set cover media for album"""
        if media_id in self.media_files:
            self.cover_media_id = media_id
            self.cover_url = cover_url

    def reorder_media(self, media_ids: list[ObjectId]):
        """Reorder media files in album"""
        # Validate that all media IDs are in the album
        if set(media_ids).issubset(set(self.media_files)):
            self.custom_order = media_ids

    def get_media_order(self) -> list[ObjectId]:
        """Get ordered list of media files"""
        if self.custom_order:
            # Return custom order, filtering out any media not in the album
            return [mid for mid in self.custom_order if mid in self.media_files]
        else:
            # Return default order (will be sorted by service layer)
            return self.media_files

    def add_collaborator(self, user_id: ObjectId):
        """Add collaborator to album"""
        if user_id not in self.collaborators:
            self.collaborators.append(user_id)

    def remove_collaborator(self, user_id: ObjectId):
        """Remove collaborator from album"""
        if user_id in self.collaborators:
            self.collaborators.remove(user_id)

    def add_viewer(self, user_id: ObjectId):
        """Add viewer to album"""
        if user_id not in self.viewers:
            self.viewers.append(user_id)

    def remove_viewer(self, user_id: ObjectId):
        """Remove viewer from album"""
        if user_id in self.viewers:
            self.viewers.remove(user_id)

    def is_owner(self, user_id: ObjectId) -> bool:
        """Check if user is the owner"""
        return self.owner_id == user_id

    def is_collaborator(self, user_id: ObjectId) -> bool:
        """Check if user is a collaborator"""
        return user_id in self.collaborators

    def is_viewer(self, user_id: ObjectId) -> bool:
        """Check if user is a viewer"""
        return user_id in self.viewers

    def can_edit(self, user_id: ObjectId) -> bool:
        """Check if user can edit the album"""
        return self.is_owner(user_id) or self.is_collaborator(user_id)

    def can_view(self, user_id: ObjectId) -> bool:
        """Check if user can view the album"""
        if self.visibility == AlbumVisibility.PUBLIC:
            return True
        elif self.visibility == AlbumVisibility.PRIVATE:
            return self.is_owner(user_id) or self.is_viewer(user_id)
        # Add more complex visibility logic
        return False

    def get_total_size_mb(self) -> float:
        """Get total size in MB"""
        return self.total_size / (1024 * 1024)

    def get_total_size_gb(self) -> float:
        """Get total size in GB"""
        return self.total_size / (1024 * 1024 * 1024)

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

    def increment_comment_count(self):
        """Increment comment count"""
        self.comment_count += 1

    def decrement_comment_count(self):
        """Decrement comment count"""
        if self.comment_count > 0:
            self.comment_count -= 1

    def is_expired(self) -> bool:
        """Check if album has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def archive(self):
        """Archive the album"""
        self.status = AlbumStatus.ARCHIVED

    def unarchive(self):
        """Unarchive the album"""
        self.status = AlbumStatus.ACTIVE

    def pin(self):
        """Pin the album"""
        self.is_pinned = True

    def unpin(self):
        """Unpin the album"""
        self.is_pinned = False

    def feature(self):
        """Feature the album"""
        self.is_featured = True

    def unfeature(self):
        """Unfeature the album"""
        self.is_featured = False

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
            exclude_fields=['collaborators', 'viewers', 'share_token', 'analytics_data']
        )

        # Add computed fields
        data['total_size_mb'] = self.get_total_size_mb()
        data['is_expired'] = self.is_expired()

        return data
