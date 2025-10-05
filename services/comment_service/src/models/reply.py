"""
Reply model for comment service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class ReplyStatus(str, Enum):
    """Reply status"""

    ACTIVE = "active"
    HIDDEN = "hidden"
    DELETED = "deleted"
    PENDING_REVIEW = "pending_review"
    REJECTED = "rejected"


class Reply(BaseDocument):
    """
    Reply model for managing replies to comments
    """

    # Basic information
    comment_id = fields.ObjectIdField(required=True)
    author_id = fields.ObjectIdField(required=True)
    content = fields.StrField(required=True, max_length=1000)

    # Reply status
    status = fields.StrField(default=ReplyStatus.ACTIVE)

    # Reply hierarchy
    parent_reply_id = fields.ObjectIdField(allow_none=True)  # For nested replies
    root_reply_id = fields.ObjectIdField(allow_none=True)  # For deeply nested replies

    # Reply metadata
    mentions = fields.ListField(fields.ObjectIdField(), default=list)
    tags = fields.ListField(fields.StrField(), default=list)

    # Media attachments
    media_files = fields.ListField(fields.ObjectIdField(), default=list)

    # Engagement metrics
    likes_count = fields.IntField(default=0)
    replies_count = fields.IntField(default=0)
    reactions_count = fields.IntField(default=0)
    views_count = fields.IntField(default=0)

    # Reply settings
    is_pinned = fields.BoolField(default=False)
    is_featured = fields.BoolField(default=False)

    # Reply visibility
    is_visible = fields.BoolField(default=True)
    hidden_reason = fields.StrField(allow_none=True)

    # Reply editing
    is_edited = fields.BoolField(default=False)
    edited_at = fields.DateTimeField(allow_none=True)
    edit_count = fields.IntField(default=0)

    # Reply moderation
    is_moderated = fields.BoolField(default=False)
    moderation_status = fields.StrField(allow_none=True)
    moderation_notes = fields.StrField(allow_none=True)
    moderated_by = fields.ObjectIdField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)

    # Content analysis
    content_score = fields.FloatField(allow_none=True)
    sentiment_score = fields.FloatField(allow_none=True)
    language = fields.StrField(default="en")

    # Reply depth
    depth = fields.IntField(default=0)
    max_depth = fields.IntField(default=3)

    # Reply reactions summary
    reactions_summary = fields.DictField(default=dict)

    # Reply notifications
    notification_sent = fields.BoolField(default=False)
    notification_recipients = fields.ListField(fields.ObjectIdField(), default=list)

    # Reply context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)

    class Meta:
        collection_name = "replies"
        indexes = [
            "comment_id",
            "author_id",
            "parent_reply_id",
            "root_reply_id",
            "status",
            "is_visible",
            "is_pinned",
            "is_featured",
            "created_at",
            "depth",
        ]

    def is_nested_reply(self) -> bool:
        """Check if reply is nested"""
        return self.parent_reply_id is not None

    def is_root_reply(self) -> bool:
        """Check if reply is a root reply"""
        return self.parent_reply_id is None

    def can_reply(self) -> bool:
        """Check if reply can have nested replies"""
        return self.depth < self.max_depth

    def hide(self, reason: str | None = None):
        """Hide the reply"""
        self.is_visible = False
        self.hidden_reason = reason
        self.status = ReplyStatus.HIDDEN

    def show(self):
        """Show the reply"""
        self.is_visible = True
        self.hidden_reason = None
        if self.status == ReplyStatus.HIDDEN:
            self.status = ReplyStatus.ACTIVE

    def delete_reply(self):
        """Soft delete the reply"""
        self.status = ReplyStatus.DELETED
        self.is_visible = False

    def restore(self):
        """Restore deleted reply"""
        if self.status == ReplyStatus.DELETED:
            self.status = ReplyStatus.ACTIVE
            self.is_visible = True

    def pin(self):
        """Pin the reply"""
        self.is_pinned = True

    def unpin(self):
        """Unpin the reply"""
        self.is_pinned = False

    def feature(self):
        """Feature the reply"""
        self.is_featured = True

    def unfeature(self):
        """Unfeature the reply"""
        self.is_featured = False

    def edit_reply(self, new_content: str):
        """Edit the reply content"""
        self.content = new_content
        self.is_edited = True
        self.edited_at = get_current_utc_datetime()
        self.edit_count += 1

    def add_mention(self, user_id: str):
        """Add mention to reply"""
        if user_id not in self.mentions:
            self.mentions.append(user_id)

    def remove_mention(self, user_id: str):
        """Remove mention from reply"""
        if user_id in self.mentions:
            self.mentions.remove(user_id)

    def add_tag(self, tag: str):
        """Add tag to reply"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove tag from reply"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_media(self, media_id: str):
        """Add media to reply"""
        if media_id not in self.media_files:
            self.media_files.append(media_id)

    def remove_media(self, media_id: str):
        """Remove media from reply"""
        if media_id in self.media_files:
            self.media_files.remove(media_id)

    def increment_likes(self):
        """Increment likes count"""
        self.likes_count += 1

    def decrement_likes(self):
        """Decrement likes count"""
        self.likes_count = max(0, self.likes_count - 1)

    def increment_replies(self):
        """Increment replies count"""
        self.replies_count += 1

    def decrement_replies(self):
        """Decrement replies count"""
        self.replies_count = max(0, self.replies_count - 1)

    def increment_reactions(self):
        """Increment reactions count"""
        self.reactions_count += 1

    def decrement_reactions(self):
        """Decrement reactions count"""
        self.reactions_count = max(0, self.reactions_count - 1)

    def increment_views(self):
        """Increment views count"""
        self.views_count += 1

    def update_reaction_summary(self, reaction_type: str, count: int):
        """Update reaction summary"""
        if not self.reactions_summary:
            self.reactions_summary = {}
        self.reactions_summary[reaction_type] = count

    def remove_reaction_summary(self, reaction_type: str):
        """Remove reaction from summary"""
        if self.reactions_summary and reaction_type in self.reactions_summary:
            del self.reactions_summary[reaction_type]

    def moderate(self, status: str, notes: str, moderated_by: str):
        """Moderate the reply"""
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

    def set_depth(self, depth: int):
        """Set reply depth"""
        self.depth = depth

    def add_notification_recipient(self, user_id: str):
        """Add notification recipient"""
        if user_id not in self.notification_recipients:
            self.notification_recipients.append(user_id)

    def mark_notification_sent(self):
        """Mark notification as sent"""
        self.notification_sent = True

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

    def get_engagement_rate(self) -> float:
        """Calculate engagement rate"""
        if self.views_count == 0:
            return 0.0
        return (
            (self.likes_count + self.replies_count + self.reactions_count)
            / self.views_count
        ) * 100

    def is_recent(self, hours: int = 24) -> bool:
        """Check if reply is recent"""
        if not self.created_at:
            return False

        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)
        return self.created_at > cutoff_time

    def to_dict(self) -> dict[str, Any]:
        """Convert reply to dictionary"""
        return {
            'id': str(self.id),
            'comment_id': str(self.comment_id),
            'author_id': str(self.author_id),
            'content': self.content,
            'status': self.status,
            'parent_reply_id': (
                str(self.parent_reply_id) if self.parent_reply_id else None
            ),
            'root_reply_id': str(self.root_reply_id) if self.root_reply_id else None,
            'mentions': [str(mention) for mention in self.mentions],
            'tags': self.tags,
            'media_files': [str(media) for media in self.media_files],
            'likes_count': self.likes_count,
            'replies_count': self.replies_count,
            'reactions_count': self.reactions_count,
            'views_count': self.views_count,
            'is_pinned': self.is_pinned,
            'is_featured': self.is_featured,
            'is_visible': self.is_visible,
            'hidden_reason': self.hidden_reason,
            'is_edited': self.is_edited,
            'edited_at': self.edited_at.isoformat() if self.edited_at else None,
            'edit_count': self.edit_count,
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
            'depth': self.depth,
            'max_depth': self.max_depth,
            'reactions_summary': self.reactions_summary,
            'notification_sent': self.notification_sent,
            'notification_recipients': [
                str(recipient) for recipient in self.notification_recipients
            ],
            'context': self.context,
            'source': self.source,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_comment(cls, comment_id: str, limit: int = 20, skip: int = 0):
        """Find replies by comment"""
        return (
            cls.find(
                {
                    'comment_id': comment_id,
                    'status': ReplyStatus.ACTIVE,
                    'is_visible': True,
                }
            )
            .sort([('created_at', 1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_by_author(cls, author_id: str, limit: int = 50, skip: int = 0):
        """Find replies by author"""
        return (
            cls.find({'author_id': author_id, 'status': ReplyStatus.ACTIVE})
            .sort([('created_at', -1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_nested_replies(
        cls, parent_reply_id: str, limit: int = 10, skip: int = 0
    ):
        """Find nested replies"""
        return (
            cls.find(
                {
                    'parent_reply_id': parent_reply_id,
                    'status': ReplyStatus.ACTIVE,
                    'is_visible': True,
                }
            )
            .sort([('created_at', 1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_root_replies(cls, comment_id: str, limit: int = 20, skip: int = 0):
        """Find root replies for a comment"""
        return (
            cls.find(
                {
                    'comment_id': comment_id,
                    'parent_reply_id': None,
                    'status': ReplyStatus.ACTIVE,
                    'is_visible': True,
                }
            )
            .sort([('created_at', 1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_pinned_replies(cls, comment_id: str):
        """Find pinned replies for a comment"""
        return cls.find(
            {
                'comment_id': comment_id,
                'is_pinned': True,
                'status': ReplyStatus.ACTIVE,
                'is_visible': True,
            }
        )

    @classmethod
    async def find_featured_replies(cls, comment_id: str, limit: int = 5):
        """Find featured replies for a comment"""
        return cls.find(
            {
                'comment_id': comment_id,
                'is_featured': True,
                'status': ReplyStatus.ACTIVE,
                'is_visible': True,
            }
        ).limit(limit)

    @classmethod
    async def find_reply_thread(cls, root_reply_id: str):
        """Find entire reply thread"""
        return cls.find(
            {
                '$or': [{'id': root_reply_id}, {'root_reply_id': root_reply_id}],
                'status': ReplyStatus.ACTIVE,
                'is_visible': True,
            }
        ).sort([('created_at', 1)])

    @classmethod
    async def count_replies_by_comment(cls, comment_id: str) -> int:
        """Count total replies for a comment"""
        return await cls.count_documents(
            {'comment_id': comment_id, 'status': ReplyStatus.ACTIVE, 'is_visible': True}
        )

    @classmethod
    async def count_nested_replies(cls, parent_reply_id: str) -> int:
        """Count nested replies for a reply"""
        return await cls.count_documents(
            {
                'parent_reply_id': parent_reply_id,
                'status': ReplyStatus.ACTIVE,
                'is_visible': True,
            }
        )
