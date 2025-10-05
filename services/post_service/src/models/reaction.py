"""
Reaction model for post service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime

# Intensity constants
MIN_INTENSITY = 1
MAX_INTENSITY = 5


class ReactionType(str, Enum):
    """Reaction types"""

    LIKE = "like"
    LOVE = "love"
    LAUGH = "laugh"
    WOW = "wow"
    SAD = "sad"
    ANGRY = "angry"
    CARE = "care"
    HAHA = "haha"
    THUMBS_UP = "thumbs_up"
    THUMBS_DOWN = "thumbs_down"
    HEART = "heart"
    FIRE = "fire"
    CLAP = "clap"
    PARTY = "party"


class Reaction(BaseDocument):
    """
    Reaction model for managing reactions on posts and comments
    """

    # Basic information
    user_id = fields.ObjectIdField(required=True)
    target_type = fields.StrField(required=True)  # "post" or "comment"
    target_id = fields.ObjectIdField(required=True)

    # Reaction details
    reaction_type = fields.StrField(required=True)
    intensity = fields.IntField(default=1)  # 1-5 scale for reaction intensity

    # Reaction metadata
    is_anonymous = fields.BoolField(default=False)
    is_public = fields.BoolField(default=True)

    # Reaction status
    is_active = fields.BoolField(default=True)
    deactivated_at = fields.DateTimeField(allow_none=True)
    deactivation_reason = fields.StrField(allow_none=True)

    # Reaction context
    context = fields.DictField(default=dict)  # Additional context data
    source = fields.StrField(allow_none=True)  # "web", "mobile", "api"

    # Reaction analytics
    view_count = fields.IntField(default=0)
    share_count = fields.IntField(default=0)

    class Meta:
        collection_name = "reactions"
        indexes = [
            ("user_id", "target_type", "target_id"),
            "user_id",
            "target_type",
            "target_id",
            "reaction_type",
            "is_active",
            "created_at",
        ]

    def deactivate(self, reason: str | None = None):
        """Deactivate the reaction"""
        self.is_active = False
        self.deactivated_at = get_current_utc_datetime()
        self.deactivation_reason = reason

    def reactivate(self):
        """Reactivate the reaction"""
        self.is_active = True
        self.deactivated_at = None
        self.deactivation_reason = None

    def change_reaction(self, new_reaction_type: str):
        """Change reaction type"""
        self.reaction_type = new_reaction_type

    def set_intensity(self, intensity: int):
        """Set reaction intensity (1-5)"""
        if MIN_INTENSITY <= intensity <= MAX_INTENSITY:
            self.intensity = intensity

    def set_anonymous(self, is_anonymous: bool):
        """Set reaction as anonymous"""
        self.is_anonymous = is_anonymous

    def set_public(self, is_public: bool):
        """Set reaction as public"""
        self.is_public = is_public

    def add_context(self, key: str, value: Any):
        """Add context data"""
        if not self.context:
            self.context = {}
        self.context[key] = value

    def get_context(self, key: str, default: Any = None) -> Any:
        """Get context data"""
        if not self.context:
            return default
        return self.context.get(key, default)

    def remove_context(self, key: str):
        """Remove context data"""
        if self.context and key in self.context:
            del self.context[key]

    def increment_view(self):
        """Increment view count"""
        self.view_count += 1

    def increment_share(self):
        """Increment share count"""
        self.share_count += 1

    def is_valid(self) -> bool:
        """Check if reaction is valid"""
        return self.is_active

    def to_dict(self) -> dict[str, Any]:
        """Convert reaction to dictionary"""
        return {
            'id': str(self.id),
            'user_id': str(self.user_id),
            'target_type': self.target_type,
            'target_id': str(self.target_id),
            'reaction_type': self.reaction_type,
            'intensity': self.intensity,
            'is_anonymous': self.is_anonymous,
            'is_public': self.is_public,
            'is_active': self.is_active,
            'deactivated_at': (
                self.deactivated_at.isoformat() if self.deactivated_at else None
            ),
            'deactivation_reason': self.deactivation_reason,
            'context': self.context,
            'source': self.source,
            'view_count': self.view_count,
            'share_count': self.share_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_target(
        cls, target_type: str, target_id: str, reaction_type: str | None = None
    ):
        """Find reactions by target"""
        query = {'target_type': target_type, 'target_id': target_id, 'is_active': True}
        if reaction_type:
            query['reaction_type'] = reaction_type
        return cls.find(query)

    @classmethod
    async def find_by_user(cls, user_id: str, target_type: str | None = None):
        """Find reactions by user"""
        query = {'user_id': user_id, 'is_active': True}
        if target_type:
            query['target_type'] = target_type
        return cls.find(query)

    @classmethod
    async def find_user_reaction(cls, user_id: str, target_type: str, target_id: str):
        """Find user's reaction to a specific target"""
        return await cls.find_one(
            {
                'user_id': user_id,
                'target_type': target_type,
                'target_id': target_id,
                'is_active': True,
            }
        )

    @classmethod
    async def count_reactions_by_target(
        cls, target_type: str, target_id: str, reaction_type: str | None = None
    ) -> int:
        """Count reactions by target"""
        query = {'target_type': target_type, 'target_id': target_id, 'is_active': True}
        if reaction_type:
            query['reaction_type'] = reaction_type
        return await cls.count_documents(query)

    @classmethod
    async def get_reaction_summary(
        cls, target_type: str, target_id: str
    ) -> dict[str, int]:
        """Get reaction summary for a target"""
        # This would need to be implemented with MongoDB aggregation
        # For now, return empty dict
        return {}

    @classmethod
    async def get_top_reactions(
        cls, target_type: str, target_id: str, limit: int = 5
    ) -> list[dict[str, Any]]:
        """Get top reactions for a target"""
        # This would need to be implemented with MongoDB aggregation
        # For now, return empty list
        return []

    @classmethod
    async def find_recent_reactions(
        cls, target_type: str, target_id: str, limit: int = 20
    ):
        """Find recent reactions for a target"""
        return (
            cls.find(
                {'target_type': target_type, 'target_id': target_id, 'is_active': True}
            )
            .sort([('created_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_reactions_by_type(cls, reaction_type: str, limit: int = 100):
        """Find reactions by type"""
        return (
            cls.find({'reaction_type': reaction_type, 'is_active': True})
            .sort([('created_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_anonymous_reactions(cls, target_type: str, target_id: str):
        """Find anonymous reactions for a target"""
        return cls.find(
            {
                'target_type': target_type,
                'target_id': target_id,
                'is_anonymous': True,
                'is_active': True,
            }
        )

    @classmethod
    async def find_public_reactions(cls, target_type: str, target_id: str):
        """Find public reactions for a target"""
        return cls.find(
            {
                'target_type': target_type,
                'target_id': target_id,
                'is_public': True,
                'is_active': True,
            }
        )

    @classmethod
    async def cleanup_deactivated_reactions(cls):
        """Clean up deactivated reactions older than 30 days"""
        cutoff_date = get_current_utc_datetime() - timedelta(days=30)

        deactivated_reactions = await cls.find(
            {'is_active': False, 'deactivated_at': {'$lte': cutoff_date}}
        ).to_list(None)

        for reaction in deactivated_reactions:
            await reaction.delete()

        return len(deactivated_reactions)

    @classmethod
    async def get_user_reaction_stats(cls, user_id: str) -> dict[str, int]:
        """Get user reaction statistics"""
        # This would need to be implemented with MongoDB aggregation
        # For now, return empty dict
        return {}

    @classmethod
    async def find_most_reacted_content(cls, target_type: str, limit: int = 20):
        """Find most reacted content"""
        # This would need to be implemented with MongoDB aggregation
        # For now, return empty list
        return []
