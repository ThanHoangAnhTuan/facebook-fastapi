"""
Mention model for comment service
"""

from datetime import timedelta
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class CommentMention(BaseDocument):
    """
    Comment mention model for managing mentions in comments and replies
    """

    # Basic information
    comment_id = fields.ObjectIdField(required=True)
    reply_id = fields.ObjectIdField(allow_none=True)  # If mention is in a reply
    mentioned_user_id = fields.ObjectIdField(required=True)
    mentioned_by_user_id = fields.ObjectIdField(required=True)

    # Mention details
    mention_text = fields.StrField(
        required=True
    )  # The actual mention text (e.g., "@username")
    mention_position = fields.IntField(required=True)  # Position in the text
    mention_length = fields.IntField(required=True)  # Length of the mention text

    # Mention status
    is_active = fields.BoolField(default=True)
    is_notified = fields.BoolField(default=False)
    is_read = fields.BoolField(default=False)

    # Mention metadata
    mention_type = fields.StrField(default="user")  # "user", "page", "group"
    mention_context = fields.StrField(allow_none=True)  # Additional context

    # Notification settings
    notification_sent_at = fields.DateTimeField(allow_none=True)
    notification_method = fields.StrField(allow_none=True)  # "push", "email", "sms"
    notification_status = fields.StrField(
        default="pending"
    )  # "pending", "sent", "failed", "delivered"

    # Mention analytics
    view_count = fields.IntField(default=0)
    click_count = fields.IntField(default=0)

    # Mention settings
    is_public = fields.BoolField(default=True)
    is_clickable = fields.BoolField(default=True)

    # Mention moderation
    is_moderated = fields.BoolField(default=False)
    moderation_status = fields.StrField(allow_none=True)
    moderation_notes = fields.StrField(allow_none=True)
    moderated_by = fields.ObjectIdField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)

    # Mention relationships
    related_mentions = fields.ListField(fields.ObjectIdField(), default=list)

    # Mention context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)

    class Meta:
        collection_name = "comment_mentions"
        indexes = [
            "comment_id",
            "reply_id",
            "mentioned_user_id",
            "mentioned_by_user_id",
            "is_active",
            "is_notified",
            "is_read",
            "notification_status",
            "created_at",
        ]

    def is_in_reply(self) -> bool:
        """Check if mention is in a reply"""
        return self.reply_id is not None

    def is_in_comment(self) -> bool:
        """Check if mention is in a comment"""
        return self.reply_id is None

    def mark_as_notified(self, method: str = "push"):
        """Mark mention as notified"""
        self.is_notified = True
        self.notification_sent_at = get_current_utc_datetime()
        self.notification_method = method
        self.notification_status = "sent"

    def mark_as_delivered(self):
        """Mark notification as delivered"""
        self.notification_status = "delivered"

    def mark_as_failed(self):
        """Mark notification as failed"""
        self.notification_status = "failed"

    def mark_as_read(self):
        """Mark mention as read"""
        self.is_read = True

    def mark_as_unread(self):
        """Mark mention as unread"""
        self.is_read = False

    def deactivate(self):
        """Deactivate the mention"""
        self.is_active = False

    def activate(self):
        """Activate the mention"""
        self.is_active = True

    def set_public(self, is_public: bool):
        """Set mention as public/private"""
        self.is_public = is_public

    def set_clickable(self, is_clickable: bool):
        """Set mention as clickable/not clickable"""
        self.is_clickable = is_clickable

    def increment_view(self):
        """Increment view count"""
        self.view_count += 1

    def increment_click(self):
        """Increment click count"""
        self.click_count += 1

    def add_related_mention(self, mention_id: str):
        """Add related mention"""
        if mention_id not in self.related_mentions:
            self.related_mentions.append(mention_id)

    def remove_related_mention(self, mention_id: str):
        """Remove related mention"""
        if mention_id in self.related_mentions:
            self.related_mentions.remove(mention_id)

    def moderate(self, status: str, notes: str, moderated_by: str):
        """Moderate the mention"""
        self.is_moderated = True
        self.moderation_status = status
        self.moderation_notes = notes
        self.moderated_by = moderated_by
        self.moderated_at = get_current_utc_datetime()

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

    def get_mention_url(self) -> str:
        """Get mention URL"""
        if self.is_in_reply():
            return (
                f"/comments/{self.comment_id}/replies/{self.reply_id}#mention-{self.id}"
            )
        else:
            return f"/comments/{self.comment_id}#mention-{self.id}"

    def get_mention_preview(self, max_length: int = 100) -> str:
        """Get mention preview text"""
        if len(self.mention_text) <= max_length:
            return self.mention_text
        return self.mention_text[:max_length] + "..."

    def is_recent(self, hours: int = 24) -> bool:
        """Check if mention is recent"""
        if not self.created_at:
            return False

        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)
        return self.created_at > cutoff_time

    def get_engagement_rate(self) -> float:
        """Calculate engagement rate"""
        if self.view_count == 0:
            return 0.0
        return (self.click_count / self.view_count) * 100

    def to_dict(self) -> dict[str, Any]:
        """Convert mention to dictionary"""
        return {
            'id': str(self.id),
            'comment_id': str(self.comment_id),
            'reply_id': str(self.reply_id) if self.reply_id else None,
            'mentioned_user_id': str(self.mentioned_user_id),
            'mentioned_by_user_id': str(self.mentioned_by_user_id),
            'mention_text': self.mention_text,
            'mention_position': self.mention_position,
            'mention_length': self.mention_length,
            'is_active': self.is_active,
            'is_notified': self.is_notified,
            'is_read': self.is_read,
            'mention_type': self.mention_type,
            'mention_context': self.mention_context,
            'notification_sent_at': (
                self.notification_sent_at.isoformat()
                if self.notification_sent_at
                else None
            ),
            'notification_method': self.notification_method,
            'notification_status': self.notification_status,
            'view_count': self.view_count,
            'click_count': self.click_count,
            'is_public': self.is_public,
            'is_clickable': self.is_clickable,
            'is_moderated': self.is_moderated,
            'moderation_status': self.moderation_status,
            'moderation_notes': self.moderation_notes,
            'moderated_by': str(self.moderated_by) if self.moderated_by else None,
            'moderated_at': (
                self.moderated_at.isoformat() if self.moderated_at else None
            ),
            'related_mentions': [str(mention) for mention in self.related_mentions],
            'context': self.context,
            'source': self.source,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_mentioned_user(cls, user_id: str, limit: int = 50, skip: int = 0):
        """Find mentions by mentioned user"""
        return (
            cls.find({'mentioned_user_id': user_id, 'is_active': True})
            .sort([('created_at', -1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_by_mentioner(cls, user_id: str, limit: int = 50, skip: int = 0):
        """Find mentions by user who mentioned"""
        return (
            cls.find({'mentioned_by_user_id': user_id, 'is_active': True})
            .sort([('created_at', -1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_by_comment(cls, comment_id: str):
        """Find mentions in a comment"""
        return cls.find({'comment_id': comment_id, 'reply_id': None, 'is_active': True})

    @classmethod
    async def find_by_reply(cls, reply_id: str):
        """Find mentions in a reply"""
        return cls.find({'reply_id': reply_id, 'is_active': True})

    @classmethod
    async def find_unread_mentions(cls, user_id: str, limit: int = 20):
        """Find unread mentions for a user"""
        return (
            cls.find(
                {'mentioned_user_id': user_id, 'is_read': False, 'is_active': True}
            )
            .sort([('created_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_unnotified_mentions(cls, limit: int = 100):
        """Find unnotified mentions"""
        return cls.find(
            {'is_notified': False, 'is_active': True, 'notification_status': 'pending'}
        ).limit(limit)

    @classmethod
    async def find_failed_notifications(cls, limit: int = 50):
        """Find failed notifications"""
        return cls.find({'notification_status': 'failed', 'is_active': True}).limit(
            limit
        )

    @classmethod
    async def find_recent_mentions(cls, user_id: str, hours: int = 24, limit: int = 20):
        """Find recent mentions for a user"""
        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)

        return (
            cls.find(
                {
                    'mentioned_user_id': user_id,
                    'is_active': True,
                    'created_at': {'$gte': cutoff_time},
                }
            )
            .sort([('created_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_mention_interactions(
        cls, user1_id: str, user2_id: str, limit: int = 20
    ):
        """Find mention interactions between two users"""
        return (
            cls.find(
                {
                    '$or': [
                        {
                            'mentioned_user_id': user1_id,
                            'mentioned_by_user_id': user2_id,
                        },
                        {
                            'mentioned_user_id': user2_id,
                            'mentioned_by_user_id': user1_id,
                        },
                    ],
                    'is_active': True,
                }
            )
            .sort([('created_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def count_mentions_by_user(cls, user_id: str) -> int:
        """Count total mentions for a user"""
        return await cls.count_documents(
            {'mentioned_user_id': user_id, 'is_active': True}
        )

    @classmethod
    async def count_unread_mentions(cls, user_id: str) -> int:
        """Count unread mentions for a user"""
        return await cls.count_documents(
            {'mentioned_user_id': user_id, 'is_read': False, 'is_active': True}
        )

    @classmethod
    async def count_mentions_by_comment(cls, comment_id: str) -> int:
        """Count mentions in a comment"""
        return await cls.count_documents({'comment_id': comment_id, 'is_active': True})

    @classmethod
    async def count_mentions_by_reply(cls, reply_id: str) -> int:
        """Count mentions in a reply"""
        return await cls.count_documents({'reply_id': reply_id, 'is_active': True})

    @classmethod
    async def get_mention_stats(cls, user_id: str) -> dict[str, int]:
        """Get mention statistics for a user"""
        # TODO: Implement MongoDB aggregation
        return {}

    @classmethod
    async def mark_all_as_read(cls, user_id: str):
        """Mark all mentions as read for a user"""
        await cls.update_many(
            {'mentioned_user_id': user_id, 'is_read': False},
            {'$set': {'is_read': True}},
        )

    @classmethod
    async def cleanup_old_mentions(cls, days: int = 90):
        """Clean up old mentions"""
        cutoff_date = get_current_utc_datetime() - timedelta(days=days)

        old_mentions = await cls.find(
            {'created_at': {'$lte': cutoff_date}, 'is_active': False}
        ).to_list(None)

        for mention in old_mentions:
            await mention.delete()

        return len(old_mentions)
