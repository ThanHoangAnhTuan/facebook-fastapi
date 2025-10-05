from datetime import datetime, timedelta
from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class ParticipantRole(str, Enum):
    """Participant roles"""

    MEMBER = "member"
    MODERATOR = "moderator"
    ADMIN = "admin"
    OWNER = "owner"
    GUEST = "guest"
    BOT = "bot"


class ParticipantStatus(str, Enum):
    """Participant status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    MUTED = "muted"
    BANNED = "banned"
    LEFT = "left"
    REMOVED = "removed"
    PENDING = "pending"


class NotificationLevel(str, Enum):
    """Notification levels"""

    ALL = "all"
    MENTIONS = "mentions"
    NONE = "none"
    CUSTOM = "custom"


class ChatParticipant(BaseDocument):
    """
    Chat participant model for managing user participation in conversations
    """

    # Basic information
    conversation_id = fields.ObjectIdField(required=True, help_text="Conversation ID")
    user_id = fields.ObjectIdField(required=True, help_text="User ID")
    role = fields.StrField(
        choices=ParticipantRole,
        default=ParticipantRole.MEMBER,
        help_text="Participant role",
    )
    status = fields.StrField(
        choices=ParticipantStatus,
        default=ParticipantStatus.ACTIVE,
        help_text="Participant status",
    )

    # Join information
    joined_at = fields.DateTimeField(
        default=get_current_utc_datetime, help_text="Join timestamp"
    )
    invited_by = fields.ObjectIdField(help_text="User who invited this participant")
    invitation_accepted_at = fields.DateTimeField(
        help_text="Invitation acceptance timestamp"
    )
    left_at = fields.DateTimeField(help_text="Leave timestamp")
    removed_at = fields.DateTimeField(help_text="Removal timestamp")
    removed_by = fields.ObjectIdField(help_text="User who removed this participant")

    # Activity tracking
    last_seen_at = fields.DateTimeField(help_text="Last seen timestamp")
    last_activity_at = fields.DateTimeField(help_text="Last activity timestamp")
    is_online = fields.BoolField(
        default=False, help_text="Whether user is currently online"
    )
    is_typing = fields.BoolField(
        default=False, help_text="Whether user is currently typing"
    )
    typing_started_at = fields.DateTimeField(help_text="Typing start timestamp")

    # Message statistics
    message_count = fields.IntField(default=0, help_text="Number of messages sent")
    unread_count = fields.IntField(default=0, help_text="Number of unread messages")
    last_read_message_id = fields.ObjectIdField(help_text="ID of last read message")
    last_read_at = fields.DateTimeField(help_text="Last read timestamp")

    # Notification settings
    notification_level = fields.StrField(
        choices=NotificationLevel,
        default=NotificationLevel.ALL,
        help_text="Notification level",
    )
    notification_settings = fields.DictField(
        default=dict, help_text="Detailed notification settings"
    )
    mute_until = fields.DateTimeField(help_text="Mute until timestamp")
    is_muted = fields.BoolField(default=False, help_text="Whether participant is muted")

    # Permissions
    can_send_messages = fields.BoolField(
        default=True, help_text="Whether can send messages"
    )
    can_send_media = fields.BoolField(default=True, help_text="Whether can send media")
    can_add_members = fields.BoolField(
        default=False, help_text="Whether can add members"
    )
    can_remove_members = fields.BoolField(
        default=False, help_text="Whether can remove members"
    )
    can_edit_conversation = fields.BoolField(
        default=False, help_text="Whether can edit conversation"
    )
    can_delete_messages = fields.BoolField(
        default=False, help_text="Whether can delete messages"
    )
    can_pin_messages = fields.BoolField(
        default=False, help_text="Whether can pin messages"
    )
    can_manage_roles = fields.BoolField(
        default=False, help_text="Whether can manage roles"
    )

    # Custom settings
    nickname = fields.StrField(help_text="Custom nickname in this conversation")
    display_name = fields.StrField(help_text="Display name override")
    avatar_url = fields.StrField(help_text="Custom avatar URL for this conversation")
    custom_settings = fields.DictField(
        default=dict, help_text="Custom participant settings"
    )

    # Moderation
    is_restricted = fields.BoolField(
        default=False, help_text="Whether participant is restricted"
    )
    restriction_reason = fields.StrField(help_text="Reason for restriction")
    restricted_until = fields.DateTimeField(help_text="Restriction end timestamp")
    warning_count = fields.IntField(default=0, help_text="Number of warnings received")

    # Analytics
    activity_score = fields.FloatField(default=0.0, help_text="Activity score")
    engagement_score = fields.FloatField(default=0.0, help_text="Engagement score")
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "chat_participants"
        indexes = [
            "conversation_id",
            "user_id",
            "role",
            "status",
            "joined_at",
            "last_seen_at",
            "last_activity_at",
            "is_online",
            "is_typing",
            "mute_until",
            "restricted_until",
            ("conversation_id", "user_id"),
            ("conversation_id", "status"),
            ("user_id", "status"),
            ("conversation_id", "role"),
            ("conversation_id", "last_activity_at"),
        ]

    def join_conversation(self, invited_by: ObjectId | None = None):
        """Join the conversation"""
        self.status = ParticipantStatus.ACTIVE
        self.joined_at = get_current_utc_datetime()
        if invited_by:
            self.invited_by = invited_by
            self.invitation_accepted_at = get_current_utc_datetime()

    def leave_conversation(self):
        """Leave the conversation"""
        self.status = ParticipantStatus.LEFT
        self.left_at = get_current_utc_datetime()

    def remove_from_conversation(self, removed_by: ObjectId):
        """Remove participant from conversation"""
        self.status = ParticipantStatus.REMOVED
        self.removed_at = get_current_utc_datetime()
        self.removed_by = removed_by

    def ban_participant(self, banned_by: ObjectId, reason: str | None = None):
        """Ban participant from conversation"""
        self.status = ParticipantStatus.BANNED
        self.removed_at = get_current_utc_datetime()
        self.removed_by = banned_by
        self.restriction_reason = reason

    def unban_participant(self):
        """Unban participant"""
        self.status = ParticipantStatus.ACTIVE
        self.removed_at = None
        self.removed_by = None
        self.restriction_reason = None

    def mute_participant(
        self, duration_hours: int | None = None, reason: str | None = None
    ):
        """Mute participant"""
        self.is_muted = True
        if duration_hours:
            self.mute_until = get_current_utc_datetime() + timedelta(
                hours=duration_hours
            )
        self.restriction_reason = reason

    def unmute_participant(self):
        """Unmute participant"""
        self.is_muted = False
        self.mute_until = None
        self.restriction_reason = None

    def restrict_participant(self, until: datetime, reason: str | None = None):
        """Restrict participant"""
        self.is_restricted = True
        self.restricted_until = until
        self.restriction_reason = reason

    def unrestrict_participant(self):
        """Remove participant restriction"""
        self.is_restricted = False
        self.restricted_until = None
        self.restriction_reason = None

    def promote_to_admin(self, promoted_by: ObjectId):
        """Promote participant to admin"""
        self.role = ParticipantRole.ADMIN
        self.can_add_members = True
        self.can_remove_members = True
        self.can_edit_conversation = True
        self.can_delete_messages = True
        self.can_pin_messages = True
        self.can_manage_roles = True

    def promote_to_moderator(self, promoted_by: ObjectId):
        """Promote participant to moderator"""
        self.role = ParticipantRole.MODERATOR
        self.can_delete_messages = True
        self.can_pin_messages = True

    def demote_to_member(self, demoted_by: ObjectId):
        """Demote participant to member"""
        self.role = ParticipantRole.MEMBER
        self.can_add_members = False
        self.can_remove_members = False
        self.can_edit_conversation = False
        self.can_delete_messages = False
        self.can_pin_messages = False
        self.can_manage_roles = False

    def update_last_seen(self):
        """Update last seen timestamp"""
        self.last_seen_at = get_current_utc_datetime()
        self.is_online = True

    def update_last_activity(self):
        """Update last activity timestamp"""
        self.last_activity_at = get_current_utc_datetime()

    def set_typing_status(self, is_typing: bool):
        """Set typing status"""
        self.is_typing = is_typing
        if is_typing:
            self.typing_started_at = get_current_utc_datetime()
        else:
            self.typing_started_at = None

    def mark_message_as_read(self, message_id: ObjectId):
        """Mark message as read"""
        self.last_read_message_id = message_id
        self.last_read_at = get_current_utc_datetime()
        self.unread_count = 0

    def increment_unread_count(self):
        """Increment unread message count"""
        self.unread_count += 1

    def reset_unread_count(self):
        """Reset unread message count"""
        self.unread_count = 0

    def increment_message_count(self):
        """Increment sent message count"""
        self.message_count += 1

    def add_warning(self, reason: str | None = None):
        """Add warning to participant"""
        self.warning_count += 1
        if reason:
            self.restriction_reason = reason

    def clear_warnings(self):
        """Clear all warnings"""
        self.warning_count = 0
        self.restriction_reason = None

    def set_notification_level(self, level: NotificationLevel):
        """Set notification level"""
        self.notification_level = level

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

    def set_custom_setting(self, key: str, value: Any):
        """Set custom setting"""
        if not self.custom_settings:
            self.custom_settings = {}
        self.custom_settings[key] = value

    def get_custom_setting(self, key: str, default: Any = None) -> Any:
        """Get custom setting"""
        return (
            self.custom_settings.get(key, default) if self.custom_settings else default
        )

    def is_owner(self) -> bool:
        """Check if participant is owner"""
        return self.role == ParticipantRole.OWNER

    def is_admin(self) -> bool:
        """Check if participant is admin"""
        return self.role == ParticipantRole.ADMIN

    def is_moderator(self) -> bool:
        """Check if participant is moderator"""
        return self.role == ParticipantRole.MODERATOR

    def is_member(self) -> bool:
        """Check if participant is member"""
        return self.role == ParticipantRole.MEMBER

    def is_guest(self) -> bool:
        """Check if participant is guest"""
        return self.role == ParticipantRole.GUEST

    def is_bot(self) -> bool:
        """Check if participant is bot"""
        return self.role == ParticipantRole.BOT

    def is_active(self) -> bool:
        """Check if participant is active"""
        return self.status == ParticipantStatus.ACTIVE

    def is_muted_now(self) -> bool:
        """Check if participant is currently muted"""
        if not self.is_muted:
            return False
        if self.mute_until and get_current_utc_datetime() > self.mute_until:
            self.is_muted = False
            self.mute_until = None
            return False
        return True

    def is_restricted_now(self) -> bool:
        """Check if participant is currently restricted"""
        if not self.is_restricted:
            return False
        if self.restricted_until and get_current_utc_datetime() > self.restricted_until:
            self.is_restricted = False
            self.restricted_until = None
            return False
        return True

    def can_send_message(self) -> bool:
        """Check if participant can send messages"""
        return (
            self.is_active()
            and not self.is_muted_now()
            and not self.is_restricted_now()
            and self.can_send_messages
        )

    def can_manage_conversation(self) -> bool:
        """Check if participant can manage conversation"""
        return self.is_admin() or self.is_owner()

    def can_moderate(self) -> bool:
        """Check if participant can moderate"""
        return self.is_moderator() or self.is_admin() or self.is_owner()

    def get_typing_duration(self) -> int | None:
        """Get typing duration in seconds"""
        if self.is_typing and self.typing_started_at:
            duration = get_current_utc_datetime() - self.typing_started_at
            return int(duration.total_seconds())
        return None

    def get_time_since_last_seen(self) -> int | None:
        """Get time since last seen in seconds"""
        if self.last_seen_at:
            duration = get_current_utc_datetime() - self.last_seen_at
            return int(duration.total_seconds())
        return None

    def get_time_since_last_activity(self) -> int | None:
        """Get time since last activity in seconds"""
        if self.last_activity_at:
            duration = get_current_utc_datetime() - self.last_activity_at
            return int(duration.total_seconds())
        return None

    def update_activity_score(self, score: float):
        """Update activity score"""
        self.activity_score += score

    def update_engagement_score(self, score: float):
        """Update engagement score"""
        self.engagement_score += score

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
            exclude_fields=[
                'analytics_data',
                'custom_settings',
                'notification_settings',
                'restriction_reason',
                'removed_by',
            ]
        )

        # Add computed fields
        data['is_muted_now'] = self.is_muted_now()
        data['is_restricted_now'] = self.is_restricted_now()
        data['can_send_message'] = self.can_send_message()
        data['can_manage_conversation'] = self.can_manage_conversation()
        data['can_moderate'] = self.can_moderate()
        data['typing_duration'] = self.get_typing_duration()
        data['time_since_last_seen'] = self.get_time_since_last_seen()
        data['time_since_last_activity'] = self.get_time_since_last_activity()

        return data
