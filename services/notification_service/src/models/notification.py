from datetime import datetime
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class NotificationType(str, Enum):
    """Notification types"""

    # Social notifications
    FRIEND_REQUEST = "friend_request"
    FRIEND_ACCEPTED = "friend_accepted"
    FRIEND_REJECTED = "friend_rejected"
    FRIEND_UNFRIENDED = "friend_unfriended"

    # Post notifications
    POST_LIKE = "post_like"
    POST_COMMENT = "post_comment"
    POST_SHARE = "post_share"
    POST_MENTION = "post_mention"
    POST_TAG = "post_tag"

    # Comment notifications
    COMMENT_LIKE = "comment_like"
    COMMENT_REPLY = "comment_reply"
    COMMENT_MENTION = "comment_mention"

    # Chat notifications
    MESSAGE_RECEIVED = "message_received"
    MESSAGE_MENTION = "message_mention"
    CHAT_INVITATION = "chat_invitation"
    CHAT_JOINED = "chat_joined"
    CHAT_LEFT = "chat_left"

    # Event notifications
    EVENT_INVITATION = "event_invitation"
    EVENT_REMINDER = "event_reminder"
    EVENT_CANCELLED = "event_cancelled"
    EVENT_UPDATED = "event_updated"

    # Group notifications
    GROUP_INVITATION = "group_invitation"
    GROUP_JOINED = "group_joined"
    GROUP_LEFT = "group_left"
    GROUP_ROLE_CHANGED = "group_role_changed"

    # System notifications
    SYSTEM_UPDATE = "system_update"
    SECURITY_ALERT = "security_alert"
    ACCOUNT_VERIFICATION = "account_verification"
    PASSWORD_CHANGED = "password_changed"
    LOGIN_ATTEMPT = "login_attempt"

    # Media notifications
    MEDIA_UPLOADED = "media_uploaded"
    MEDIA_PROCESSED = "media_processed"
    MEDIA_FAILED = "media_failed"

    # Custom notifications
    CUSTOM = "custom"


class NotificationPriority(str, Enum):
    """Notification priority levels"""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"
    CRITICAL = "critical"


class NotificationStatus(str, Enum):
    """Notification status"""

    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    READ = "read"
    FAILED = "failed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class NotificationChannel(str, Enum):
    """Notification delivery channels"""

    IN_APP = "in_app"
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    WEBHOOK = "webhook"
    SLACK = "slack"
    DISCORD = "discord"
    TELEGRAM = "telegram"


