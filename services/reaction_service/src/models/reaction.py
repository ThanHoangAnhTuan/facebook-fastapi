"""
Reaction model for reaction service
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
    DISLIKE = "dislike"
    CONFUSED = "confused"
    CELEBRATE = "celebrate"
    SUPPORT = "support"
    INSIGHTFUL = "insightful"
    FUNNY = "funny"


class ReactionStatus(str, Enum):
    """Reaction status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    DELETED = "deleted"
    HIDDEN = "hidden"
    MODERATED = "moderated"


class Reaction(BaseDocument):
    """
    Reaction model for managing reactions across the platform
    """

    # Basic information
    user_id = fields.ObjectIdField(required=True)
    target_type = fields.StrField(
        required=True
    )  # "post", "comment", "reply", "story", "photo", "video"
    target_id = fields.ObjectIdField(required=True)
    target_author_id = fields.ObjectIdField(
        required=True
    )  # Author of the content being reacted to

    # Reaction details
    reaction_type = fields.StrField(required=True)
    intensity = fields.IntField(default=1)  # 1-5 scale for reaction intensity
    reaction_text = fields.StrField(
        max_length=500, allow_none=True
    )  # Optional text with reaction

    # Reaction status
    status = fields.StrField(default=ReactionStatus.ACTIVE)

    # Reaction metadata
    is_anonymous = fields.BoolField(default=False)
    is_public = fields.BoolField(default=True)
    is_visible = fields.BoolField(default=True)

    # Reaction context
    context = fields.DictField(default=dict)  # Additional context data
    source = fields.StrField(allow_none=True)  # "web", "mobile", "api", "bot"

    # Reaction analytics
    view_count = fields.IntField(default=0)
    share_count = fields.IntField(default=0)
    click_count = fields.IntField(default=0)

    # Reaction settings
    is_highlighted = fields.BoolField(default=False)
    is_featured = fields.BoolField(default=False)
    is_trending = fields.BoolField(default=False)

    # Reaction moderation
    is_moderated = fields.BoolField(default=False)
    moderation_status = fields.StrField(allow_none=True)
    moderation_notes = fields.StrField(allow_none=True)
    moderated_by = fields.ObjectIdField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)

    # Reaction relationships
    related_reactions = fields.ListField(fields.ObjectIdField(), default=list)
    reaction_chain = fields.ListField(
        fields.ObjectIdField(), default=list
    )  # For reaction chains

    # Reaction notifications
    notification_sent = fields.BoolField(default=False)
    notification_recipients = fields.ListField(fields.ObjectIdField(), default=list)

    # Reaction timing
    reaction_duration = fields.IntField(
        allow_none=True
    )  # Duration in seconds if applicable
    reaction_timestamp = fields.DateTimeField(default=get_current_utc_datetime)

    # Reaction scoring
    reaction_score = fields.FloatField(default=0.0)
    engagement_score = fields.FloatField(default=0.0)
    popularity_score = fields.FloatField(default=0.0)

    # Reaction tags
    reaction_tags = fields.ListField(fields.StrField(), default=list)

    # Reaction expiration
    expires_at = fields.DateTimeField(allow_none=True)
    is_temporary = fields.BoolField(default=False)

    class Meta:
        collection_name = "reactions"
        indexes = [
            ("user_id", "target_type", "target_id"),
            "user_id",
            "target_type",
            "target_id",
            "target_author_id",
            "reaction_type",
            "status",
            "is_public",
            "is_visible",
            "is_trending",
            "reaction_timestamp",
            "expires_at",
            "created_at",
        ]

    def is_active(self) -> bool:
        """Check if reaction is active"""
        return self.status == ReactionStatus.ACTIVE

    def is_inactive(self) -> bool:
        """Check if reaction is inactive"""
        return self.status == ReactionStatus.INACTIVE

    def is_deleted(self) -> bool:
        """Check if reaction is deleted"""
        return self.status == ReactionStatus.DELETED

    def is_hidden(self) -> bool:
        """Check if reaction is hidden"""
        return self.status == ReactionStatus.HIDDEN

    def is_expired(self) -> bool:
        """Check if reaction has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def activate(self):
        """Activate the reaction"""
        self.status = ReactionStatus.ACTIVE
        self.is_visible = True

    def deactivate(self):
        """Deactivate the reaction"""
        self.status = ReactionStatus.INACTIVE
        self.is_visible = False

    def delete_reaction(self):
        """Soft delete the reaction"""
        self.status = ReactionStatus.DELETED
        self.is_visible = False

    def restore(self):
        """Restore deleted reaction"""
        if self.status == ReactionStatus.DELETED:
            self.status = ReactionStatus.ACTIVE
            self.is_visible = True

    def hide(self):
        """Hide the reaction"""
        self.status = ReactionStatus.HIDDEN
        self.is_visible = False

    def show(self):
        """Show the reaction"""
        if self.status == ReactionStatus.HIDDEN:
            self.status = ReactionStatus.ACTIVE
            self.is_visible = True

    def change_reaction(self, new_reaction_type: str, intensity: int = 1):
        """Change reaction type and intensity"""
        self.reaction_type = new_reaction_type
        self.intensity = intensity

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

    def set_visible(self, is_visible: bool):
        """Set reaction visibility"""
        self.is_visible = is_visible

    def highlight(self):
        """Highlight the reaction"""
        self.is_highlighted = True

    def unhighlight(self):
        """Unhighlight the reaction"""
        self.is_highlighted = False

    def feature(self):
        """Feature the reaction"""
        self.is_featured = True

    def unfeature(self):
        """Unfeature the reaction"""
        self.is_featured = False

    def mark_trending(self):
        """Mark reaction as trending"""
        self.is_trending = True

    def unmark_trending(self):
        """Unmark reaction as trending"""
        self.is_trending = False

    def moderate(self, status: str, notes: str, moderated_by: str):
        """Moderate the reaction"""
        self.is_moderated = True
        self.moderation_status = status
        self.moderation_notes = notes
        self.moderated_by = moderated_by
        self.moderated_at = get_current_utc_datetime()
        self.status = ReactionStatus.MODERATED

    def add_related_reaction(self, reaction_id: str):
        """Add related reaction"""
        if reaction_id not in self.related_reactions:
            self.related_reactions.append(reaction_id)

    def remove_related_reaction(self, reaction_id: str):
        """Remove related reaction"""
        if reaction_id in self.related_reactions:
            self.related_reactions.remove(reaction_id)

    def add_reaction_chain(self, reaction_id: str):
        """Add reaction to chain"""
        if reaction_id not in self.reaction_chain:
            self.reaction_chain.append(reaction_id)

    def remove_reaction_chain(self, reaction_id: str):
        """Remove reaction from chain"""
        if reaction_id in self.reaction_chain:
            self.reaction_chain.remove(reaction_id)

    def increment_view(self):
        """Increment view count"""
        self.view_count += 1

    def increment_share(self):
        """Increment share count"""
        self.share_count += 1

    def increment_click(self):
        """Increment click count"""
        self.click_count += 1

    def add_reaction_tag(self, tag: str):
        """Add reaction tag"""
        if tag not in self.reaction_tags:
            self.reaction_tags.append(tag)

    def remove_reaction_tag(self, tag: str):
        """Remove reaction tag"""
        if tag in self.reaction_tags:
            self.reaction_tags.remove(tag)

    def set_reaction_score(self, score: float):
        """Set reaction score"""
        self.reaction_score = score

    def set_engagement_score(self, score: float):
        """Set engagement score"""
        self.engagement_score = score

    def set_popularity_score(self, score: float):
        """Set popularity score"""
        self.popularity_score = score

    def set_temporary(self, duration_hours: int):
        """Set reaction as temporary"""
        self.is_temporary = True
        self.expires_at = get_current_utc_datetime() + timedelta(hours=duration_hours)

    def make_permanent(self):
        """Make reaction permanent"""
        self.is_temporary = False
        self.expires_at = None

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

    def is_positive_reaction(self) -> bool:
        """Check if reaction is positive"""
        positive_reactions = [
            ReactionType.LIKE,
            ReactionType.LOVE,
            ReactionType.LAUGH,
            ReactionType.WOW,
            ReactionType.CARE,
            ReactionType.HAHA,
            ReactionType.THUMBS_UP,
            ReactionType.HEART,
            ReactionType.FIRE,
            ReactionType.CLAP,
            ReactionType.PARTY,
            ReactionType.CELEBRATE,
            ReactionType.SUPPORT,
            ReactionType.INSIGHTFUL,
            ReactionType.FUNNY,
        ]
        return self.reaction_type in positive_reactions

    def is_negative_reaction(self) -> bool:
        """Check if reaction is negative"""
        negative_reactions = [
            ReactionType.SAD,
            ReactionType.ANGRY,
            ReactionType.THUMBS_DOWN,
            ReactionType.DISLIKE,
            ReactionType.CONFUSED,
        ]
        return self.reaction_type in negative_reactions

    def is_neutral_reaction(self) -> bool:
        """Check if reaction is neutral"""
        return not (self.is_positive_reaction() or self.is_negative_reaction())

    def get_reaction_weight(self) -> float:
        """Get reaction weight based on type and intensity"""
        base_weights = {
            ReactionType.LIKE: 1.0,
            ReactionType.LOVE: 2.0,
            ReactionType.LAUGH: 1.5,
            ReactionType.WOW: 1.5,
            ReactionType.SAD: -1.0,
            ReactionType.ANGRY: -2.0,
            ReactionType.CARE: 1.5,
            ReactionType.HAHA: 1.5,
            ReactionType.THUMBS_UP: 1.0,
            ReactionType.THUMBS_DOWN: -1.0,
            ReactionType.HEART: 2.0,
            ReactionType.FIRE: 2.5,
            ReactionType.CLAP: 1.5,
            ReactionType.PARTY: 2.0,
            ReactionType.DISLIKE: -1.5,
            ReactionType.CONFUSED: -0.5,
            ReactionType.CELEBRATE: 2.0,
            ReactionType.SUPPORT: 1.5,
            ReactionType.INSIGHTFUL: 2.0,
            ReactionType.FUNNY: 1.5,
        }

        base_weight = base_weights.get(self.reaction_type, 0.0)
        return base_weight * (self.intensity / 5.0)

    def get_engagement_rate(self) -> float:
        """Calculate engagement rate"""
        if self.view_count == 0:
            return 0.0
        return ((self.share_count + self.click_count) / self.view_count) * 100

    def is_recent(self, hours: int = 24) -> bool:
        """Check if reaction is recent"""
        if not self.reaction_timestamp:
            return False

        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)
        return self.reaction_timestamp > cutoff_time

    def to_dict(self) -> dict[str, Any]:
        """Convert reaction to dictionary"""
        return {
            'id': str(self.id),
            'user_id': str(self.user_id),
            'target_type': self.target_type,
            'target_id': str(self.target_id),
            'target_author_id': str(self.target_author_id),
            'reaction_type': self.reaction_type,
            'intensity': self.intensity,
            'reaction_text': self.reaction_text,
            'status': self.status,
            'is_anonymous': self.is_anonymous,
            'is_public': self.is_public,
            'is_visible': self.is_visible,
            'context': self.context,
            'source': self.source,
            'view_count': self.view_count,
            'share_count': self.share_count,
            'click_count': self.click_count,
            'is_highlighted': self.is_highlighted,
            'is_featured': self.is_featured,
            'is_trending': self.is_trending,
            'is_moderated': self.is_moderated,
            'moderation_status': self.moderation_status,
            'moderation_notes': self.moderation_notes,
            'moderated_by': str(self.moderated_by) if self.moderated_by else None,
            'moderated_at': (
                self.moderated_at.isoformat() if self.moderated_at else None
            ),
            'related_reactions': [str(reaction) for reaction in self.related_reactions],
            'reaction_chain': [str(reaction) for reaction in self.reaction_chain],
            'notification_sent': self.notification_sent,
            'notification_recipients': [
                str(recipient) for recipient in self.notification_recipients
            ],
            'reaction_duration': self.reaction_duration,
            'reaction_timestamp': (
                self.reaction_timestamp.isoformat() if self.reaction_timestamp else None
            ),
            'reaction_score': self.reaction_score,
            'engagement_score': self.engagement_score,
            'popularity_score': self.popularity_score,
            'reaction_tags': self.reaction_tags,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'is_temporary': self.is_temporary,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_target(
        cls, target_type: str, target_id: str, reaction_type: str | None = None
    ):
        """Find reactions by target"""
        query = {
            'target_type': target_type,
            'target_id': target_id,
            'status': ReactionStatus.ACTIVE,
            'is_visible': True,
        }
        if reaction_type:
            query['reaction_type'] = reaction_type
        return cls.find(query)

    @classmethod
    async def find_by_user(cls, user_id: str, target_type: str | None = None):
        """Find reactions by user"""
        query = {'user_id': user_id, 'status': ReactionStatus.ACTIVE}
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
                'status': ReactionStatus.ACTIVE,
            }
        )

    @classmethod
    async def find_trending_reactions(cls, limit: int = 50):
        """Find trending reactions"""
        return (
            cls.find(
                {
                    'is_trending': True,
                    'status': ReactionStatus.ACTIVE,
                    'is_visible': True,
                }
            )
            .sort([('popularity_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_featured_reactions(cls, limit: int = 50):
        """Find featured reactions"""
        return (
            cls.find(
                {
                    'is_featured': True,
                    'status': ReactionStatus.ACTIVE,
                    'is_visible': True,
                }
            )
            .sort([('reaction_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_recent_reactions(cls, hours: int = 24, limit: int = 100):
        """Find recent reactions"""
        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)

        return (
            cls.find(
                {
                    'reaction_timestamp': {'$gte': cutoff_time},
                    'status': ReactionStatus.ACTIVE,
                    'is_visible': True,
                }
            )
            .sort([('reaction_timestamp', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_positive_reactions(cls, target_type: str, target_id: str):
        """Find positive reactions for a target"""
        positive_types = [
            ReactionType.LIKE,
            ReactionType.LOVE,
            ReactionType.LAUGH,
            ReactionType.WOW,
            ReactionType.CARE,
            ReactionType.HAHA,
            ReactionType.THUMBS_UP,
            ReactionType.HEART,
            ReactionType.FIRE,
            ReactionType.CLAP,
            ReactionType.PARTY,
            ReactionType.CELEBRATE,
            ReactionType.SUPPORT,
            ReactionType.INSIGHTFUL,
            ReactionType.FUNNY,
        ]

        return cls.find(
            {
                'target_type': target_type,
                'target_id': target_id,
                'reaction_type': {'$in': positive_types},
                'status': ReactionStatus.ACTIVE,
                'is_visible': True,
            }
        )

    @classmethod
    async def find_negative_reactions(cls, target_type: str, target_id: str):
        """Find negative reactions for a target"""
        negative_types = [
            ReactionType.SAD,
            ReactionType.ANGRY,
            ReactionType.THUMBS_DOWN,
            ReactionType.DISLIKE,
            ReactionType.CONFUSED,
        ]

        return cls.find(
            {
                'target_type': target_type,
                'target_id': target_id,
                'reaction_type': {'$in': negative_types},
                'status': ReactionStatus.ACTIVE,
                'is_visible': True,
            }
        )

    @classmethod
    async def count_reactions_by_target(
        cls, target_type: str, target_id: str, reaction_type: str | None = None
    ) -> int:
        """Count reactions by target"""
        query = {
            'target_type': target_type,
            'target_id': target_id,
            'status': ReactionStatus.ACTIVE,
            'is_visible': True,
        }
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
    async def get_reaction_sentiment(
        cls, target_type: str, target_id: str
    ) -> dict[str, float]:
        """Get reaction sentiment for a target"""
        reactions = await cls.find_by_target(target_type, target_id).to_list(None)

        positive_count = 0
        negative_count = 0
        neutral_count = 0
        total_count = len(reactions)

        for reaction in reactions:
            if reaction.is_positive_reaction():
                positive_count += 1
            elif reaction.is_negative_reaction():
                negative_count += 1
            else:
                neutral_count += 1

        if total_count == 0:
            return {'positive': 0.0, 'negative': 0.0, 'neutral': 0.0}

        return {
            'positive': (positive_count / total_count) * 100,
            'negative': (negative_count / total_count) * 100,
            'neutral': (neutral_count / total_count) * 100,
        }

    @classmethod
    async def cleanup_expired_reactions(cls):
        """Clean up expired reactions"""
        expired_reactions = await cls.find(
            {'expires_at': {'$lte': get_current_utc_datetime()}, 'is_temporary': True}
        ).to_list(None)

        for reaction in expired_reactions:
            await reaction.delete()

        return len(expired_reactions)
