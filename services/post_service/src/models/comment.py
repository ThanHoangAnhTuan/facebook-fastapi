"""
Comment model for post service
"""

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


class Comment(BaseDocument):
    """
    Comment model for managing comments on posts
    """

    # Basic information
    post_id = fields.ObjectIdField(required=True)
    author_id = fields.ObjectIdField(required=True)
    content = fields.StrField(required=True, max_length=2000)

    # Comment hierarchy
    parent_comment_id = fields.ObjectIdField(allow_none=True)  # For replies
    root_comment_id = fields.ObjectIdField(allow_none=True)  # For nested replies

    # Comment status
    status = fields.StrField(default=CommentStatus.ACTIVE)

    # Engagement metrics
    likes_count = fields.IntField(default=0)
    replies_count = fields.IntField(default=0)
    reactions_count = fields.IntField(default=0)

    # Comment metadata
    mentions = fields.ListField(fields.ObjectIdField(), default=list)
    tags = fields.ListField(fields.StrField(), default=list)

    # Media attachments
    media_files = fields.ListField(fields.ObjectIdField(), default=list)

    # Comment settings
    is_pinned = fields.BoolField(default=False)
    is_featured = fields.BoolField(default=False)

    # Moderation
    is_moderated = fields.BoolField(default=False)
    moderation_status = fields.StrField(allow_none=True)
    moderation_notes = fields.StrField(allow_none=True)
    moderated_by = fields.ObjectIdField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)

    # Content analysis
    content_score = fields.FloatField(allow_none=True)
    sentiment_score = fields.FloatField(allow_none=True)
    language = fields.StrField(default="en")

    # Comment depth (for nested comments)
    depth = fields.IntField(default=0)
    max_depth = fields.IntField(default=3)  # Maximum nesting depth

    # Comment visibility
    is_visible = fields.BoolField(default=True)
    hidden_reason = fields.StrField(allow_none=True)

    # Comment editing
    is_edited = fields.BoolField(default=False)
    edited_at = fields.DateTimeField(allow_none=True)
    edit_count = fields.IntField(default=0)

    # Comment reactions summary
    reactions_summary = fields.DictField(
        default=dict
    )  # Format: {"like": 5, "love": 3, "laugh": 1}

    class Meta:
        collection_name = "comments"
        indexes = [
            "post_id",
            "author_id",
            "parent_comment_id",
            "root_comment_id",
            "status",
            "is_visible",
            "is_pinned",
            "is_featured",
            "created_at",
            "depth",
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

    def hide(self, reason: str | None = None):
        """Hide the comment"""
        self.is_visible = False
        self.hidden_reason = reason

    def show(self):
        """Show the comment"""
        self.is_visible = True
        self.hidden_reason = None

    def delete_comment(self):
        """Soft delete the comment"""
        self.status = CommentStatus.DELETED
        self.is_visible = False

    def restore(self):
        """Restore deleted comment"""
        if self.status == CommentStatus.DELETED:
            self.status = CommentStatus.ACTIVE
            self.is_visible = True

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

    def edit_comment(self, new_content: str):
        """Edit the comment content"""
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
        self, content_score: float, sentiment_score: float, language: str
    ):
        """Set content analysis results"""
        self.content_score = content_score
        self.sentiment_score = sentiment_score
        self.language = language

    def set_depth(self, depth: int):
        """Set comment depth"""
        self.depth = depth

    def to_dict(self) -> dict[str, Any]:
        """Convert comment to dictionary"""
        return {
            'id': str(self.id),
            'post_id': str(self.post_id),
            'author_id': str(self.author_id),
            'content': self.content,
            'parent_comment_id': (
                str(self.parent_comment_id) if self.parent_comment_id else None
            ),
            'root_comment_id': (
                str(self.root_comment_id) if self.root_comment_id else None
            ),
            'status': self.status,
            'likes_count': self.likes_count,
            'replies_count': self.replies_count,
            'reactions_count': self.reactions_count,
            'mentions': [str(mention) for mention in self.mentions],
            'tags': self.tags,
            'media_files': [str(media) for media in self.media_files],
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
            'depth': self.depth,
            'max_depth': self.max_depth,
            'is_visible': self.is_visible,
            'hidden_reason': self.hidden_reason,
            'is_edited': self.is_edited,
            'edited_at': self.edited_at.isoformat() if self.edited_at else None,
            'edit_count': self.edit_count,
            'reactions_summary': self.reactions_summary,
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
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_by_author(cls, author_id: str, limit: int = 50, skip: int = 0):
        """Find comments by author"""
        return (
            cls.find({'author_id': author_id, 'status': CommentStatus.ACTIVE})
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
            .sort([('likes_count', -1), ('reactions_count', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_comment_thread(cls, root_comment_id: str):
        """Find entire comment thread"""
        return cls.find(
            {
                '$or': [{'id': root_comment_id}, {'root_comment_id': root_comment_id}],
                'status': CommentStatus.ACTIVE,
                'is_visible': True,
            }
        ).sort([('created_at', 1)])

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
