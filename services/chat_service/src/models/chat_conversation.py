from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime

# Constants
MIN_PARTICIPANTS_FOR_GROUP = 2


class ConversationType(str, Enum):
    """Conversation types"""

    DIRECT = "direct"
    GROUP = "group"
    CHANNEL = "channel"
    BROADCAST = "broadcast"
    SUPPORT = "support"


class ConversationStatus(str, Enum):
    """Conversation status"""

    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"
    MUTED = "muted"
    BLOCKED = "blocked"


class ConversationVisibility(str, Enum):
    """Conversation visibility"""

    PUBLIC = "public"
    PRIVATE = "private"
    SECRET = "secret"
    UNLISTED = "unlisted"


class ChatConversation(BaseDocument):
    """
    Chat conversation model for managing chat conversations and groups
    """

    # Basic information
    name = fields.StrField(help_text="Conversation name (for groups/channels)")
    description = fields.StrField(help_text="Conversation description")
    avatar_url = fields.StrField(help_text="Conversation avatar URL")

    # Conversation type and settings
    conversation_type = fields.StrField(
        required=True, choices=ConversationType, help_text="Type of conversation"
    )
    status = fields.StrField(
        choices=ConversationStatus,
        default=ConversationStatus.ACTIVE,
        help_text="Conversation status",
    )
    visibility = fields.StrField(
        choices=ConversationVisibility,
        default=ConversationVisibility.PRIVATE,
        help_text="Conversation visibility",
    )

    # Ownership and administration
    creator_id = fields.ObjectIdField(
        required=True, help_text="User who created the conversation"
    )
    admin_ids = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Administrator user IDs"
    )
    moderator_ids = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Moderator user IDs"
    )

    # Participants
    participant_ids = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Participant user IDs"
    )
    participant_count = fields.IntField(default=0, help_text="Number of participants")
    max_participants = fields.IntField(help_text="Maximum number of participants")

    # Message statistics
    message_count = fields.IntField(default=0, help_text="Total number of messages")
    last_message_id = fields.ObjectIdField(help_text="ID of the last message")
    last_message_at = fields.DateTimeField(help_text="Timestamp of the last message")
    last_message_by = fields.ObjectIdField(help_text="User who sent the last message")

    # Conversation settings
    allow_new_members = fields.BoolField(
        default=True, help_text="Whether new members can join"
    )
    require_approval = fields.BoolField(
        default=False, help_text="Whether new members need approval"
    )
    allow_file_sharing = fields.BoolField(
        default=True, help_text="Whether file sharing is allowed"
    )
    allow_media_sharing = fields.BoolField(
        default=True, help_text="Whether media sharing is allowed"
    )
    allow_link_sharing = fields.BoolField(
        default=True, help_text="Whether link sharing is allowed"
    )

    # Moderation settings
    enable_moderation = fields.BoolField(
        default=False, help_text="Whether moderation is enabled"
    )
    auto_delete_messages = fields.BoolField(
        default=False, help_text="Whether to auto-delete messages"
    )
    message_retention_days = fields.IntField(
        help_text="Message retention period in days"
    )
    profanity_filter = fields.BoolField(
        default=False, help_text="Whether profanity filter is enabled"
    )

    # Notification settings
    notification_settings = fields.DictField(
        default=dict, help_text="Default notification settings"
    )
    mention_notifications = fields.BoolField(
        default=True, help_text="Whether mention notifications are enabled"
    )
    message_notifications = fields.BoolField(
        default=True, help_text="Whether message notifications are enabled"
    )

    # Encryption and security
    is_encrypted = fields.BoolField(
        default=False, help_text="Whether conversation is encrypted"
    )
    encryption_key = fields.StrField(help_text="Encryption key for the conversation")
    end_to_end_encryption = fields.BoolField(
        default=False, help_text="Whether E2E encryption is enabled"
    )

    # Activity tracking
    is_active = fields.BoolField(
        default=True, help_text="Whether conversation is currently active"
    )
    last_activity_at = fields.DateTimeField(help_text="Last activity timestamp")
    activity_score = fields.FloatField(
        default=0.0, help_text="Conversation activity score"
    )

    # Related entities
    parent_conversation_id = fields.ObjectIdField(
        help_text="Parent conversation ID (for threads)"
    )
    related_post_id = fields.ObjectIdField(help_text="Related post ID")
    related_event_id = fields.ObjectIdField(help_text="Related event ID")
    related_group_id = fields.ObjectIdField(help_text="Related group ID")

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    # Expiration
    expires_at = fields.DateTimeField(help_text="Conversation expiration timestamp")

    class Meta:
        collection = "chat_conversations"
        indexes = [
            "creator_id",
            "conversation_type",
            "status",
            "visibility",
            "last_message_at",
            "last_activity_at",
            "parent_conversation_id",
            "related_post_id",
            "related_event_id",
            "related_group_id",
            "expires_at",
            ("conversation_type", "status"),
            ("creator_id", "conversation_type"),
            ("status", "last_message_at"),
            ("participant_ids", "status"),
        ]

    def add_participant(self, user_id: ObjectId, role: str = "member"):
        """Add participant to conversation"""
        if user_id not in self.participant_ids:
            self.participant_ids.append(user_id)
            self.participant_count = len(self.participant_ids)

            if role == "admin":
                self.add_admin(user_id)
            elif role == "moderator":
                self.add_moderator(user_id)

    def remove_participant(self, user_id: ObjectId):
        """Remove participant from conversation"""
        if user_id in self.participant_ids:
            self.participant_ids.remove(user_id)
            self.participant_count = len(self.participant_ids)

            # Remove from admin/moderator lists
            self.remove_admin(user_id)
            self.remove_moderator(user_id)

    def add_admin(self, user_id: ObjectId):
        """Add admin to conversation"""
        if user_id not in self.admin_ids:
            self.admin_ids.append(user_id)

    def remove_admin(self, user_id: ObjectId):
        """Remove admin from conversation"""
        if user_id in self.admin_ids:
            self.admin_ids.remove(user_id)

    def add_moderator(self, user_id: ObjectId):
        """Add moderator to conversation"""
        if user_id not in self.moderator_ids:
            self.moderator_ids.append(user_id)

    def remove_moderator(self, user_id: ObjectId):
        """Remove moderator from conversation"""
        if user_id in self.moderator_ids:
            self.moderator_ids.remove(user_id)

    def is_participant(self, user_id: ObjectId) -> bool:
        """Check if user is a participant"""
        return user_id in self.participant_ids

    def is_admin(self, user_id: ObjectId) -> bool:
        """Check if user is an admin"""
        return user_id in self.admin_ids or user_id == self.creator_id

    def is_moderator(self, user_id: ObjectId) -> bool:
        """Check if user is a moderator"""
        return user_id in self.moderator_ids or self.is_admin(user_id)

    def can_send_messages(self, user_id: ObjectId) -> bool:
        """Check if user can send messages"""
        return (
            self.is_participant(user_id) and self.status != ConversationStatus.BLOCKED
        )

    def can_add_members(self, user_id: ObjectId) -> bool:
        """Check if user can add members"""
        return self.is_admin(user_id) or (
            self.allow_new_members and self.is_moderator(user_id)
        )

    def can_remove_members(self, user_id: ObjectId) -> bool:
        """Check if user can remove members"""
        return self.is_admin(user_id)

    def can_moderate(self, user_id: ObjectId) -> bool:
        """Check if user can moderate the conversation"""
        return self.is_moderator(user_id)

    def update_last_message(self, message_id: ObjectId, user_id: ObjectId):
        """Update last message information"""
        self.last_message_id = message_id
        self.last_message_at = get_current_utc_datetime()
        self.last_message_by = user_id
        self.last_activity_at = get_current_utc_datetime()
        self.message_count += 1

    def increment_activity_score(self, score: float = 1.0):
        """Increment activity score"""
        self.activity_score += score
        self.last_activity_at = get_current_utc_datetime()

    def archive(self):
        """Archive the conversation"""
        self.status = ConversationStatus.ARCHIVED

    def unarchive(self):
        """Unarchive the conversation"""
        self.status = ConversationStatus.ACTIVE

    def mute(self):
        """Mute the conversation"""
        self.status = ConversationStatus.MUTED

    def unmute(self):
        """Unmute the conversation"""
        self.status = ConversationStatus.ACTIVE

    def block(self):
        """Block the conversation"""
        self.status = ConversationStatus.BLOCKED

    def unblock(self):
        """Unblock the conversation"""
        self.status = ConversationStatus.ACTIVE

    def is_direct_message(self) -> bool:
        """Check if this is a direct message conversation"""
        return self.conversation_type == ConversationType.DIRECT

    def is_group_chat(self) -> bool:
        """Check if this is a group chat"""
        return self.conversation_type == ConversationType.GROUP

    def is_channel(self) -> bool:
        """Check if this is a channel"""
        return self.conversation_type == ConversationType.CHANNEL

    def is_broadcast(self) -> bool:
        """Check if this is a broadcast"""
        return self.conversation_type == ConversationType.BROADCAST

    def is_support_chat(self) -> bool:
        """Check if this is a support chat"""
        return self.conversation_type == ConversationType.SUPPORT

    def get_other_participant(self, user_id: ObjectId) -> ObjectId | None:
        """Get the other participant in a direct message (for DM conversations)"""
        if (
            self.is_direct_message()
            and len(self.participant_ids) == MIN_PARTICIPANTS_FOR_GROUP
        ):
            return (
                self.participant_ids[0]
                if self.participant_ids[1] == user_id
                else self.participant_ids[1]
            )
        return None

    def is_expired(self) -> bool:
        """Check if conversation has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def set_notification_setting(self, key: str, value: Any):
        """Set notification setting"""
        if not self.notification_settings:
            self.notification_settings = {}
        self.notification_settings[key] = value

    def get_notification_setting(self, key: str, default: Any = None) -> Any:
        """Get notification setting"""
        return (
            self.notification_settings.get(key, default)
            if self.notification_settings
            else default
        )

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
            exclude_fields=['encryption_key', 'analytics_data', 'notification_settings']
        )

        # Add computed fields
        data['is_expired'] = self.is_expired()
        data['is_direct_message'] = self.is_direct_message()
        data['is_group_chat'] = self.is_group_chat()
        data['is_channel'] = self.is_channel()

        return data
