"""
Comment model for comment service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class CommentStatus(str, Enum):
    """Comment status"""

    ACTIVE = "active"
    HIDDEN = "hidden"
    DELETED = "deleted"
    PENDING_REVIEW = "pending_review"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class CommentType(str, Enum):
    """Comment types"""

    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    STICKER = "sticker"
    EMOJI = "emoji"
    LINK = "link"
    POLL = "poll"


class Comment(BaseDocument):
    """
    Comment model for managing comments
    """

    # Basic information
    post_id = fields.ObjectIdField(required=True)
    author_id = fields.ObjectIdField(required=True)
    content = fields.StrField(required=True, max_length=2000)
    comment_type = fields.StrField(default=CommentType.TEXT)

    # Comment status
    status = fields.StrField(default=CommentStatus.ACTIVE)

    # Comment hierarchy
    parent_comment_id = fields.ObjectIdField(allow_none=True)  # For replies
    root_comment_id = fields.ObjectIdField(allow_none=True)  # For nested replies
    thread_id = fields.ObjectIdField(allow_none=True)  # Thread grouping

    # Comment metadata
    mentions = fields.ListField(fields.ObjectIdField(), default=list)
    tags = fields.ListField(fields.StrField(), default=list)
    hashtags = fields.ListField(fields.StrField(), default=list)

    # Media attachments
    media_files = fields.ListField(fields.ObjectIdField(), default=list)
    link_preview = fields.DictField(allow_none=True)

    # Engagement metrics
    likes_count = fields.IntField(default=0)
    replies_count = fields.IntField(default=0)
    reactions_count = fields.IntField(default=0)
    views_count = fields.IntField(default=0)
    shares_count = fields.IntField(default=0)

    # Comment settings
    is_pinned = fields.BoolField(default=False)
    is_featured = fields.BoolField(default=False)
    is_highlighted = fields.BoolField(default=False)

    # Comment visibility
    is_visible = fields.BoolField(default=True)
    hidden_reason = fields.StrField(allow_none=True)
    visibility_settings = fields.DictField(default=dict)

    # Comment editing
    is_edited = fields.BoolField(default=False)
    edited_at = fields.DateTimeField(allow_none=True)
    edit_count = fields.IntField(default=0)
    edit_history = fields.ListField(fields.DictField(), default=list)

    # Comment moderation
    is_moderated = fields.BoolField(default=False)
    moderation_status = fields.StrField(allow_none=True)
    moderation_notes = fields.StrField(allow_none=True)
    moderated_by = fields.ObjectIdField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)

    # Content analysis
    content_score = fields.FloatField(allow_none=True)
    sentiment_score = fields.FloatField(allow_none=True)
    language = fields.StrField(default="en")
    toxicity_score = fields.FloatField(allow_none=True)

    # Comment depth and threading
    depth = fields.IntField(default=0)
    max_depth = fields.IntField(default=5)
    thread_position = fields.IntField(allow_none=True)

    # Comment reactions summary
    reactions_summary = fields.DictField(default=dict)

    # Comment notifications
    notification_sent = fields.BoolField(default=False)
    notification_recipients = fields.ListField(fields.ObjectIdField(), default=list)

    # Comment analytics
    engagement_score = fields.FloatField(default=0.0)
    trending_score = fields.FloatField(default=0.0)

    # Comment flags
    is_spam = fields.BoolField(default=False)
    is_offensive = fields.BoolField(default=False)
    is_irrelevant = fields.BoolField(default=False)

    # Comment context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)  # "web", "mobile", "api"

    class Meta:
        collection_name = "comments"
        indexes = [
            "post_id",
            "author_id",
            "parent_comment_id",
            "root_comment_id",
            "thread_id",
            "status",
            "is_visible",
            "is_pinned",
            "is_featured",
            "created_at",
            "depth",
            "thread_position",
        ]

    def is_reply(self) -> bool:
        """Check if comment is a reply"""
        return self.parent_comment_id is not None

    def is_root_comment(self) -> bool:
        """Check if comment is a root comment"""
        return self.parent_comment_id is None

    def can_reply(self) -> bool:
        """Check if comment can have replies"""
        return self.depth < self.max_depth

    def is_in_thread(self) -> bool:
        """Check if comment is in a thread"""
        return self.thread_id is not None

    def hide(self, reason: str | None = None):
        """Hide the comment"""
        self.is_visible = False
        self.hidden_reason = reason
        self.status = CommentStatus.HIDDEN

    def show(self):
        """Show the comment"""
        self.is_visible = True
        self.hidden_reason = None
        if self.status == CommentStatus.HIDDEN:
            self.status = CommentStatus.ACTIVE

    def delete_comment(self):
        """Soft delete the comment"""
        self.status = CommentStatus.DELETED
        self.is_visible = False

    def restore(self):
        """Restore deleted comment"""
        if self.status == CommentStatus.DELETED:
            self.status = CommentStatus.ACTIVE
            self.is_visible = True

    def archive(self):
        """Archive the comment"""
        self.status = CommentStatus.ARCHIVED

    def pin(self):
        """Pin the comment"""
        self.is_pinned = True

    def unpin(self):
        """Unpin the comment"""
        self.is_pinned = False

    def feature(self):
        """Feature the comment"""
        self.is_featured = True

    def unfeature(self):
        """Unfeature the comment"""
        self.is_featured = False

    def highlight(self):
        """Highlight the comment"""
        self.is_highlighted = True

    def unhighlight(self):
        """Unhighlight the comment"""
        self.is_highlighted = False

    def edit_comment(self, new_content: str, edit_reason: str | None = None):
        """Edit the comment content"""
        # Save edit history
        edit_entry = {
            "content": self.content,
            "edited_at": self.edited_at.isoformat() if self.edited_at else None,
            "edit_reason": edit_reason,
        }
        self.edit_history.append(edit_entry)

        # Update content
        self.content = new_content
        self.is_edited = True
        self.edited_at = get_current_utc_datetime()
        self.edit_count += 1

    def add_mention(self, user_id: str):
        """Add mention to comment"""
        if user_id not in self.mentions:
            self.mentions.append(user_id)

    def remove_mention(self, user_id: str):
        """Remove mention from comment"""
        if user_id in self.mentions:
            self.mentions.remove(user_id)

    def add_tag(self, tag: str):
        """Add tag to comment"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove tag from comment"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_hashtag(self, hashtag: str):
        """Add hashtag to comment"""
        if hashtag not in self.hashtags:
            self.hashtags.append(hashtag)

    def remove_hashtag(self, hashtag: str):
        """Remove hashtag from comment"""
        if hashtag in self.hashtags:
            self.hashtags.remove(hashtag)

    def add_media(self, media_id: str):
        """Add media to comment"""
        if media_id not in self.media_files:
            self.media_files.append(media_id)

    def remove_media(self, media_id: str):
        """Remove media from comment"""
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

    def increment_shares(self):
        """Increment shares count"""
        self.shares_count += 1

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
        """Moderate the comment"""
        self.is_moderated = True
        self.moderation_status = status
        self.moderation_notes = notes
        self.moderated_by = moderated_by
        self.moderated_at = get_current_utc_datetime()

    def set_content_analysis(
        self,
        content_score: float,
        sentiment_score: float,
        language: str,
        toxicity_score: float | None = None,
    ):
        """Set content analysis results"""
        self.content_score = content_score
        self.sentiment_score = sentiment_score
        self.language = language
        if toxicity_score is not None:
            self.toxicity_score = toxicity_score

    def set_depth(self, depth: int):
        """Set comment depth"""
        self.depth = depth

    def set_thread_position(self, position: int):
        """Set thread position"""
        self.thread_position = position

    def set_engagement_score(self, score: float):
        """Set engagement score"""
        self.engagement_score = score

    def set_trending_score(self, score: float):
        """Set trending score"""
        self.trending_score = score

    def flag_as_spam(self):
        """Flag comment as spam"""
        self.is_spam = True

    def flag_as_offensive(self):
        """Flag comment as offensive"""
        self.is_offensive = True

    def flag_as_irrelevant(self):
        """Flag comment as irrelevant"""
        self.is_irrelevant = True

    def clear_flags(self):
        """Clear all flags"""
        self.is_spam = False
        self.is_offensive = False
        self.is_irrelevant = False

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

    def get_edit_history(self) -> list[dict[str, Any]]:
        """Get edit history"""
        return self.edit_history

    def get_engagement_rate(self) -> float:
        """Calculate engagement rate"""
        if self.views_count == 0:
            return 0.0
        return (
            (self.likes_count + self.replies_count + self.reactions_count)
            / self.views_count
        ) * 100

    def is_recent(self, hours: int = 24) -> bool:
        """Check if comment is recent"""
        if not self.created_at:
            return False

        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)
        return self.created_at > cutoff_time

    def to_dict(self) -> dict[str, Any]:
        """Convert comment to dictionary"""
        return {
            'id': str(self.id),
            'post_id': str(self.post_id),
            'author_id': str(self.author_id),
            'content': self.content,
            'comment_type': self.comment_type,
            'status': self.status,
            'parent_comment_id': (
                str(self.parent_comment_id) if self.parent_comment_id else None
            ),
            'root_comment_id': (
                str(self.root_comment_id) if self.root_comment_id else None
            ),
            'thread_id': str(self.thread_id) if self.thread_id else None,
            'mentions': [str(mention) for mention in self.mentions],
            'tags': self.tags,
            'hashtags': self.hashtags,
            'media_files': [str(media) for media in self.media_files],
            'link_preview': self.link_preview,
            'likes_count': self.likes_count,
            'replies_count': self.replies_count,
            'reactions_count': self.reactions_count,
            'views_count': self.views_count,
            'shares_count': self.shares_count,
            'is_pinned': self.is_pinned,
            'is_featured': self.is_featured,
            'is_highlighted': self.is_highlighted,
            'is_visible': self.is_visible,
            'hidden_reason': self.hidden_reason,
            'visibility_settings': self.visibility_settings,
            'is_edited': self.is_edited,
            'edited_at': self.edited_at.isoformat() if self.edited_at else None,
            'edit_count': self.edit_count,
            'edit_history': self.edit_history,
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
            'toxicity_score': self.toxicity_score,
            'depth': self.depth,
            'max_depth': self.max_depth,
            'thread_position': self.thread_position,
            'reactions_summary': self.reactions_summary,
            'notification_sent': self.notification_sent,
            'notification_recipients': [
                str(recipient) for recipient in self.notification_recipients
            ],
            'engagement_score': self.engagement_score,
            'trending_score': self.trending_score,
            'is_spam': self.is_spam,
            'is_offensive': self.is_offensive,
            'is_irrelevant': self.is_irrelevant,
            'context': self.context,
            'source': self.source,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_post(cls, post_id: str, limit: int = 50, skip: int = 0):
        """Find comments by post"""
        return (
            cls.find(
                {'post_id': post_id, 'status': CommentStatus.ACTIVE, 'is_visible': True}
            )
            .sort([('created_at', 1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_by_author(cls, author_id: str, limit: int = 50, skip: int = 0):
        """Find comments by author"""
        return (
            cls.find({'author_id': author_id, 'status': CommentStatus.ACTIVE})
            .sort([('created_at', -1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_replies(cls, parent_comment_id: str, limit: int = 20, skip: int = 0):
        """Find replies to a comment"""
        return (
            cls.find(
                {
                    'parent_comment_id': parent_comment_id,
                    'status': CommentStatus.ACTIVE,
                    'is_visible': True,
                }
            )
            .sort([('created_at', 1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_root_comments(cls, post_id: str, limit: int = 20, skip: int = 0):
        """Find root comments for a post"""
        return (
            cls.find(
                {
                    'post_id': post_id,
                    'parent_comment_id': None,
                    'status': CommentStatus.ACTIVE,
                    'is_visible': True,
                }
            )
            .sort([('created_at', 1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_pinned_comments(cls, post_id: str):
        """Find pinned comments for a post"""
        return cls.find(
            {
                'post_id': post_id,
                'is_pinned': True,
                'status': CommentStatus.ACTIVE,
                'is_visible': True,
            }
        )

    @classmethod
    async def find_featured_comments(cls, post_id: str, limit: int = 10):
        """Find featured comments for a post"""
        return cls.find(
            {
                'post_id': post_id,
                'is_featured': True,
                'status': CommentStatus.ACTIVE,
                'is_visible': True,
            }
        ).limit(limit)

    @classmethod
    async def find_trending_comments(cls, post_id: str, limit: int = 10):
        """Find trending comments for a post"""
        return (
            cls.find(
                {'post_id': post_id, 'status': CommentStatus.ACTIVE, 'is_visible': True}
            )
            .sort([('trending_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_comment_thread(cls, thread_id: str):
        """Find entire comment thread"""
        return cls.find(
            {'thread_id': thread_id, 'status': CommentStatus.ACTIVE, 'is_visible': True}
        ).sort([('thread_position', 1)])

    @classmethod
    async def find_flagged_comments(cls, limit: int = 50):
        """Find flagged comments"""
        return cls.find(
            {
                '$or': [
                    {'is_spam': True},
                    {'is_offensive': True},
                    {'is_irrelevant': True},
                ],
                'status': CommentStatus.ACTIVE,
            }
        ).limit(limit)

    @classmethod
    async def count_comments_by_post(cls, post_id: str) -> int:
        """Count total comments for a post"""
        return await cls.count_documents(
            {'post_id': post_id, 'status': CommentStatus.ACTIVE, 'is_visible': True}
        )

    @classmethod
    async def count_replies_by_comment(cls, comment_id: str) -> int:
        """Count replies for a comment"""
        return await cls.count_documents(
            {
                'parent_comment_id': comment_id,
                'status': CommentStatus.ACTIVE,
                'is_visible': True,
            }
        )
