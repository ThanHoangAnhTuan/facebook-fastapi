"""
Post model for post service
"""

from datetime import datetime, timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class PostStatus(str, Enum):
    """Post status"""

    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"
    DELETED = "deleted"
    HIDDEN = "hidden"
    PENDING_REVIEW = "pending_review"
    REJECTED = "rejected"


class PostType(str, Enum):
    """Post types"""

    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    LINK = "link"
    POLL = "poll"
    EVENT = "event"
    SHARE = "share"
    STORY = "story"
    LIVE = "live"


class PostVisibility(str, Enum):
    """Post visibility levels"""

    PUBLIC = "public"
    FRIENDS = "friends"
    FRIENDS_OF_FRIENDS = "friends_of_friends"
    ONLY_ME = "only_me"
    CUSTOM = "custom"


class Post(BaseDocument):
    """
    Post model for managing posts
    """

    # Basic information
    author_id = fields.ObjectIdField(required=True)
    content = fields.StrField(required=True, max_length=10000)
    post_type = fields.StrField(default=PostType.TEXT)

    # Post status and visibility
    status = fields.StrField(default=PostStatus.PUBLISHED)
    visibility = fields.StrField(default=PostVisibility.PUBLIC)

    # Post metadata
    title = fields.StrField(max_length=200, allow_none=True)
    summary = fields.StrField(max_length=500, allow_none=True)
    tags = fields.ListField(fields.StrField(), default=list)
    mentions = fields.ListField(fields.ObjectIdField(), default=list)

    # Media and attachments (format: {"url": "https://...", "title": "...", "description": "...", "image": "..."})
    media_files = fields.ListField(fields.ObjectIdField(), default=list)
    link_preview = fields.DictField(allow_none=True)

    # Engagement metrics
    likes_count = fields.IntField(default=0)
    comments_count = fields.IntField(default=0)
    shares_count = fields.IntField(default=0)
    views_count = fields.IntField(default=0)
    reactions_count = fields.IntField(default=0)

    # Post scheduling
    scheduled_at = fields.DateTimeField(allow_none=True)
    published_at = fields.DateTimeField(allow_none=True)

    # Location and check-in (format: {"name": "Location Name", "lat": 40.7128, "lng": -74.0060, "address": "..."})
    location = fields.DictField(allow_none=True)

    # Post settings
    allow_comments = fields.BoolField(default=True)
    allow_shares = fields.BoolField(default=True)
    allow_reactions = fields.BoolField(default=True)
    is_pinned = fields.BoolField(default=False)
    is_featured = fields.BoolField(default=False)

    # Moderation
    is_moderated = fields.BoolField(default=False)
    moderation_status = fields.StrField(allow_none=True)
    moderation_notes = fields.StrField(allow_none=True)
    moderated_by = fields.ObjectIdField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)

    # Content analysis
    content_score = fields.FloatField(allow_none=True)  # AI content analysis score
    sentiment_score = fields.FloatField(allow_none=True)  # Sentiment analysis
    language = fields.StrField(default="en")

    # Sharing and reposting
    original_post_id = fields.ObjectIdField(allow_none=True)  # For shared posts
    shared_from_user_id = fields.ObjectIdField(allow_none=True)
    share_count = fields.IntField(default=0)

    # Post expiration
    expires_at = fields.DateTimeField(allow_none=True)  # For stories, temporary posts

    # Privacy settings
    privacy_settings = fields.DictField(default=dict)

    class Meta:
        collection_name = "posts"
        indexes = [
            "author_id",
            "status",
            "post_type",
            "visibility",
            "published_at",
            "scheduled_at",
            "is_pinned",
            "is_featured",
            "original_post_id",
            "expires_at",
            "created_at",
        ]

    def publish(self):
        """Publish the post"""
        self.status = PostStatus.PUBLISHED
        self.published_at = get_current_utc_datetime()

    def archive(self):
        """Archive the post"""
        self.status = PostStatus.ARCHIVED

    def hide(self):
        """Hide the post"""
        self.status = PostStatus.HIDDEN

    def delete_post(self):
        """Soft delete the post"""
        self.status = PostStatus.DELETED

    def restore(self):
        """Restore deleted post"""
        if self.status == PostStatus.DELETED:
            self.status = PostStatus.PUBLISHED

    def pin(self):
        """Pin the post"""
        self.is_pinned = True

    def unpin(self):
        """Unpin the post"""
        self.is_pinned = False

    def feature(self):
        """Feature the post"""
        self.is_featured = True

    def unfeature(self):
        """Unfeature the post"""
        self.is_featured = False

    def schedule(self, scheduled_time: datetime):
        """Schedule the post for later publication"""
        self.scheduled_at = scheduled_time
        self.status = PostStatus.DRAFT

    def unschedule(self):
        """Remove post from schedule"""
        self.scheduled_at = None
        if self.status == PostStatus.DRAFT:
            self.status = PostStatus.PUBLISHED

    def is_scheduled(self) -> bool:
        """Check if post is scheduled"""
        return (
            self.scheduled_at is not None
            and self.scheduled_at > get_current_utc_datetime()
        )

    def is_expired(self) -> bool:
        """Check if post has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def is_published(self) -> bool:
        """Check if post is published"""
        return self.status == PostStatus.PUBLISHED

    def is_visible_to_user(self, user_id: str) -> bool:
        """Check if post is visible to a specific user"""
        if self.status != PostStatus.PUBLISHED:
            return False

        if self.is_expired():
            return False

        # Author can always see their own posts
        if str(self.author_id) == user_id:
            return True

        # Check visibility settings
        if self.visibility == PostVisibility.PUBLIC:
            return True
        elif self.visibility == PostVisibility.ONLY_ME:
            return False
        # Additional visibility checks would be implemented based on friendship status

        return True

    def add_tag(self, tag: str):
        """Add tag to post"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove tag from post"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_mention(self, user_id: str):
        """Add mention to post"""
        if user_id not in self.mentions:
            self.mentions.append(user_id)

    def remove_mention(self, user_id: str):
        """Remove mention from post"""
        if user_id in self.mentions:
            self.mentions.remove(user_id)

    def add_media(self, media_id: str):
        """Add media to post"""
        if media_id not in self.media_files:
            self.media_files.append(media_id)

    def remove_media(self, media_id: str):
        """Remove media from post"""
        if media_id in self.media_files:
            self.media_files.remove(media_id)

    def increment_likes(self):
        """Increment likes count"""
        self.likes_count += 1

    def decrement_likes(self):
        """Decrement likes count"""
        self.likes_count = max(0, self.likes_count - 1)

    def increment_comments(self):
        """Increment comments count"""
        self.comments_count += 1

    def decrement_comments(self):
        """Decrement comments count"""
        self.comments_count = max(0, self.comments_count - 1)

    def increment_shares(self):
        """Increment shares count"""
        self.shares_count += 1

    def increment_views(self):
        """Increment views count"""
        self.views_count += 1

    def increment_reactions(self):
        """Increment reactions count"""
        self.reactions_count += 1

    def decrement_reactions(self):
        """Decrement reactions count"""
        self.reactions_count = max(0, self.reactions_count - 1)

    def set_link_preview(
        self, url: str, title: str, description: str, image: str | None = None
    ):
        """Set link preview for post"""
        self.link_preview = {
            "url": url,
            "title": title,
            "description": description,
            "image": image,
        }

    def set_location(
        self, name: str, lat: float, lng: float, address: str | None = None
    ):
        """Set location for post"""
        self.location = {"name": name, "lat": lat, "lng": lng, "address": address}

    def moderate(self, status: str, notes: str, moderated_by: str):
        """Moderate the post"""
        self.is_moderated = True
        self.moderation_status = status
        self.moderation_notes = notes
        self.moderated_by = moderated_by
        self.moderated_at = get_current_utc_datetime()

    def set_content_analysis(
        self, content_score: float, sentiment_score: float, language: str
    ):
        """Set content analysis results"""
        self.content_score = content_score
        self.sentiment_score = sentiment_score
        self.language = language

    def share_post(self, original_post_id: str, shared_from_user_id: str):
        """Mark post as shared"""
        self.original_post_id = original_post_id
        self.shared_from_user_id = shared_from_user_id
        self.share_count += 1

    def set_privacy_setting(self, key: str, value: Any):
        """Set privacy setting"""
        if not self.privacy_settings:
            self.privacy_settings = {}
        self.privacy_settings[key] = value

    def get_privacy_setting(self, key: str, default: Any = None) -> Any:
        """Get privacy setting"""
        if not self.privacy_settings:
            return default
        return self.privacy_settings.get(key, default)

    def to_dict(self) -> dict[str, Any]:
        """Convert post to dictionary"""
        return {
            'id': str(self.id),
            'author_id': str(self.author_id),
            'content': self.content,
            'post_type': self.post_type,
            'status': self.status,
            'visibility': self.visibility,
            'title': self.title,
            'summary': self.summary,
            'tags': self.tags,
            'mentions': [str(mention) for mention in self.mentions],
            'media_files': [str(media) for media in self.media_files],
            'link_preview': self.link_preview,
            'likes_count': self.likes_count,
            'comments_count': self.comments_count,
            'shares_count': self.shares_count,
            'views_count': self.views_count,
            'reactions_count': self.reactions_count,
            'scheduled_at': (
                self.scheduled_at.isoformat() if self.scheduled_at else None
            ),
            'published_at': (
                self.published_at.isoformat() if self.published_at else None
            ),
            'location': self.location,
            'allow_comments': self.allow_comments,
            'allow_shares': self.allow_shares,
            'allow_reactions': self.allow_reactions,
            'is_pinned': self.is_pinned,
            'is_featured': self.is_featured,
            'is_moderated': self.is_moderated,
            'moderation_status': self.moderation_status,
            'moderation_notes': self.moderation_notes,
            'moderated_by': str(self.moderated_by) if self.moderated_by else None,
            'moderated_at': (
                self.moderated_at.isoformat() if self.moderated_at else None
            ),
            'content_score': self.content_score,
            'sentiment_score': self.sentiment_score,
            'language': self.language,
            'original_post_id': (
                str(self.original_post_id) if self.original_post_id else None
            ),
            'shared_from_user_id': (
                str(self.shared_from_user_id) if self.shared_from_user_id else None
            ),
            'share_count': self.share_count,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'privacy_settings': self.privacy_settings,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_author(cls, author_id: str, status: str | None = None):
        """Find posts by author"""
        query = {'author_id': author_id}
        if status:
            query['status'] = status
        return cls.find(query)

    @classmethod
    async def find_published_posts(cls, limit: int = 20, skip: int = 0):
        """Find published posts"""
        return (
            cls.find(
                {
                    'status': PostStatus.PUBLISHED,
                    'published_at': {'$lte': get_current_utc_datetime()},
                }
            )
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_scheduled_posts(cls):
        """Find scheduled posts ready to publish"""
        return cls.find(
            {
                'status': PostStatus.DRAFT,
                'scheduled_at': {'$lte': get_current_utc_datetime()},
            }
        )

    @classmethod
    async def find_expired_posts(cls):
        """Find expired posts"""
        return cls.find(
            {
                'expires_at': {'$lte': get_current_utc_datetime()},
                'status': PostStatus.PUBLISHED,
            }
        )

    @classmethod
    async def find_featured_posts(cls, limit: int = 10):
        """Find featured posts"""
        return cls.find({'is_featured': True, 'status': PostStatus.PUBLISHED}).limit(
            limit
        )

    @classmethod
    async def find_trending_posts(cls, limit: int = 20):
        """Find trending posts based on engagement"""
        return (
            cls.find(
                {
                    'status': PostStatus.PUBLISHED,
                    'created_at': {
                        '$gte': get_current_utc_datetime() - timedelta(days=7)
                    },
                }
            )
            .sort([('likes_count', -1), ('comments_count', -1), ('shares_count', -1)])
            .limit(limit)
        )
