from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class TypingAction(str, Enum):
    """Typing actions"""

    STARTED = "started"
    STOPPED = "stopped"
    PAUSED = "paused"
    RESUMED = "resumed"


class TypingStatus(str, Enum):
    """Typing status"""

    TYPING = "typing"
    NOT_TYPING = "not_typing"
    PAUSED = "paused"
    IDLE = "idle"


class ChatTyping(BaseDocument):
    """
    Chat typing model for managing typing indicators in conversations
    """

    # Basic information
    conversation_id = fields.ObjectIdField(required=True, help_text="Conversation ID")
    user_id = fields.ObjectIdField(required=True, help_text="User who is typing")
    typing_status = fields.StrField(
        choices=TypingStatus,
        default=TypingStatus.TYPING,
        help_text="Current typing status",
    )

    # Timing information
    started_at = fields.DateTimeField(
        default=get_current_utc_datetime, help_text="Typing start timestamp"
    )
    last_activity_at = fields.DateTimeField(
        default=get_current_utc_datetime, help_text="Last typing activity timestamp"
    )
    stopped_at = fields.DateTimeField(help_text="Typing stop timestamp")

    # Typing context
    message_preview = fields.StrField(help_text="Preview of message being typed")
    typing_speed = fields.FloatField(help_text="Typing speed (characters per minute)")
    keystroke_count = fields.IntField(default=0, help_text="Number of keystrokes")

    # Device and client information
    device_type = fields.StrField(help_text="Device type (mobile, desktop, tablet)")
    client_type = fields.StrField(
        help_text="Client type (web, mobile_app, desktop_app)"
    )
    client_version = fields.StrField(help_text="Client version")
    user_agent = fields.StrField(help_text="User agent string")

    # Network information
    connection_type = fields.StrField(
        help_text="Connection type (wifi, cellular, ethernet)"
    )
    network_quality = fields.StrField(help_text="Network quality (good, fair, poor)")
    latency = fields.IntField(help_text="Network latency in milliseconds")

    # Activity tracking
    activity_count = fields.IntField(default=0, help_text="Number of typing activities")
    pause_count = fields.IntField(default=0, help_text="Number of typing pauses")
    resume_count = fields.IntField(default=0, help_text="Number of typing resumes")

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "chat_typing"
        indexes = [
            "conversation_id",
            "user_id",
            "typing_status",
            "started_at",
            "last_activity_at",
            ("conversation_id", "user_id"),
            ("conversation_id", "typing_status"),
            ("user_id", "typing_status"),
            ("conversation_id", "last_activity_at"),
        ]

    def start_typing(self, message_preview: str | None = None):
        """Start typing"""
        self.typing_status = TypingStatus.TYPING
        self.started_at = get_current_utc_datetime()
        self.last_activity_at = get_current_utc_datetime()
        self.message_preview = message_preview
        self.activity_count += 1

    def stop_typing(self):
        """Stop typing"""
        self.typing_status = TypingStatus.NOT_TYPING
        self.stopped_at = get_current_utc_datetime()

    def pause_typing(self):
        """Pause typing"""
        self.typing_status = TypingStatus.PAUSED
        self.pause_count += 1

    def resume_typing(self):
        """Resume typing"""
        self.typing_status = TypingStatus.TYPING
        self.resume_count += 1
        self.last_activity_at = get_current_utc_datetime()

    def update_activity(
        self, keystroke_count: int | None = None, message_preview: str | None = None
    ):
        """Update typing activity"""
        self.last_activity_at = get_current_utc_datetime()
        if keystroke_count is not None:
            self.keystroke_count = keystroke_count
        if message_preview is not None:
            self.message_preview = message_preview

    def is_typing(self) -> bool:
        """Check if user is currently typing"""
        return self.typing_status == TypingStatus.TYPING

    def is_paused(self) -> bool:
        """Check if typing is paused"""
        return self.typing_status == TypingStatus.PAUSED

    def is_idle(self) -> bool:
        """Check if user is idle"""
        return self.typing_status == TypingStatus.IDLE

    def is_not_typing(self) -> bool:
        """Check if user is not typing"""
        return self.typing_status == TypingStatus.NOT_TYPING

    def get_typing_duration(self) -> int | None:
        """Get typing duration in seconds"""
        if self.is_typing() and self.started_at:
            duration = get_current_utc_datetime() - self.started_at
            return int(duration.total_seconds())
        return None

    def get_time_since_last_activity(self) -> int | None:
        """Get time since last activity in seconds"""
        if self.last_activity_at:
            duration = get_current_utc_datetime() - self.last_activity_at
            return int(duration.total_seconds())
        return None

    def get_typing_speed(self) -> float | None:
        """Calculate typing speed in characters per minute"""
        if self.keystroke_count > 0 and self.started_at:
            duration_minutes = (
                get_current_utc_datetime() - self.started_at
            ).total_seconds() / 60
            if duration_minutes > 0:
                return self.keystroke_count / duration_minutes
        return None

    def is_typing_timeout(self, timeout_seconds: int = 30) -> bool:
        """Check if typing has timed out"""
        if not self.last_activity_at:
            return True

        time_since_activity = self.get_time_since_last_activity()
        return time_since_activity and time_since_activity > timeout_seconds

    def should_auto_stop(self, auto_stop_seconds: int = 60) -> bool:
        """Check if typing should be automatically stopped"""
        if not self.started_at:
            return False

        duration = self.get_typing_duration()
        return duration and duration > auto_stop_seconds

    def set_device_info(
        self,
        device_type: str,
        client_type: str,
        client_version: str | None = None,
        user_agent: str | None = None,
    ):
        """Set device and client information"""
        self.device_type = device_type
        self.client_type = client_type
        if client_version:
            self.client_version = client_version
        if user_agent:
            self.user_agent = user_agent

    def set_network_info(
        self,
        connection_type: str,
        network_quality: str | None = None,
        latency: int | None = None,
    ):
        """Set network information"""
        self.connection_type = connection_type
        if network_quality:
            self.network_quality = network_quality
        if latency:
            self.latency = latency

    def increment_keystroke(self):
        """Increment keystroke count"""
        self.keystroke_count += 1
        self.last_activity_at = get_current_utc_datetime()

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
            exclude_fields=['analytics_data', 'user_agent', 'message_preview']
        )

        # Add computed fields
        data['is_typing'] = self.is_typing()
        data['is_paused'] = self.is_paused()
        data['is_idle'] = self.is_idle()
        data['is_not_typing'] = self.is_not_typing()
        data['typing_duration'] = self.get_typing_duration()
        data['time_since_last_activity'] = self.get_time_since_last_activity()
        data['typing_speed'] = self.get_typing_speed()
        data['is_typing_timeout'] = self.is_typing_timeout()
        data['should_auto_stop'] = self.should_auto_stop()

        return data
