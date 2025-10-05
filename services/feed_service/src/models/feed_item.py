from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class FeedItemType(str, Enum):
    """Feed item types"""

    POST = "post"
    COMMENT = "comment"
    SHARE = "share"
    LIKE = "like"
    FOLLOW = "follow"
    EVENT = "event"
    GROUP_JOIN = "group_join"
    PAGE_LIKE = "page_like"
    MEDIA_UPLOAD = "media_upload"
    STATUS_UPDATE = "status_update"
    CHECK_IN = "check_in"
    POLL = "poll"
    STORY = "story"
    REEL = "reel"
    LIVE = "live"
    AD = "ad"
    SPONSORED = "sponsored"


class FeedItemStatus(str, Enum):
    """Feed item status"""

    ACTIVE = "active"
    HIDDEN = "hidden"
    DELETED = "deleted"
    ARCHIVED = "archived"
    MODERATED = "moderated"
    FLAGGED = "flagged"
    SPAM = "spam"


class FeedItemPriority(str, Enum):
    """Feed item priority"""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"
    PROMOTED = "promoted"


class FeedItem(BaseDocument):
    """
    Feed item model for individual items in feeds
    """

    # Basic information
    feed_id = fields.ObjectIdField(required=True, help_text="Feed ID")
    item_type = fields.StrField(
        required=True, choices=FeedItemType, help_text="Type of feed item"
    )
    status = fields.StrField(
        choices=FeedItemStatus, default=FeedItemStatus.ACTIVE, help_text="Item status"
    )
    priority = fields.StrField(
        choices=FeedItemPriority,
        default=FeedItemPriority.NORMAL,
        help_text="Item priority",
    )

    # Content information
    title = fields.StrField(help_text="Item title")
    content = fields.StrField(help_text="Item content")
    summary = fields.StrField(help_text="Item summary")
    content_language = fields.StrField(default="en", help_text="Content language")

    # Source information
    source_type = fields.StrField(
        required=True, help_text="Source type (post, comment, etc.)"
    )
    source_id = fields.ObjectIdField(required=True, help_text="Source entity ID")
    source_user_id = fields.ObjectIdField(required=True, help_text="Source user ID")
    source_metadata = fields.DictField(default=dict, help_text="Source metadata")

    # Content metadata
    content_metadata = fields.DictField(default=dict, help_text="Content metadata")
    media_attachments = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Media attachment IDs"
    )
    hashtags = fields.ListField(fields.StrField(), default=list, help_text="Hashtags")
    mentions = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Mentioned user IDs"
    )
    tags = fields.ListField(fields.StrField(), default=list, help_text="Content tags")

    # Engagement metrics
    like_count = fields.IntField(default=0, help_text="Number of likes")
    comment_count = fields.IntField(default=0, help_text="Number of comments")
    share_count = fields.IntField(default=0, help_text="Number of shares")
    view_count = fields.IntField(default=0, help_text="Number of views")
    click_count = fields.IntField(default=0, help_text="Number of clicks")
    engagement_score = fields.FloatField(default=0.0, help_text="Engagement score")

    # Algorithmic scoring
    relevance_score = fields.FloatField(default=0.0, help_text="Relevance score")
    quality_score = fields.FloatField(default=0.0, help_text="Quality score")
    freshness_score = fields.FloatField(default=0.0, help_text="Freshness score")
    popularity_score = fields.FloatField(default=0.0, help_text="Popularity score")
    personalization_score = fields.FloatField(
        default=0.0, help_text="Personalization score"
    )
    final_score = fields.FloatField(default=0.0, help_text="Final algorithmic score")

    # Timing information
    published_at = fields.DateTimeField(
        required=True, help_text="Publication timestamp"
    )
    scheduled_at = fields.DateTimeField(help_text="Scheduled publication time")
    expires_at = fields.DateTimeField(help_text="Expiration timestamp")
    last_updated_at = fields.DateTimeField(help_text="Last update timestamp")

    # Feed positioning
    position = fields.IntField(help_text="Position in feed")
    is_pinned = fields.BoolField(default=False, help_text="Whether item is pinned")
    is_featured = fields.BoolField(default=False, help_text="Whether item is featured")
    is_trending = fields.BoolField(default=False, help_text="Whether item is trending")
    is_sponsored = fields.BoolField(
        default=False, help_text="Whether item is sponsored"
    )

    # User interaction
    user_interactions = fields.DictField(
        default=dict, help_text="User interaction data"
    )
    is_liked_by_user = fields.BoolField(
        default=False, help_text="Whether user liked this item"
    )
    is_shared_by_user = fields.BoolField(
        default=False, help_text="Whether user shared this item"
    )
    is_bookmarked_by_user = fields.BoolField(
        default=False, help_text="Whether user bookmarked this item"
    )
    is_hidden_by_user = fields.BoolField(
        default=False, help_text="Whether user hid this item"
    )

    # Content moderation
    moderation_status = fields.StrField(
        default="pending", help_text="Content moderation status"
    )
    moderation_score = fields.FloatField(help_text="Moderation confidence score")
    moderation_flags = fields.ListField(
        fields.StrField(), default=list, help_text="Moderation flags"
    )
    is_safe = fields.BoolField(default=True, help_text="Whether content is safe")
    age_restricted = fields.BoolField(
        default=False, help_text="Whether content is age restricted"
    )

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    # Related entities
    related_post_id = fields.ObjectIdField(help_text="Related post ID")
    related_comment_id = fields.ObjectIdField(help_text="Related comment ID")
    related_user_id = fields.ObjectIdField(help_text="Related user ID")
    related_group_id = fields.ObjectIdField(help_text="Related group ID")
    related_event_id = fields.ObjectIdField(help_text="Related event ID")
    related_page_id = fields.ObjectIdField(help_text="Related page ID")

    class Meta:
        collection = "feed_items"
        indexes = [
            "feed_id",
            "item_type",
            "status",
            "priority",
            "source_type",
            "source_id",
            "source_user_id",
            "published_at",
            "scheduled_at",
            "expires_at",
            "position",
            "is_pinned",
            "is_featured",
            "is_trending",
            "is_sponsored",
            "moderation_status",
            "related_post_id",
            "related_comment_id",
            "related_user_id",
            "related_group_id",
            "related_event_id",
            "related_page_id",
            ("feed_id", "status"),
            ("feed_id", "published_at"),
            ("feed_id", "position"),
            ("source_type", "source_id"),
            ("source_user_id", "published_at"),
            ("status", "priority"),
            ("published_at", "status"),
            ("final_score", "published_at"),
        ]

    def increment_like_count(self):
        """Increment like count"""
        self.like_count += 1
        self.update_engagement_score()

    def decrement_like_count(self):
        """Decrement like count"""
        if self.like_count > 0:
            self.like_count -= 1
            self.update_engagement_score()

    def increment_comment_count(self):
        """Increment comment count"""
        self.comment_count += 1
        self.update_engagement_score()

    def decrement_comment_count(self):
        """Decrement comment count"""
        if self.comment_count > 0:
            self.comment_count -= 1
            self.update_engagement_score()

    def increment_share_count(self):
        """Increment share count"""
        self.share_count += 1
        self.update_engagement_score()

    def decrement_share_count(self):
        """Decrement share count"""
        if self.share_count > 0:
            self.share_count -= 1
            self.update_engagement_score()

    def increment_view_count(self):
        """Increment view count"""
        self.view_count += 1

    def increment_click_count(self):
        """Increment click count"""
        self.click_count += 1

    def update_engagement_score(self):
        """Update engagement score based on interactions"""
        # Simple engagement score calculation
        # In practice, this would be more sophisticated
        total_engagement = self.like_count + self.comment_count + self.share_count
        if self.view_count > 0:
            self.engagement_score = total_engagement / self.view_count
        else:
            self.engagement_score = total_engagement

    def calculate_final_score(self):
        """Calculate final algorithmic score"""
        # Weighted combination of different scores
        weights = {
            'relevance': 0.3,
            'quality': 0.2,
            'freshness': 0.2,
            'popularity': 0.15,
            'personalization': 0.15,
        }

        self.final_score = (
            self.relevance_score * weights['relevance']
            + self.quality_score * weights['quality']
            + self.freshness_score * weights['freshness']
            + self.popularity_score * weights['popularity']
            + self.personalization_score * weights['personalization']
        )

    def add_hashtag(self, hashtag: str):
        """Add hashtag to item"""
        if hashtag not in self.hashtags:
            self.hashtags.append(hashtag)

    def remove_hashtag(self, hashtag: str):
        """Remove hashtag from item"""
        if hashtag in self.hashtags:
            self.hashtags.remove(hashtag)

    def add_mention(self, user_id: ObjectId):
        """Add user mention to item"""
        if user_id not in self.mentions:
            self.mentions.append(user_id)

    def remove_mention(self, user_id: ObjectId):
        """Remove user mention from item"""
        if user_id in self.mentions:
            self.mentions.remove(user_id)

    def add_tag(self, tag: str):
        """Add tag to item"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove tag from item"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_media_attachment(self, media_id: ObjectId):
        """Add media attachment to item"""
        if media_id not in self.media_attachments:
            self.media_attachments.append(media_id)

    def remove_media_attachment(self, media_id: ObjectId):
        """Remove media attachment from item"""
        if media_id in self.media_attachments:
            self.media_attachments.remove(media_id)

    def set_user_interaction(self, user_id: ObjectId, action: str, value: Any):
        """Set user interaction data"""
        user_key = str(user_id)
        if user_key not in self.user_interactions:
            self.user_interactions[user_key] = {}
        self.user_interactions[user_key][action] = value

    def get_user_interaction(
        self, user_id: ObjectId, action: str, default: Any = None
    ) -> Any:
        """Get user interaction data"""
        user_key = str(user_id)
        if user_key in self.user_interactions:
            return self.user_interactions[user_key].get(action, default)
        return default

    def set_content_metadata(self, key: str, value: Any):
        """Set content metadata"""
        if not self.content_metadata:
            self.content_metadata = {}
        self.content_metadata[key] = value

    def get_content_metadata(self, key: str, default: Any = None) -> Any:
        """Get content metadata"""
        return (
            self.content_metadata.get(key, default)
            if self.content_metadata
            else default
        )

    def set_source_metadata(self, key: str, value: Any):
        """Set source metadata"""
        if not self.source_metadata:
            self.source_metadata = {}
        self.source_metadata[key] = value

    def get_source_metadata(self, key: str, default: Any = None) -> Any:
        """Get source metadata"""
        return (
            self.source_metadata.get(key, default) if self.source_metadata else default
        )

    def set_moderation_result(
        self, status: str, score: float, flags: list[str], is_safe: bool
    ):
        """Set content moderation result"""
        self.moderation_status = status
        self.moderation_score = score
        self.moderation_flags = flags
        self.is_safe = is_safe

    def is_moderated(self) -> bool:
        """Check if item has been moderated"""
        return self.moderation_status != "pending"

    def is_approved(self) -> bool:
        """Check if item is approved by moderation"""
        return self.moderation_status == "approved"

    def is_rejected(self) -> bool:
        """Check if item is rejected by moderation"""
        return self.moderation_status == "rejected"

    def pin_item(self):
        """Pin the item"""
        self.is_pinned = True

    def unpin_item(self):
        """Unpin the item"""
        self.is_pinned = False

    def feature_item(self):
        """Feature the item"""
        self.is_featured = True

    def unfeature_item(self):
        """Unfeature the item"""
        self.is_featured = False

    def mark_as_trending(self):
        """Mark item as trending"""
        self.is_trending = True

    def unmark_as_trending(self):
        """Unmark item as trending"""
        self.is_trending = False

    def mark_as_sponsored(self):
        """Mark item as sponsored"""
        self.is_sponsored = True

    def unmark_as_sponsored(self):
        """Unmark item as sponsored"""
        self.is_sponsored = False

    def hide_item(self):
        """Hide the item"""
        self.status = FeedItemStatus.HIDDEN

    def show_item(self):
        """Show the item"""
        self.status = FeedItemStatus.ACTIVE

    def archive_item(self):
        """Archive the item"""
        self.status = FeedItemStatus.ARCHIVED

    def delete_item(self):
        """Delete the item"""
        self.status = FeedItemStatus.DELETED

    def is_expired(self) -> bool:
        """Check if item has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def is_scheduled(self) -> bool:
        """Check if item is scheduled for future publication"""
        if not self.scheduled_at:
            return False
        return get_current_utc_datetime() < self.scheduled_at

    def is_published(self) -> bool:
        """Check if item is published"""
        return get_current_utc_datetime() >= self.published_at

    def is_active(self) -> bool:
        """Check if item is active"""
        return self.status == FeedItemStatus.ACTIVE

    def is_hidden(self) -> bool:
        """Check if item is hidden"""
        return self.status == FeedItemStatus.HIDDEN

    def is_deleted(self) -> bool:
        """Check if item is deleted"""
        return self.status == FeedItemStatus.DELETED

    def is_archived(self) -> bool:
        """Check if item is archived"""
        return self.status == FeedItemStatus.ARCHIVED

    def get_age_hours(self) -> int:
        """Get item age in hours"""
        return int(
            (get_current_utc_datetime() - self.published_at).total_seconds() / 3600
        )

    def get_age_days(self) -> int:
        """Get item age in days"""
        return int(
            (get_current_utc_datetime() - self.published_at).total_seconds() / 86400
        )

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
                'analytics_data',
                'user_interactions',
                'moderation_flags',
                'source_metadata',
                'content_metadata',
            ]
        )

        # Add computed fields
        data['is_expired'] = self.is_expired()
        data['is_scheduled'] = self.is_scheduled()
        data['is_published'] = self.is_published()
        data['is_active'] = self.is_active()
        data['is_hidden'] = self.is_hidden()
        data['is_deleted'] = self.is_deleted()
        data['is_archived'] = self.is_archived()
        data['age_hours'] = self.get_age_hours()
        data['age_days'] = self.get_age_days()

        return data
