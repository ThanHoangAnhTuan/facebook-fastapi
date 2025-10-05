"""
Thread model for comment service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class ThreadStatus(str, Enum):
    """Thread status"""

    ACTIVE = "active"
    LOCKED = "locked"
    ARCHIVED = "archived"
    DELETED = "deleted"
    HIDDEN = "hidden"


class CommentThread(BaseDocument):
    """
    Comment thread model for managing comment threads
    """

    # Basic information
    post_id = fields.ObjectIdField(required=True)
    thread_title = fields.StrField(max_length=200, allow_none=True)
    thread_description = fields.StrField(max_length=500, allow_none=True)

    # Thread status
    status = fields.StrField(default=ThreadStatus.ACTIVE)

    # Thread metadata
    thread_type = fields.StrField(
        default="general"
    )  # "general", "qa", "discussion", "announcement"
    thread_category = fields.StrField(allow_none=True)
    thread_tags = fields.ListField(fields.StrField(), default=list)

    # Thread statistics
    comments_count = fields.IntField(default=0)
    replies_count = fields.IntField(default=0)
    participants_count = fields.IntField(default=0)
    views_count = fields.IntField(default=0)

    # Thread engagement
    likes_count = fields.IntField(default=0)
    reactions_count = fields.IntField(default=0)
    shares_count = fields.IntField(default=0)

    # Thread settings
    is_pinned = fields.BoolField(default=False)
    is_featured = fields.BoolField(default=False)
    is_locked = fields.BoolField(default=False)
    is_archived = fields.BoolField(default=False)

    # Thread visibility
    is_visible = fields.BoolField(default=True)
    visibility_settings = fields.DictField(default=dict)

    # Thread moderation
    is_moderated = fields.BoolField(default=False)
    moderation_status = fields.StrField(allow_none=True)
    moderation_notes = fields.StrField(allow_none=True)
    moderated_by = fields.ObjectIdField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)

    # Thread participants
    participants = fields.ListField(fields.ObjectIdField(), default=list)
    moderators = fields.ListField(fields.ObjectIdField(), default=list)

    # Thread activity
    last_activity_at = fields.DateTimeField(allow_none=True)
    last_comment_id = fields.ObjectIdField(allow_none=True)
    last_commenter_id = fields.ObjectIdField(allow_none=True)

    # Thread analytics
    engagement_score = fields.FloatField(default=0.0)
    trending_score = fields.FloatField(default=0.0)
    quality_score = fields.FloatField(default=0.0)

    # Thread notifications
    notification_settings = fields.DictField(default=dict)
    notification_recipients = fields.ListField(fields.ObjectIdField(), default=list)

    # Thread context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)

    # Thread expiration
    expires_at = fields.DateTimeField(allow_none=True)
    is_temporary = fields.BoolField(default=False)

    class Meta:
        collection_name = "comment_threads"
        indexes = [
            "post_id",
            "status",
            "thread_type",
            "thread_category",
            "is_pinned",
            "is_featured",
            "is_visible",
            "last_activity_at",
            "expires_at",
            "created_at",
        ]

    def is_active(self) -> bool:
        """Check if thread is active"""
        return self.status == ThreadStatus.ACTIVE

    def check_is_locked(self) -> bool:
        """Check if thread is locked"""
        return self.status == ThreadStatus.LOCKED or self.is_locked

    def check_is_archived(self) -> bool:
        """Check if thread is archived"""
        return self.status == ThreadStatus.ARCHIVED or self.is_archived

    def is_deleted(self) -> bool:
        """Check if thread is deleted"""
        return self.status == ThreadStatus.DELETED

    def is_hidden(self) -> bool:
        """Check if thread is hidden"""
        return self.status == ThreadStatus.HIDDEN

    def is_expired(self) -> bool:
        """Check if thread has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def check_is_temporary(self) -> bool:
        """Check if thread is temporary"""
        return self.is_temporary

    def lock(self, reason: str | None = None):
        """Lock the thread"""
        self.status = ThreadStatus.LOCKED
        self.is_locked = True
        if reason:
            self.set_context("lock_reason", reason)

    def unlock(self):
        """Unlock the thread"""
        self.status = ThreadStatus.ACTIVE
        self.is_locked = False

    def archive(self, reason: str | None = None):
        """Archive the thread"""
        self.status = ThreadStatus.ARCHIVED
        self.is_archived = True
        if reason:
            self.set_context("archive_reason", reason)

    def unarchive(self):
        """Unarchive the thread"""
        self.status = ThreadStatus.ACTIVE
        self.is_archived = False

    def hide(self, reason: str | None = None):
        """Hide the thread"""
        self.status = ThreadStatus.HIDDEN
        self.is_visible = False
        if reason:
            self.set_context("hide_reason", reason)

    def show(self):
        """Show the thread"""
        self.status = ThreadStatus.ACTIVE
        self.is_visible = True

    def delete_thread(self):
        """Soft delete the thread"""
        self.status = ThreadStatus.DELETED
        self.is_visible = False

    def restore(self):
        """Restore deleted thread"""
        if self.status == ThreadStatus.DELETED:
            self.status = ThreadStatus.ACTIVE
            self.is_visible = True

    def pin(self):
        """Pin the thread"""
        self.is_pinned = True

    def unpin(self):
        """Unpin the thread"""
        self.is_pinned = False

    def feature(self):
        """Feature the thread"""
        self.is_featured = True

    def unfeature(self):
        """Unfeature the thread"""
        self.is_featured = False

    def add_participant(self, user_id: str):
        """Add participant to thread"""
        if user_id not in self.participants:
            self.participants.append(user_id)
            self.participants_count += 1

    def remove_participant(self, user_id: str):
        """Remove participant from thread"""
        if user_id in self.participants:
            self.participants.remove(user_id)
            self.participants_count = max(0, self.participants_count - 1)

    def add_moderator(self, user_id: str):
        """Add moderator to thread"""
        if user_id not in self.moderators:
            self.moderators.append(user_id)

    def remove_moderator(self, user_id: str):
        """Remove moderator from thread"""
        if user_id in self.moderators:
            self.moderators.remove(user_id)

    def is_participant(self, user_id: str) -> bool:
        """Check if user is a participant"""
        return user_id in self.participants

    def is_moderator(self, user_id: str) -> bool:
        """Check if user is a moderator"""
        return user_id in self.moderators

    def increment_comments(self):
        """Increment comments count"""
        self.comments_count += 1

    def decrement_comments(self):
        """Decrement comments count"""
        self.comments_count = max(0, self.comments_count - 1)

    def increment_replies(self):
        """Increment replies count"""
        self.replies_count += 1

    def decrement_replies(self):
        """Decrement replies count"""
        self.replies_count = max(0, self.replies_count - 1)

    def increment_views(self):
        """Increment views count"""
        self.views_count += 1

    def increment_likes(self):
        """Increment likes count"""
        self.likes_count += 1

    def decrement_likes(self):
        """Decrement likes count"""
        self.likes_count = max(0, self.likes_count - 1)

    def increment_reactions(self):
        """Increment reactions count"""
        self.reactions_count += 1

    def decrement_reactions(self):
        """Decrement reactions count"""
        self.reactions_count = max(0, self.reactions_count - 1)

    def increment_shares(self):
        """Increment shares count"""
        self.shares_count += 1

    def update_last_activity(self, comment_id: str, commenter_id: str):
        """Update last activity"""
        self.last_activity_at = get_current_utc_datetime()
        self.last_comment_id = comment_id
        self.last_commenter_id = commenter_id

    def set_engagement_score(self, score: float):
        """Set engagement score"""
        self.engagement_score = score

    def set_trending_score(self, score: float):
        """Set trending score"""
        self.trending_score = score

    def set_quality_score(self, score: float):
        """Set quality score"""
        self.quality_score = score

    def add_tag(self, tag: str):
        """Add tag to thread"""
        if tag not in self.thread_tags:
            self.thread_tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove tag from thread"""
        if tag in self.thread_tags:
            self.thread_tags.remove(tag)

    def moderate(self, status: str, notes: str, moderated_by: str):
        """Moderate the thread"""
        self.is_moderated = True
        self.moderation_status = status
        self.moderation_notes = notes
        self.moderated_by = moderated_by
        self.moderated_at = get_current_utc_datetime()

    def set_visibility_setting(self, key: str, value: Any):
        """Set visibility setting"""
        if not self.visibility_settings:
            self.visibility_settings = {}
        self.visibility_settings[key] = value

    def get_visibility_setting(self, key: str, default: Any = None) -> Any:
        """Get visibility setting"""
        if not self.visibility_settings:
            return default
        return self.visibility_settings.get(key, default)

    def set_notification_setting(self, key: str, value: Any):
        """Set notification setting"""
        if not self.notification_settings:
            self.notification_settings = {}
        self.notification_settings[key] = value

    def get_notification_setting(self, key: str, default: Any = None) -> Any:
        """Get notification setting"""
        if not self.notification_settings:
            return default
        return self.notification_settings.get(key, default)

    def add_notification_recipient(self, user_id: str):
        """Add notification recipient"""
        if user_id not in self.notification_recipients:
            self.notification_recipients.append(user_id)

    def remove_notification_recipient(self, user_id: str):
        """Remove notification recipient"""
        if user_id in self.notification_recipients:
            self.notification_recipients.remove(user_id)

    def set_temporary(self, duration_hours: int):
        """Set thread as temporary"""
        self.is_temporary = True
        self.expires_at = get_current_utc_datetime() + timedelta(hours=duration_hours)

    def make_permanent(self):
        """Make thread permanent"""
        self.is_temporary = False
        self.expires_at = None

    def set_context(self, key: str, value: Any):
        """Set context data"""
        if not self.context:
            self.context = {}
        self.context[key] = value

    def get_context(self, key: str, default: Any = None) -> Any:
        """Get context data"""
        if not self.context:
            return default
        return self.context.get(key, default)

    def get_total_engagement(self) -> int:
        """Get total engagement count"""
        return (
            self.comments_count
            + self.replies_count
            + self.likes_count
            + self.reactions_count
            + self.shares_count
        )

    def get_activity_duration(self) -> int | None:
        """Get activity duration in minutes"""
        if not self.created_at or not self.last_activity_at:
            return None

        duration = self.last_activity_at - self.created_at
        return int(duration.total_seconds() / 60)

    def is_recently_active(self, hours: int = 24) -> bool:
        """Check if thread is recently active"""
        if not self.last_activity_at:
            return False

        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)
        return self.last_activity_at > cutoff_time

    def to_dict(self) -> dict[str, Any]:
        """Convert thread to dictionary"""
        return {
            'id': str(self.id),
            'post_id': str(self.post_id),
            'thread_title': self.thread_title,
            'thread_description': self.thread_description,
            'status': self.status,
            'thread_type': self.thread_type,
            'thread_category': self.thread_category,
            'thread_tags': self.thread_tags,
            'comments_count': self.comments_count,
            'replies_count': self.replies_count,
            'participants_count': self.participants_count,
            'views_count': self.views_count,
            'likes_count': self.likes_count,
            'reactions_count': self.reactions_count,
            'shares_count': self.shares_count,
            'is_pinned': self.is_pinned,
            'is_featured': self.is_featured,
            'is_locked': self.is_locked,
            'is_archived': self.is_archived,
            'is_visible': self.is_visible,
            'visibility_settings': self.visibility_settings,
            'is_moderated': self.is_moderated,
            'moderation_status': self.moderation_status,
            'moderation_notes': self.moderation_notes,
            'moderated_by': str(self.moderated_by) if self.moderated_by else None,
            'moderated_at': (
                self.moderated_at.isoformat() if self.moderated_at else None
            ),
            'participants': [str(participant) for participant in self.participants],
            'moderators': [str(moderator) for moderator in self.moderators],
            'last_activity_at': (
                self.last_activity_at.isoformat() if self.last_activity_at else None
            ),
            'last_comment_id': (
                str(self.last_comment_id) if self.last_comment_id else None
            ),
            'last_commenter_id': (
                str(self.last_commenter_id) if self.last_commenter_id else None
            ),
            'engagement_score': self.engagement_score,
            'trending_score': self.trending_score,
            'quality_score': self.quality_score,
            'notification_settings': self.notification_settings,
            'notification_recipients': [
                str(recipient) for recipient in self.notification_recipients
            ],
            'context': self.context,
            'source': self.source,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'is_temporary': self.is_temporary,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_post(cls, post_id: str, limit: int = 20, skip: int = 0):
        """Find threads by post"""
        return (
            cls.find(
                {'post_id': post_id, 'status': ThreadStatus.ACTIVE, 'is_visible': True}
            )
            .sort([('is_pinned', -1), ('last_activity_at', -1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_by_type(cls, thread_type: str, limit: int = 50, skip: int = 0):
        """Find threads by type"""
        return (
            cls.find(
                {
                    'thread_type': thread_type,
                    'status': ThreadStatus.ACTIVE,
                    'is_visible': True,
                }
            )
            .sort([('last_activity_at', -1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_by_category(cls, category: str, limit: int = 50, skip: int = 0):
        """Find threads by category"""
        return (
            cls.find(
                {
                    'thread_category': category,
                    'status': ThreadStatus.ACTIVE,
                    'is_visible': True,
                }
            )
            .sort([('last_activity_at', -1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_pinned_threads(cls, post_id: str):
        """Find pinned threads for a post"""
        return cls.find(
            {
                'post_id': post_id,
                'is_pinned': True,
                'status': ThreadStatus.ACTIVE,
                'is_visible': True,
            }
        )

    @classmethod
    async def find_featured_threads(cls, post_id: str, limit: int = 10):
        """Find featured threads for a post"""
        return cls.find(
            {
                'post_id': post_id,
                'is_featured': True,
                'status': ThreadStatus.ACTIVE,
                'is_visible': True,
            }
        ).limit(limit)

    @classmethod
    async def find_trending_threads(cls, post_id: str, limit: int = 10):
        """Find trending threads for a post"""
        return (
            cls.find(
                {'post_id': post_id, 'status': ThreadStatus.ACTIVE, 'is_visible': True}
            )
            .sort([('trending_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_recently_active_threads(
        cls, post_id: str, hours: int = 24, limit: int = 20
    ):
        """Find recently active threads"""
        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)

        return (
            cls.find(
                {
                    'post_id': post_id,
                    'status': ThreadStatus.ACTIVE,
                    'is_visible': True,
                    'last_activity_at': {'$gte': cutoff_time},
                }
            )
            .sort([('last_activity_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_locked_threads(cls, post_id: str):
        """Find locked threads for a post"""
        return cls.find(
            {'post_id': post_id, 'is_locked': True, 'status': ThreadStatus.LOCKED}
        )

    @classmethod
    async def find_archived_threads(cls, post_id: str):
        """Find archived threads for a post"""
        return cls.find(
            {'post_id': post_id, 'is_archived': True, 'status': ThreadStatus.ARCHIVED}
        )

    @classmethod
    async def find_expired_threads(cls):
        """Find expired threads"""
        return cls.find(
            {'expires_at': {'$lte': get_current_utc_datetime()}, 'is_temporary': True}
        )

    @classmethod
    async def count_threads_by_post(cls, post_id: str) -> int:
        """Count threads for a post"""
        return await cls.count_documents(
            {'post_id': post_id, 'status': ThreadStatus.ACTIVE, 'is_visible': True}
        )

    @classmethod
    async def count_participants_by_thread(cls, thread_id: str) -> int:
        """Count participants for a thread"""
        thread = await cls.find_one({'_id': thread_id})
        return thread.participants_count if thread else 0

    @classmethod
    async def cleanup_expired_threads(cls):
        """Clean up expired threads"""
        expired_threads = await cls.find_expired_threads().to_list(None)
        for thread in expired_threads:
            thread.archive("expired")
            await thread.save()

        return len(expired_threads)
