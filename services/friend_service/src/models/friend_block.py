"""
Friend block model for friend service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class BlockType(str, Enum):
    """Block types"""

    USER = "user"
    FRIEND = "friend"
    REQUEST = "request"
    RECOMMENDATION = "recommendation"
    MESSAGE = "message"
    POST = "post"
    COMMENT = "comment"
    GROUP = "group"
    PAGE = "page"
    EVENT = "event"
    CONTENT = "content"
    KEYWORD = "keyword"
    DOMAIN = "domain"
    IP_ADDRESS = "ip_address"
    DEVICE = "device"
    LOCATION = "location"
    TEMPORARY = "temporary"
    PERMANENT = "permanent"


class BlockReason(str, Enum):
    """Block reasons"""

    SPAM = "spam"
    HARASSMENT = "harassment"
    INAPPROPRIATE_CONTENT = "inappropriate_content"
    FAKE_ACCOUNT = "fake_account"
    IMPERSONATION = "impersonation"
    BULLYING = "bullying"
    HATE_SPEECH = "hate_speech"
    VIOLENCE = "violence"
    SEXUAL_CONTENT = "sexual_content"
    SCAM = "scam"
    FRAUD = "fraud"
    COPYRIGHT_VIOLATION = "copyright_violation"
    PRIVACY_VIOLATION = "privacy_violation"
    TERMS_VIOLATION = "terms_violation"
    COMMUNITY_GUIDELINES = "community_guidelines"
    UNWANTED_CONTACT = "unwanted_contact"
    STALKING = "stalking"
    THREATS = "threats"
    MISINFORMATION = "misinformation"
    MANIPULATION = "manipulation"
    AUTOMATED_BEHAVIOR = "automated_behavior"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"
    SECURITY_RISK = "security_risk"
    PERSONAL_REASONS = "personal_reasons"
    OTHER = "other"


class FriendBlock(BaseDocument):
    """
    Friend block model for managing user blocks
    """

    # Basic information
    blocker_id = fields.ObjectIdField(required=True)
    blocked_id = fields.ObjectIdField(required=True)

    # Block details
    block_type = fields.StrField(required=True)
    reason = fields.StrField(allow_none=True)
    description = fields.StrField(max_length=500, allow_none=True)

    # Block settings
    is_permanent = fields.BoolField(default=False)
    is_active = fields.BoolField(default=True)
    is_visible = fields.BoolField(default=True)

    # Block scope
    block_messages = fields.BoolField(default=True)
    block_posts = fields.BoolField(default=True)
    block_comments = fields.BoolField(default=True)
    block_friend_requests = fields.BoolField(default=True)
    block_recommendations = fields.BoolField(default=True)
    block_notifications = fields.BoolField(default=True)
    block_profile_view = fields.BoolField(default=True)
    block_search_results = fields.BoolField(default=True)

    # Block timestamps
    blocked_at = fields.DateTimeField(default=get_current_utc_datetime)
    expires_at = fields.DateTimeField(allow_none=True)
    unblocked_at = fields.DateTimeField(allow_none=True)

    # Block metadata
    block_source = fields.StrField(
        allow_none=True
    )  # "user", "admin", "system", "report"
    block_context = fields.DictField(default=dict)
    block_evidence = fields.ListField(fields.StrField(), default=list)

    # Block moderation
    is_moderated = fields.BoolField(default=False)
    moderation_status = fields.StrField(allow_none=True)
    moderation_notes = fields.StrField(allow_none=True)
    moderated_by = fields.ObjectIdField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)

    # Block appeals
    is_appealed = fields.BoolField(default=False)
    appeal_reason = fields.StrField(allow_none=True)
    appeal_submitted_at = fields.DateTimeField(allow_none=True)
    appeal_status = fields.StrField(allow_none=True)
    appeal_reviewed_at = fields.DateTimeField(allow_none=True)
    appeal_reviewed_by = fields.ObjectIdField(allow_none=True)
    appeal_notes = fields.StrField(allow_none=True)

    # Block analytics
    view_count = fields.IntField(default=0)
    report_count = fields.IntField(default=0)
    appeal_count = fields.IntField(default=0)

    # Block context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)

    class Meta:
        collection_name = "friend_blocks"
        indexes = [
            ("blocker_id", "blocked_id"),
            "blocker_id",
            "blocked_id",
            "block_type",
            "reason",
            "is_permanent",
            "is_active",
            "blocked_at",
            "expires_at",
            "created_at",
        ]

    def check_is_active(self) -> bool:
        """Check if block is active"""
        return self.is_active

    def check_is_permanent(self) -> bool:
        """Check if block is permanent"""
        return self.is_permanent

    def check_is_visible(self) -> bool:
        """Check if block is visible"""
        return self.is_visible

    def is_expired(self) -> bool:
        """Check if block has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def check_is_moderated(self) -> bool:
        """Check if block is moderated"""
        return self.is_moderated

    def check_is_appealed(self) -> bool:
        """Check if block is appealed"""
        return self.is_appealed

    def activate(self):
        """Activate block"""
        self.is_active = True

    def deactivate(self):
        """Deactivate block"""
        self.is_active = False

    def make_permanent(self):
        """Make block permanent"""
        self.is_permanent = True
        self.expires_at = None

    def make_temporary(self, hours: int):
        """Make block temporary"""
        self.is_permanent = False
        self.expires_at = get_current_utc_datetime() + timedelta(hours=hours)

    def unblock(self):
        """Unblock user"""
        self.is_active = False
        self.unblocked_at = get_current_utc_datetime()

    def set_visible(self, is_visible: bool):
        """Set block visibility"""
        self.is_visible = is_visible

    def set_reason(self, reason: str, description: str | None = None):
        """Set block reason"""
        self.reason = reason
        if description:
            self.description = description

    def set_block_scope(
        self,
        messages: bool = True,
        posts: bool = True,
        comments: bool = True,
        friend_requests: bool = True,
        recommendations: bool = True,
        notifications: bool = True,
        profile_view: bool = True,
        search_results: bool = True,
    ):
        """Set block scope"""
        self.block_messages = messages
        self.block_posts = posts
        self.block_comments = comments
        self.block_friend_requests = friend_requests
        self.block_recommendations = recommendations
        self.block_notifications = notifications
        self.block_profile_view = profile_view
        self.block_search_results = search_results

    def add_evidence(self, evidence: str):
        """Add block evidence"""
        if evidence not in self.block_evidence:
            self.block_evidence.append(evidence)

    def remove_evidence(self, evidence: str):
        """Remove block evidence"""
        if evidence in self.block_evidence:
            self.block_evidence.remove(evidence)

    def set_context(self, key: str, value: Any):
        """Set block context"""
        if not self.block_context:
            self.block_context = {}
        self.block_context[key] = value

    def get_context(self, key: str, default: Any = None) -> Any:
        """Get block context"""
        if not self.block_context:
            return default
        return self.block_context.get(key, default)

    def moderate(self, status: str, notes: str, moderated_by: str):
        """Moderate the block"""
        self.is_moderated = True
        self.moderation_status = status
        self.moderation_notes = notes
        self.moderated_by = moderated_by
        self.moderated_at = get_current_utc_datetime()

    def submit_appeal(self, reason: str):
        """Submit block appeal"""
        self.is_appealed = True
        self.appeal_reason = reason
        self.appeal_submitted_at = get_current_utc_datetime()
        self.appeal_status = "pending"
        self.appeal_count += 1

    def review_appeal(self, status: str, notes: str, reviewed_by: str):
        """Review block appeal"""
        self.appeal_status = status
        self.appeal_notes = notes
        self.appeal_reviewed_by = reviewed_by
        self.appeal_reviewed_at = get_current_utc_datetime()

    def increment_view(self):
        """Increment view count"""
        self.view_count += 1

    def increment_report(self):
        """Increment report count"""
        self.report_count += 1

    def get_block_duration(self) -> int | None:
        """Get block duration in hours"""
        if not self.blocked_at:
            return None

        end_time = self.unblocked_at or get_current_utc_datetime()
        duration = end_time - self.blocked_at
        return int(duration.total_seconds() / 3600)

    def is_recent(self, hours: int = 24) -> bool:
        """Check if block is recent"""
        if not self.blocked_at:
            return False

        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)
        return self.blocked_at > cutoff_time

    def to_dict(self) -> dict[str, Any]:
        """Convert block to dictionary"""
        return {
            'id': str(self.id),
            'blocker_id': str(self.blocker_id),
            'blocked_id': str(self.blocked_id),
            'block_type': self.block_type,
            'reason': self.reason,
            'description': self.description,
            'is_permanent': self.is_permanent,
            'is_active': self.is_active,
            'is_visible': self.is_visible,
            'block_messages': self.block_messages,
            'block_posts': self.block_posts,
            'block_comments': self.block_comments,
            'block_friend_requests': self.block_friend_requests,
            'block_recommendations': self.block_recommendations,
            'block_notifications': self.block_notifications,
            'block_profile_view': self.block_profile_view,
            'block_search_results': self.block_search_results,
            'blocked_at': self.blocked_at.isoformat(),
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'unblocked_at': (
                self.unblocked_at.isoformat() if self.unblocked_at else None
            ),
            'block_source': self.block_source,
            'block_context': self.block_context,
            'block_evidence': self.block_evidence,
            'is_moderated': self.is_moderated,
            'moderation_status': self.moderation_status,
            'moderation_notes': self.moderation_notes,
            'moderated_by': str(self.moderated_by) if self.moderated_by else None,
            'moderated_at': (
                self.moderated_at.isoformat() if self.moderated_at else None
            ),
            'is_appealed': self.is_appealed,
            'appeal_reason': self.appeal_reason,
            'appeal_submitted_at': (
                self.appeal_submitted_at.isoformat()
                if self.appeal_submitted_at
                else None
            ),
            'appeal_status': self.appeal_status,
            'appeal_reviewed_at': (
                self.appeal_reviewed_at.isoformat() if self.appeal_reviewed_at else None
            ),
            'appeal_reviewed_by': (
                str(self.appeal_reviewed_by) if self.appeal_reviewed_by else None
            ),
            'appeal_notes': self.appeal_notes,
            'view_count': self.view_count,
            'report_count': self.report_count,
            'appeal_count': self.appeal_count,
            'context': self.context,
            'source': self.source,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_blocker(
        cls,
        blocker_id: str,
        block_type: str | None = None,
        limit: int = 50,
        skip: int = 0,
    ):
        """Find blocks by blocker"""
        query = {'blocker_id': blocker_id}
        if block_type:
            query['block_type'] = block_type
        return cls.find(query).sort([('blocked_at', -1)]).limit(limit).skip(skip)

    @classmethod
    async def find_by_blocked(
        cls,
        blocked_id: str,
        block_type: str | None = None,
        limit: int = 50,
        skip: int = 0,
    ):
        """Find blocks by blocked user"""
        query = {'blocked_id': blocked_id}
        if block_type:
            query['block_type'] = block_type
        return cls.find(query).sort([('blocked_at', -1)]).limit(limit).skip(skip)

    @classmethod
    async def find_active_blocks(cls, blocker_id: str, limit: int = 50):
        """Find active blocks"""
        return (
            cls.find({'blocker_id': blocker_id, 'is_active': True})
            .sort([('blocked_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_permanent_blocks(cls, blocker_id: str, limit: int = 50):
        """Find permanent blocks"""
        return (
            cls.find(
                {'blocker_id': blocker_id, 'is_permanent': True, 'is_active': True}
            )
            .sort([('blocked_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_temporary_blocks(cls, blocker_id: str, limit: int = 50):
        """Find temporary blocks"""
        return (
            cls.find(
                {
                    'blocker_id': blocker_id,
                    'is_permanent': False,
                    'is_active': True,
                    'expires_at': {'$gt': get_current_utc_datetime()},
                }
            )
            .sort([('expires_at', 1)])
            .limit(limit)
        )

    @classmethod
    async def find_expired_blocks(cls, limit: int = 100):
        """Find expired blocks"""
        return cls.find(
            {'expires_at': {'$lte': get_current_utc_datetime()}, 'is_active': True}
        ).limit(limit)

    @classmethod
    async def find_recent_blocks(cls, hours: int = 24, limit: int = 50):
        """Find recent blocks"""
        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)

        return (
            cls.find({'blocked_at': {'$gte': cutoff_time}})
            .sort([('blocked_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_appealed_blocks(cls, limit: int = 50):
        """Find appealed blocks"""
        return (
            cls.find({'is_appealed': True, 'appeal_status': 'pending'})
            .sort([('appeal_submitted_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_blocks_by_reason(cls, reason: str, limit: int = 50):
        """Find blocks by reason"""
        return cls.find({'reason': reason}).sort([('blocked_at', -1)]).limit(limit)

    @classmethod
    async def count_active_blocks(cls, blocker_id: str) -> int:
        """Count active blocks"""
        return await cls.count_documents({'blocker_id': blocker_id, 'is_active': True})

    @classmethod
    async def count_blocks_by_reason(cls, reason: str) -> int:
        """Count blocks by reason"""
        return await cls.count_documents({'reason': reason})

    @classmethod
    async def count_appealed_blocks(cls) -> int:
        """Count appealed blocks"""
        return await cls.count_documents(
            {'is_appealed': True, 'appeal_status': 'pending'}
        )

    @classmethod
    async def cleanup_expired_blocks(cls):
        """Clean up expired blocks"""
        expired_blocks = await cls.find_expired_blocks().to_list(None)

        for block in expired_blocks:
            block.deactivate()
            await block.save()

        return len(expired_blocks)
