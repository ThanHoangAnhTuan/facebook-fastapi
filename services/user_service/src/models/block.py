"""
User blocking model for managing blocked users
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class BlockType(str, Enum):
    """Types of blocking"""

    USER = "user"
    PAGE = "page"
    GROUP = "group"
    APP = "app"


class BlockReason(str, Enum):
    """Common blocking reasons"""

    SPAM = "spam"
    HARASSMENT = "harassment"
    HATE_SPEECH = "hate_speech"
    VIOLENCE = "violence"
    NUDITY = "nudity"
    FALSE_INFORMATION = "false_information"
    INTELLECTUAL_PROPERTY = "intellectual_property"
    BULLYING = "bullying"
    INAPPROPRIATE_CONTENT = "inappropriate_content"
    OTHER = "other"


class UserBlock(BaseDocument):
    """
    User blocking model for managing blocked users, pages, groups, etc.
    """

    blocker_id = fields.ObjectIdField(required=True)
    blocked_id = fields.ObjectIdField(required=True)
    block_type = fields.StrField(default=BlockType.USER)

    # Blocking details
    reason = fields.StrField(allow_none=True)
    custom_reason = fields.StrField(allow_none=True)
    description = fields.StrField(allow_none=True)

    # Blocking scope
    block_messages = fields.BoolField(default=True)
    block_posts = fields.BoolField(default=True)
    block_comments = fields.BoolField(default=True)
    block_tags = fields.BoolField(default=True)
    block_invites = fields.BoolField(default=True)
    block_friend_requests = fields.BoolField(default=True)

    # Blocking duration
    is_permanent = fields.BoolField(default=True)
    expires_at = fields.DateTimeField(allow_none=True)

    # Blocking status
    is_active = fields.BoolField(default=True)
    unblocked_at = fields.DateTimeField(allow_none=True)
    unblocked_by = fields.ObjectIdField(allow_none=True)
    unblock_reason = fields.StrField(allow_none=True)

    # Additional metadata
    block_source = fields.StrField(allow_none=True)  # "manual", "automatic", "report"
    report_id = fields.ObjectIdField(allow_none=True)  # If blocked due to report
    admin_action = fields.BoolField(default=False)  # If blocked by admin

    class Meta:
        collection_name = "user_blocks"
        indexes = [
            ("blocker_id", "blocked_id", "block_type"),
            "blocker_id",
            "blocked_id",
            "block_type",
            "is_active",
            "expires_at",
        ]

    def is_expired(self) -> bool:
        """Check if block has expired"""
        if self.is_permanent or not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def is_effective(self) -> bool:
        """Check if block is currently effective"""
        return self.is_active and not self.is_expired()

    def unblock(self, unblocked_by: str | None = None, reason: str | None = None):
        """Unblock the user"""
        self.is_active = False
        self.unblocked_at = get_current_utc_datetime()
        self.unblocked_by = unblocked_by
        self.unblock_reason = reason

    def extend_block(self, duration_hours: int):
        """Extend block duration"""
        if self.is_permanent:
            return

        if self.expires_at:
            self.expires_at += timedelta(hours=duration_hours)
        else:
            self.expires_at = get_current_utc_datetime() + timedelta(
                hours=duration_hours
            )

    def make_permanent(self):
        """Make block permanent"""
        self.is_permanent = True
        self.expires_at = None

    def set_temporary_block(self, duration_hours: int):
        """Set temporary block"""
        self.is_permanent = False
        self.expires_at = get_current_utc_datetime() + timedelta(hours=duration_hours)

    def update_block_scope(
        self,
        block_messages: bool | None = None,
        block_posts: bool | None = None,
        block_comments: bool | None = None,
        block_tags: bool | None = None,
        block_invites: bool | None = None,
        block_friend_requests: bool | None = None,
    ):
        """Update blocking scope"""
        if block_messages is not None:
            self.block_messages = block_messages
        if block_posts is not None:
            self.block_posts = block_posts
        if block_comments is not None:
            self.block_comments = block_comments
        if block_tags is not None:
            self.block_tags = block_tags
        if block_invites is not None:
            self.block_invites = block_invites
        if block_friend_requests is not None:
            self.block_friend_requests = block_friend_requests

    def get_block_scope(self) -> dict[str, bool]:
        """Get current blocking scope"""
        return {
            'block_messages': self.block_messages,
            'block_posts': self.block_posts,
            'block_comments': self.block_comments,
            'block_tags': self.block_tags,
            'block_invites': self.block_invites,
            'block_friend_requests': self.block_friend_requests,
        }

    def to_dict(self) -> dict[str, Any]:
        """Convert block to dictionary"""
        return {
            'id': str(self.id),
            'blocker_id': str(self.blocker_id),
            'blocked_id': str(self.blocked_id),
            'block_type': self.block_type,
            'reason': self.reason,
            'custom_reason': self.custom_reason,
            'description': self.description,
            'block_messages': self.block_messages,
            'block_posts': self.block_posts,
            'block_comments': self.block_comments,
            'block_tags': self.block_tags,
            'block_invites': self.block_invites,
            'block_friend_requests': self.block_friend_requests,
            'is_permanent': self.is_permanent,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'is_active': self.is_active,
            'unblocked_at': (
                self.unblocked_at.isoformat() if self.unblocked_at else None
            ),
            'unblocked_by': str(self.unblocked_by) if self.unblocked_by else None,
            'unblock_reason': self.unblock_reason,
            'block_source': self.block_source,
            'report_id': str(self.report_id) if self.report_id else None,
            'admin_action': self.admin_action,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_active_blocks(cls, blocker_id: str, block_type: str | None = None):
        """Find active blocks for a user"""
        query = {
            'blocker_id': blocker_id,
            'is_active': True,
            '$or': [
                {'is_permanent': True},
                {'expires_at': {'$gt': get_current_utc_datetime()}},
            ],
        }

        if block_type:
            query['block_type'] = block_type

        return cls.find(query)

    @classmethod
    async def find_blocked_by(cls, blocked_id: str, block_type: str | None = None):
        """Find who has blocked a user"""
        query = {
            'blocked_id': blocked_id,
            'is_active': True,
            '$or': [
                {'is_permanent': True},
                {'expires_at': {'$gt': get_current_utc_datetime()}},
            ],
        }

        if block_type:
            query['block_type'] = block_type

        return cls.find(query)

    @classmethod
    async def is_blocked(
        cls, blocker_id: str, blocked_id: str, block_type: str = BlockType.USER
    ) -> bool:
        """Check if user is blocked"""
        query = {
            'blocker_id': blocker_id,
            'blocked_id': blocked_id,
            'block_type': block_type,
            'is_active': True,
            '$or': [
                {'is_permanent': True},
                {'expires_at': {'$gt': get_current_utc_datetime()}},
            ],
        }

        block = await cls.find_one(query)
        return block is not None

    @classmethod
    async def get_mutual_blocks(cls, user1_id: str, user2_id: str) -> list['UserBlock']:
        """Get mutual blocks between two users"""
        query = {
            '$and': [
                {
                    '$or': [
                        {'blocker_id': user1_id, 'blocked_id': user2_id},
                        {'blocker_id': user2_id, 'blocked_id': user1_id},
                    ]
                },
                {'is_active': True},
                {
                    '$or': [
                        {'is_permanent': True},
                        {'expires_at': {'$gt': get_current_utc_datetime()}},
                    ]
                },
            ]
        }

        return await cls.find(query).to_list(None)

    @classmethod
    async def cleanup_expired_blocks(cls):
        """Clean up expired blocks"""
        query = {
            'is_active': True,
            'is_permanent': False,
            'expires_at': {'$lte': get_current_utc_datetime()},
        }

        expired_blocks = await cls.find(query).to_list(None)
        for block in expired_blocks:
            block.unblock(reason="expired")
            await block.save()

        return len(expired_blocks)