class Notification(BaseDocument):
    """
    Notification model for managing individual notifications
    """

    # Basic information
    notification_type = fields.StrField(
        required=True, choices=NotificationType, help_text="Type of notification"
    )
    title = fields.StrField(required=True, help_text="Notification title")
    message = fields.StrField(required=True, help_text="Notification message")
    priority = fields.StrField(
        choices=NotificationPriority,
        default=NotificationPriority.NORMAL,
        help_text="Notification priority",
    )
    status = fields.StrField(
        choices=NotificationStatus,
        default=NotificationStatus.PENDING,
        help_text="Notification status",
    )

    # Recipients
    recipient_id = fields.ObjectIdField(
        required=True, help_text="User who receives the notification"
    )
    sender_id = fields.ObjectIdField(help_text="User who triggered the notification")

    # Content and data
    content = fields.DictField(
        default=dict, help_text="Additional notification content"
    )
    data = fields.DictField(default=dict, help_text="Notification data payload")
    metadata = fields.DictField(default=dict, help_text="Additional metadata")

    # Delivery information
    channels = fields.ListField(
        fields.StrField(), default=list, help_text="Delivery channels"
    )
    delivery_attempts = fields.IntField(
        default=0, help_text="Number of delivery attempts"
    )
    max_delivery_attempts = fields.IntField(
        default=3, help_text="Maximum delivery attempts"
    )

    # Timing
    scheduled_at = fields.DateTimeField(help_text="Scheduled delivery time")
    sent_at = fields.DateTimeField(help_text="Sent timestamp")
    delivered_at = fields.DateTimeField(help_text="Delivered timestamp")
    read_at = fields.DateTimeField(help_text="Read timestamp")
    expires_at = fields.DateTimeField(help_text="Expiration timestamp")

    # Related entities
    related_post_id = fields.ObjectIdField(help_text="Related post ID")
    related_comment_id = fields.ObjectIdField(help_text="Related comment ID")
    related_message_id = fields.ObjectIdField(help_text="Related message ID")
    related_user_id = fields.ObjectIdField(help_text="Related user ID")
    related_event_id = fields.ObjectIdField(help_text="Related event ID")
    related_group_id = fields.ObjectIdField(help_text="Related group ID")
    related_media_id = fields.ObjectIdField(help_text="Related media ID")

    # Template information
    template_id = fields.ObjectIdField(help_text="Notification template ID")
    template_variables = fields.DictField(default=dict, help_text="Template variables")

    # Actions and interactions
    action_url = fields.StrField(help_text="Action URL for notification")
    action_text = fields.StrField(help_text="Action button text")
    dismissible = fields.BoolField(
        default=True, help_text="Whether notification can be dismissed"
    )
    auto_dismiss_after = fields.IntField(help_text="Auto dismiss after seconds")

    # Grouping and batching
    group_key = fields.StrField(help_text="Group key for batching notifications")
    batch_id = fields.StrField(help_text="Batch ID for grouped notifications")
    is_batched = fields.BoolField(
        default=False, help_text="Whether notification is part of a batch"
    )

    # Analytics
    click_count = fields.IntField(default=0, help_text="Number of clicks")
    dismiss_count = fields.IntField(default=0, help_text="Number of dismissals")
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    # Error handling
    error_message = fields.StrField(help_text="Error message if delivery failed")
    error_code = fields.StrField(help_text="Error code if delivery failed")
    retry_after = fields.DateTimeField(help_text="Retry delivery after timestamp")

    class Meta:
        collection = "notifications"
        indexes = [
            "recipient_id",
            "sender_id",
            "notification_type",
            "status",
            "priority",
            "scheduled_at",
            "sent_at",
            "delivered_at",
            "read_at",
            "expires_at",
            "group_key",
            "batch_id",
            "related_post_id",
            "related_comment_id",
            "related_message_id",
            "related_user_id",
            "related_event_id",
            "related_group_id",
            "related_media_id",
            ("recipient_id", "status"),
            ("recipient_id", "notification_type"),
            ("sender_id", "notification_type"),
            ("status", "priority"),
            ("scheduled_at", "status"),
            ("expires_at", "status"),
        ]

    def mark_as_sent(self, channel: str | None = None):
        """Mark notification as sent"""
        self.status = NotificationStatus.SENT
        self.sent_at = get_current_utc_datetime()
        if channel and channel not in self.channels:
            self.channels.append(channel)

    def mark_as_delivered(self, channel: str | None = None):
        """Mark notification as delivered"""
        self.status = NotificationStatus.DELIVERED
        self.delivered_at = get_current_utc_datetime()
        if channel and channel not in self.channels:
            self.channels.append(channel)

    def mark_as_read(self):
        """Mark notification as read"""
        self.status = NotificationStatus.READ
        self.read_at = get_current_utc_datetime()

    def mark_as_failed(self, error_message: str, error_code: str | None = None):
        """Mark notification as failed"""
        self.status = NotificationStatus.FAILED
        self.error_message = error_message
        self.error_code = error_code
        self.delivery_attempts += 1

    def mark_as_cancelled(self):
        """Mark notification as cancelled"""
        self.status = NotificationStatus.CANCELLED

    def mark_as_expired(self):
        """Mark notification as expired"""
        self.status = NotificationStatus.EXPIRED

    def increment_delivery_attempt(self):
        """Increment delivery attempt count"""
        self.delivery_attempts += 1

    def can_retry(self) -> bool:
        """Check if notification can be retried"""
        return self.delivery_attempts < self.max_delivery_attempts and self.status in [
            NotificationStatus.FAILED,
            NotificationStatus.PENDING,
        ]

    def is_expired(self) -> bool:
        """Check if notification has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def is_scheduled(self) -> bool:
        """Check if notification is scheduled for future delivery"""
        if not self.scheduled_at:
            return False
        return get_current_utc_datetime() < self.scheduled_at

    def is_ready_to_send(self) -> bool:
        """Check if notification is ready to be sent"""
        if self.status != NotificationStatus.PENDING:
            return False
        if self.is_expired():
            return False
        return not (
            self.is_scheduled() and get_current_utc_datetime() < self.scheduled_at
        )

    def add_channel(self, channel: str):
        """Add delivery channel"""
        if channel not in self.channels:
            self.channels.append(channel)

    def remove_channel(self, channel: str):
        """Remove delivery channel"""
        if channel in self.channels:
            self.channels.remove(channel)

    def set_content(self, key: str, value: Any):
        """Set content data"""
        if not self.content:
            self.content = {}
        self.content[key] = value

    def get_content(self, key: str, default: Any = None) -> Any:
        """Get content data"""
        return self.content.get(key, default) if self.content else default

    def set_data(self, key: str, value: Any):
        """Set notification data"""
        if not self.data:
            self.data = {}
        self.data[key] = value

    def get_data(self, key: str, default: Any = None) -> Any:
        """Get notification data"""
        return self.data.get(key, default) if self.data else default

    def set_metadata(self, key: str, value: Any):
        """Set metadata"""
        if not self.metadata:
            self.metadata = {}
        self.metadata[key] = value

    def get_metadata(self, key: str, default: Any = None) -> Any:
        """Get metadata"""
        return self.metadata.get(key, default) if self.metadata else default

    def set_template_variable(self, key: str, value: Any):
        """Set template variable"""
        if not self.template_variables:
            self.template_variables = {}
        self.template_variables[key] = value

    def get_template_variable(self, key: str, default: Any = None) -> Any:
        """Get template variable"""
        return (
            self.template_variables.get(key, default)
            if self.template_variables
            else default
        )

    def increment_click_count(self):
        """Increment click count"""
        self.click_count += 1

    def increment_dismiss_count(self):
        """Increment dismiss count"""
        self.dismiss_count += 1

    def set_retry_after(self, seconds: int):
        """Set retry after timestamp"""
        self.retry_after = get_current_utc_datetime() + datetime.timedelta(
            seconds=seconds
        )

    def is_retry_ready(self) -> bool:
        """Check if notification is ready for retry"""
        if not self.retry_after:
            return True
        return get_current_utc_datetime() >= self.retry_after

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
                'error_message',
                'error_code',
                'retry_after',
            ]
        )

        # Add computed fields
        data['is_expired'] = self.is_expired()
        data['is_scheduled'] = self.is_scheduled()
        data['is_ready_to_send'] = self.is_ready_to_send()
        data['can_retry'] = self.can_retry()
        data['is_retry_ready'] = self.is_retry_ready()

        return data
