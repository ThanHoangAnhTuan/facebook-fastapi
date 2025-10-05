from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class ReactionType(str, Enum):
    """Reaction types"""

    LIKE = "like"
    LOVE = "love"
    LAUGH = "laugh"
    WOW = "wow"
    SAD = "sad"
    ANGRY = "angry"
    THUMBS_UP = "thumbs_up"
    THUMBS_DOWN = "thumbs_down"
    HEART = "heart"
    FIRE = "fire"
    CLAP = "clap"
    PARTY = "party"
    CUSTOM = "custom"


class ReactionStatus(str, Enum):
    """Reaction status"""

    ACTIVE = "active"
    REMOVED = "removed"
    HIDDEN = "hidden"


class ChatReaction(BaseDocument):
    """
    Chat reaction model for managing message reactions
    """

    # Basic information
    message_id = fields.ObjectIdField(required=True, help_text="Message ID")
    conversation_id = fields.ObjectIdField(required=True, help_text="Conversation ID")
    user_id = fields.ObjectIdField(required=True, help_text="User who reacted")
    reaction_type = fields.StrField(
        required=True, choices=ReactionType, help_text="Type of reaction"
    )
    status = fields.StrField(
        choices=ReactionStatus,
        default=ReactionStatus.ACTIVE,
        help_text="Reaction status",
    )

    # Reaction details
    custom_emoji = fields.StrField(help_text="Custom emoji for custom reactions")
    reaction_text = fields.StrField(help_text="Text representation of reaction")
    intensity = fields.IntField(default=1, help_text="Reaction intensity (1-5)")

    # Timing
    reacted_at = fields.DateTimeField(
        default=get_current_utc_datetime, help_text="Reaction timestamp"
    )
    removed_at = fields.DateTimeField(help_text="Removal timestamp")

    # Context
    client_timestamp = fields.DateTimeField(help_text="Client-side timestamp")
    device_info = fields.DictField(default=dict, help_text="Device information")
    location_info = fields.DictField(default=dict, help_text="Location information")

    # Analytics
    view_count = fields.IntField(
        default=0, help_text="Number of times reaction was viewed"
    )
    share_count = fields.IntField(
        default=0, help_text="Number of times reaction was shared"
    )
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "chat_reactions"
        indexes = [
            "message_id",
            "conversation_id",
            "user_id",
            "reaction_type",
            "status",
            "reacted_at",
            ("message_id", "user_id"),
            ("message_id", "reaction_type"),
            ("conversation_id", "reaction_type"),
            ("user_id", "reaction_type"),
            ("message_id", "status"),
        ]

    def remove_reaction(self):
        """Remove the reaction"""
        self.status = ReactionStatus.REMOVED
        self.removed_at = get_current_utc_datetime()

    def hide_reaction(self):
        """Hide the reaction"""
        self.status = ReactionStatus.HIDDEN

    def show_reaction(self):
        """Show the reaction"""
        self.status = ReactionStatus.ACTIVE

    def is_active(self) -> bool:
        """Check if reaction is active"""
        return self.status == ReactionStatus.ACTIVE

    def is_removed(self) -> bool:
        """Check if reaction is removed"""
        return self.status == ReactionStatus.REMOVED

    def is_hidden(self) -> bool:
        """Check if reaction is hidden"""
        return self.status == ReactionStatus.HIDDEN

    def is_custom_reaction(self) -> bool:
        """Check if reaction is custom"""
        return self.reaction_type == ReactionType.CUSTOM

    def get_reaction_display(self) -> str:
        """Get reaction display text/emoji"""
        if self.is_custom_reaction() and self.custom_emoji:
            return self.custom_emoji

        # Default emoji mappings
        emoji_map = {
            ReactionType.LIKE: "👍",
            ReactionType.LOVE: "❤️",
            ReactionType.LAUGH: "😂",
            ReactionType.WOW: "😮",
            ReactionType.SAD: "😢",
            ReactionType.ANGRY: "😠",
            ReactionType.THUMBS_UP: "👍",
            ReactionType.THUMBS_DOWN: "👎",
            ReactionType.HEART: "❤️",
            ReactionType.FIRE: "🔥",
            ReactionType.CLAP: "👏",
            ReactionType.PARTY: "🎉",
        }

        return emoji_map.get(self.reaction_type, "👍")

    def increment_view_count(self):
        """Increment view count"""
        self.view_count += 1

    def increment_share_count(self):
        """Increment share count"""
        self.share_count += 1

    def set_analytics_data(self, key: str, value: Any):
        """Set analytics data"""
        if not self.analytics_data:
            self.analytics_data = {}
        self.analytics_data[key] = value

    def get_analytics_data(self, key: str, default: Any = None) -> Any:
        """Get analytics data"""
        return self.analytics_data.get(key, default) if self.analytics_data else default

    def to_public_dict(self) -> dict[str, Any]:
        """Convert to public dictionary, excluding sensitive information"""
        data = self.to_dict(
            exclude_fields=['analytics_data', 'device_info', 'location_info']
        )

        # Add computed fields
        data['reaction_display'] = self.get_reaction_display()
        data['is_active'] = self.is_active()
        data['is_removed'] = self.is_removed()
        data['is_hidden'] = self.is_hidden()
        data['is_custom_reaction'] = self.is_custom_reaction()

        return data
