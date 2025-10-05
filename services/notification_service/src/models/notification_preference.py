from enum import Enum
from typing import Any

from umongo import fields

from core.constant import DateTimeFormat
from core.models import BaseDocument
from core.utils import get_current_timestamp


class PreferenceLevel(str, Enum):
    """Preference levels"""

    ALL = "all"
    IMPORTANT = "important"
    MENTIONS = "mentions"
    NONE = "none"
    CUSTOM = "custom"


class NotificationPreference(BaseDocument):
    """
    Notification preference model for managing user notification preferences
    """

    # Basic information
    user_id = fields.ObjectIdField(required=True, help_text="User ID")

    # Global preferences
    global_enabled = fields.BoolField(
        default=True, help_text="Whether notifications are globally enabled"
    )
    quiet_hours_enabled = fields.BoolField(
        default=False, help_text="Whether quiet hours are enabled"
    )
    quiet_hours_start = fields.StrField(help_text="Quiet hours start time (HH:MM)")
    quiet_hours_end = fields.StrField(help_text="Quiet hours end time (HH:MM)")
    quiet_hours_timezone = fields.StrField(
        default="UTC", help_text="Quiet hours timezone"
    )

    # Channel preferences
    email_enabled = fields.BoolField(
        default=True, help_text="Whether email notifications are enabled"
    )
    sms_enabled = fields.BoolField(
        default=False, help_text="Whether SMS notifications are enabled"
    )
    push_enabled = fields.BoolField(
        default=True, help_text="Whether push notifications are enabled"
    )
    in_app_enabled = fields.BoolField(
        default=True, help_text="Whether in-app notifications are enabled"
    )

    # Notification type preferences
    friend_request_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Friend request notification preference",
    )
    friend_accepted_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Friend accepted notification preference",
    )
    post_like_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.MENTIONS,
        help_text="Post like notification preference",
    )
    post_comment_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Post comment notification preference",
    )
    post_share_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Post share notification preference",
    )
    post_mention_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Post mention notification preference",
    )
    comment_like_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.MENTIONS,
        help_text="Comment like notification preference",
    )
    comment_reply_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Comment reply notification preference",
    )
    comment_mention_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Comment mention notification preference",
    )
    message_received_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Message received notification preference",
    )
    message_mention_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Message mention notification preference",
    )
    chat_invitation_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Chat invitation notification preference",
    )
    event_invitation_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Event invitation notification preference",
    )
    event_reminder_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Event reminder notification preference",
    )
    group_invitation_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Group invitation notification preference",
    )
    system_update_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.IMPORTANT,
        help_text="System update notification preference",
    )
    security_alert_preference = fields.StrField(
        choices=PreferenceLevel,
        default=PreferenceLevel.ALL,
        help_text="Security alert notification preference",
    )

    # Frequency preferences
    digest_enabled = fields.BoolField(
        default=False, help_text="Whether digest notifications are enabled"
    )
    digest_frequency = fields.StrField(
        default="daily", help_text="Digest frequency (hourly, daily, weekly)"
    )
    digest_time = fields.StrField(default="09:00", help_text="Digest time (HH:MM)")
    digest_timezone = fields.StrField(default="UTC", help_text="Digest timezone")

    # Batching preferences
    batch_enabled = fields.BoolField(
        default=True, help_text="Whether notification batching is enabled"
    )
    batch_delay_minutes = fields.IntField(default=5, help_text="Batch delay in minutes")
    batch_max_size = fields.IntField(default=10, help_text="Maximum batch size")

    # Priority preferences
    high_priority_immediate = fields.BoolField(
        default=True,
        help_text="Whether high priority notifications are sent immediately",
    )
    urgent_override_quiet = fields.BoolField(
        default=True, help_text="Whether urgent notifications override quiet hours"
    )

    # Custom preferences
    custom_preferences = fields.DictField(
        default=dict, help_text="Custom notification preferences"
    )

    # Device preferences
    device_preferences = fields.DictField(
        default=dict, help_text="Device-specific preferences"
    )

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "notification_preferences"
        indexes = [
            "user_id",
            "global_enabled",
            "email_enabled",
            "sms_enabled",
            "push_enabled",
            "in_app_enabled",
            "digest_enabled",
            "batch_enabled",
        ]

    def get_preference_for_type(self, notification_type: str) -> str:
        """Get preference level for a specific notification type"""
        preference_map = {
            "friend_request": self.friend_request_preference,
            "friend_accepted": self.friend_accepted_preference,
            "post_like": self.post_like_preference,
            "post_comment": self.post_comment_preference,
            "post_share": self.post_share_preference,
            "post_mention": self.post_mention_preference,
            "comment_like": self.comment_like_preference,
            "comment_reply": self.comment_reply_preference,
            "comment_mention": self.comment_mention_preference,
            "message_received": self.message_received_preference,
            "message_mention": self.message_mention_preference,
            "chat_invitation": self.chat_invitation_preference,
            "event_invitation": self.event_invitation_preference,
            "event_reminder": self.event_reminder_preference,
            "group_invitation": self.group_invitation_preference,
            "system_update": self.system_update_preference,
            "security_alert": self.security_alert_preference,
        }
        return preference_map.get(notification_type, PreferenceLevel.ALL)

    def set_preference_for_type(self, notification_type: str, preference: str):
        """Set preference level for a specific notification type"""
        preference_map = {
            "friend_request": "friend_request_preference",
            "friend_accepted": "friend_accepted_preference",
            "post_like": "post_like_preference",
            "post_comment": "post_comment_preference",
            "post_share": "post_share_preference",
            "post_mention": "post_mention_preference",
            "comment_like": "comment_like_preference",
            "comment_reply": "comment_reply_preference",
            "comment_mention": "comment_mention_preference",
            "message_received": "message_received_preference",
            "message_mention": "message_mention_preference",
            "chat_invitation": "chat_invitation_preference",
            "event_invitation": "event_invitation_preference",
            "event_reminder": "event_reminder_preference",
            "group_invitation": "group_invitation_preference",
            "system_update": "system_update_preference",
            "security_alert": "security_alert_preference",
        }

        if notification_type in preference_map:
            setattr(self, preference_map[notification_type], preference)

    def is_notification_enabled(
        self, notification_type: str, priority: str = "normal"
    ) -> bool:
        """Check if notification is enabled for a specific type and priority"""
        if not self.global_enabled:
            return False

        preference = self.get_preference_for_type(notification_type)

        preference_checks = {
            PreferenceLevel.NONE: lambda: False,
            PreferenceLevel.ALL: lambda: True,
            PreferenceLevel.IMPORTANT: lambda: priority
            in ["high", "urgent", "critical"],
            PreferenceLevel.MENTIONS: lambda: "mention" in notification_type.lower(),
            PreferenceLevel.CUSTOM: lambda: self.get_custom_preference(
                notification_type, True
            ),
        }

        return preference_checks.get(preference, lambda: True)()

    def is_channel_enabled(self, channel: str) -> bool:
        """Check if a specific channel is enabled"""
        channel_map = {
            "email": self.email_enabled,
            "sms": self.sms_enabled,
            "push": self.push_enabled,
            "in_app": self.in_app_enabled,
        }
        return channel_map.get(channel, False)

    def enable_channel(self, channel: str):
        """Enable a specific channel"""
        if channel == "email":
            self.email_enabled = True
        elif channel == "sms":
            self.sms_enabled = True
        elif channel == "push":
            self.push_enabled = True
        elif channel == "in_app":
            self.in_app_enabled = True

    def disable_channel(self, channel: str):
        """Disable a specific channel"""
        if channel == "email":
            self.email_enabled = False
        elif channel == "sms":
            self.sms_enabled = False
        elif channel == "push":
            self.push_enabled = False
        elif channel == "in_app":
            self.in_app_enabled = False

    def is_quiet_hours(self) -> bool:
        """Check if current time is within quiet hours"""
        if (
            not self.quiet_hours_enabled
            or not self.quiet_hours_start
            or not self.quiet_hours_end
        ):
            return False

        # This would need timezone handling in a real implementation
        current_time = get_current_timestamp(DateTimeFormat.HUMAN_TIME_24H)
        return self.quiet_hours_start <= current_time <= self.quiet_hours_end

    def should_send_immediately(self, priority: str) -> bool:
        """Check if notification should be sent immediately based on priority"""
        if priority == "urgent" and self.urgent_override_quiet:
            return True
        if priority == "high" and self.high_priority_immediate:
            return True
        return not self.is_quiet_hours()

    def get_enabled_channels(self) -> list[str]:
        """Get list of enabled channels"""
        channels = []
        if self.email_enabled:
            channels.append("email")
        if self.sms_enabled:
            channels.append("sms")
        if self.push_enabled:
            channels.append("push")
        if self.in_app_enabled:
            channels.append("in_app")
        return channels

    def set_quiet_hours(self, start_time: str, end_time: str, timezone: str = "UTC"):
        """Set quiet hours"""
        self.quiet_hours_enabled = True
        self.quiet_hours_start = start_time
        self.quiet_hours_end = end_time
        self.quiet_hours_timezone = timezone

    def disable_quiet_hours(self):
        """Disable quiet hours"""
        self.quiet_hours_enabled = False

    def set_digest_settings(
        self,
        enabled: bool,
        frequency: str = "daily",
        time: str = "09:00",
        timezone: str = "UTC",
    ):
        """Set digest settings"""
        self.digest_enabled = enabled
        self.digest_frequency = frequency
        self.digest_time = time
        self.digest_timezone = timezone

    def set_batch_settings(
        self, enabled: bool, delay_minutes: int = 5, max_size: int = 10
    ):
        """Set batch settings"""
        self.batch_enabled = enabled
        self.batch_delay_minutes = delay_minutes
        self.batch_max_size = max_size

    def set_custom_preference(self, key: str, value: Any):
        """Set custom preference"""
        if not self.custom_preferences:
            self.custom_preferences = {}
        self.custom_preferences[key] = value

    def get_custom_preference(self, key: str, default: Any = None) -> Any:
        """Get custom preference"""
        return (
            self.custom_preferences.get(key, default)
            if self.custom_preferences
            else default
        )

    def remove_custom_preference(self, key: str):
        """Remove custom preference"""
        if self.custom_preferences and key in self.custom_preferences:
            del self.custom_preferences[key]

    def set_device_preference(self, device_id: str, preferences: dict[str, Any]):
        """Set device-specific preferences"""
        if not self.device_preferences:
            self.device_preferences = {}
        self.device_preferences[device_id] = preferences

    def get_device_preference(self, device_id: str) -> dict[str, Any] | None:
        """Get device-specific preferences"""
        return (
            self.device_preferences.get(device_id) if self.device_preferences else None
        )

    def remove_device_preference(self, device_id: str):
        """Remove device-specific preferences"""
        if self.device_preferences and device_id in self.device_preferences:
            del self.device_preferences[device_id]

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
        data = self.to_dict(exclude_fields=['analytics_data', 'device_preferences'])

        # Add computed fields
        data['enabled_channels'] = self.get_enabled_channels()
        data['is_quiet_hours'] = self.is_quiet_hours()

        return data
