from datetime import datetime
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp, get_current_utc_datetime


class DeliveryStatus(str, Enum):
    """Delivery status"""

    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    READ = "read"
    FAILED = "failed"
    BOUNCED = "bounced"
    REJECTED = "rejected"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class DeliveryChannel(str, Enum):
    """Delivery channels"""

    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    IN_APP = "in_app"
    WEBHOOK = "webhook"
    SLACK = "slack"
    DISCORD = "discord"
    TELEGRAM = "telegram"


class DeliveryPriority(str, Enum):
    """Delivery priority"""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"
    CRITICAL = "critical"


class NotificationDelivery(BaseDocument):
    """
    Notification delivery model for tracking individual notification deliveries
    """

    # Basic information
    notification_id = fields.ObjectIdField(required=True, help_text="Notification ID")
    recipient_id = fields.ObjectIdField(required=True, help_text="Recipient user ID")
    channel = fields.StrField(
        required=True, choices=DeliveryChannel, help_text="Delivery channel"
    )
    status = fields.StrField(
        choices=DeliveryStatus,
        default=DeliveryStatus.PENDING,
        help_text="Delivery status",
    )
    priority = fields.StrField(
        choices=DeliveryPriority,
        default=DeliveryPriority.NORMAL,
        help_text="Delivery priority",
    )

    # Delivery content
    subject = fields.StrField(help_text="Delivery subject")
    content = fields.StrField(help_text="Delivery content")
    html_content = fields.StrField(help_text="HTML content")
    text_content = fields.StrField(help_text="Plain text content")

    # Delivery metadata
    delivery_metadata = fields.DictField(
        default=dict, help_text="Delivery-specific metadata"
    )
    provider = fields.StrField(help_text="Delivery provider (SendGrid, Twilio, etc.)")
    provider_message_id = fields.StrField(help_text="Provider message ID")
    provider_response = fields.DictField(
        default=dict, help_text="Provider response data"
    )

    # Timing information
    scheduled_at = fields.DateTimeField(help_text="Scheduled delivery time")
    sent_at = fields.DateTimeField(help_text="Sent timestamp")
    delivered_at = fields.DateTimeField(help_text="Delivered timestamp")
    read_at = fields.DateTimeField(help_text="Read timestamp")
    expires_at = fields.DateTimeField(help_text="Expiration timestamp")

    # Retry information
    retry_count = fields.IntField(default=0, help_text="Number of retry attempts")
    max_retries = fields.IntField(default=3, help_text="Maximum retry attempts")
    retry_after = fields.DateTimeField(help_text="Retry after timestamp")
    next_retry_at = fields.DateTimeField(help_text="Next retry timestamp")

    # Error handling
    error_message = fields.StrField(help_text="Error message if delivery failed")
    error_code = fields.StrField(help_text="Error code if delivery failed")
    error_details = fields.DictField(
        default=dict, help_text="Detailed error information"
    )

    # Delivery tracking
    delivery_attempts = fields.ListField(
        fields.DictField(), default=list, help_text="Delivery attempt history"
    )
    tracking_data = fields.DictField(
        default=dict, help_text="Tracking and analytics data"
    )

    # Device and client information
    device_id = fields.StrField(help_text="Target device ID")
    device_type = fields.StrField(help_text="Device type")
    client_version = fields.StrField(help_text="Client version")
    user_agent = fields.StrField(help_text="User agent")

    # Network information
    ip_address = fields.StrField(help_text="IP address")
    user_agent_string = fields.StrField(help_text="User agent string")
    referrer = fields.StrField(help_text="Referrer URL")

    # Analytics
    click_count = fields.IntField(default=0, help_text="Number of clicks")
    open_count = fields.IntField(default=0, help_text="Number of opens")
    bounce_count = fields.IntField(default=0, help_text="Number of bounces")
    unsubscribe_count = fields.IntField(default=0, help_text="Number of unsubscribes")
    spam_count = fields.IntField(default=0, help_text="Number of spam reports")

    # Cost tracking
    delivery_cost = fields.FloatField(help_text="Delivery cost")
    currency = fields.StrField(default="USD", help_text="Currency code")

    class Meta:
        collection = "notification_deliveries"
        indexes = [
            "notification_id",
            "recipient_id",
            "channel",
            "status",
            "priority",
            "scheduled_at",
            "sent_at",
            "delivered_at",
            "read_at",
            "expires_at",
            "provider_message_id",
            "device_id",
            ("notification_id", "channel"),
            ("recipient_id", "channel"),
            ("status", "priority"),
            ("channel", "status"),
            ("scheduled_at", "status"),
            ("expires_at", "status"),
        ]

    def mark_as_sent(
        self,
        provider_message_id: str | None = None,
        provider_response: dict[str, Any] | None = None,
    ):
        """Mark delivery as sent"""
        self.status = DeliveryStatus.SENT
        self.sent_at = get_current_utc_datetime()
        if provider_message_id:
            self.provider_message_id = provider_message_id
        if provider_response:
            self.provider_response = provider_response

    def mark_as_delivered(self):
        """Mark delivery as delivered"""
        self.status = DeliveryStatus.DELIVERED
        self.delivered_at = get_current_utc_datetime()

    def mark_as_read(self):
        """Mark delivery as read"""
        self.status = DeliveryStatus.READ
        self.read_at = get_current_utc_datetime()

    def mark_as_failed(
        self,
        error_message: str,
        error_code: str | None = None,
        error_details: dict[str, Any] | None = None,
    ):
        """Mark delivery as failed"""
        self.status = DeliveryStatus.FAILED
        self.error_message = error_message
        self.error_code = error_code
        if error_details:
            self.error_details = error_details
        self.retry_count += 1

    def mark_as_bounced(self, bounce_reason: str | None = None):
        """Mark delivery as bounced"""
        self.status = DeliveryStatus.BOUNCED
        self.bounce_count += 1
        if bounce_reason:
            self.error_message = bounce_reason

    def mark_as_rejected(self, rejection_reason: str | None = None):
        """Mark delivery as rejected"""
        self.status = DeliveryStatus.REJECTED
        if rejection_reason:
            self.error_message = rejection_reason

    def mark_as_expired(self):
        """Mark delivery as expired"""
        self.status = DeliveryStatus.EXPIRED

    def mark_as_cancelled(self):
        """Mark delivery as cancelled"""
        self.status = DeliveryStatus.CANCELLED

    def add_delivery_attempt(self, attempt_data: dict[str, Any]):
        """Add delivery attempt to history"""
        attempt_data['timestamp'] = get_current_timestamp()
        self.delivery_attempts.append(attempt_data)

    def can_retry(self) -> bool:
        """Check if delivery can be retried"""
        return self.retry_count < self.max_retries and self.status in [
            DeliveryStatus.FAILED,
            DeliveryStatus.PENDING,
        ]

    def is_expired(self) -> bool:
        """Check if delivery has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def is_scheduled(self) -> bool:
        """Check if delivery is scheduled for future"""
        if not self.scheduled_at:
            return False
        return get_current_utc_datetime() < self.scheduled_at

    def is_ready_to_send(self) -> bool:
        """Check if delivery is ready to be sent"""
        if self.status != DeliveryStatus.PENDING:
            return False
        if self.is_expired():
            return False
        return not (
            self.is_scheduled() and get_current_utc_datetime() < self.scheduled_at
        )

    def set_retry_schedule(self, retry_after: datetime):
        """Set retry schedule"""
        self.retry_after = retry_after
        self.next_retry_at = retry_after

    def is_retry_ready(self) -> bool:
        """Check if delivery is ready for retry"""
        if not self.next_retry_at:
            return True
        return get_current_utc_datetime() >= self.next_retry_at

    def increment_click_count(self):
        """Increment click count"""
        self.click_count += 1

    def increment_open_count(self):
        """Increment open count"""
        self.open_count += 1

    def increment_bounce_count(self):
        """Increment bounce count"""
        self.bounce_count += 1

    def increment_unsubscribe_count(self):
        """Increment unsubscribe count"""
        self.unsubscribe_count += 1

    def increment_spam_count(self):
        """Increment spam count"""
        self.spam_count += 1

    def set_delivery_cost(self, cost: float, currency: str = "USD"):
        """Set delivery cost"""
        self.delivery_cost = cost
        self.currency = currency

    def set_tracking_data(self, key: str, value: Any):
        """Set tracking data"""
        if not self.tracking_data:
            self.tracking_data = {}
        self.tracking_data[key] = value

    def get_tracking_data(self, key: str, default: Any = None) -> Any:
        """Get tracking data"""
        return self.tracking_data.get(key, default) if self.tracking_data else default

    def set_delivery_metadata(self, key: str, value: Any):
        """Set delivery metadata"""
        if not self.delivery_metadata:
            self.delivery_metadata = {}
        self.delivery_metadata[key] = value

    def get_delivery_metadata(self, key: str, default: Any = None) -> Any:
        """Get delivery metadata"""
        return (
            self.delivery_metadata.get(key, default)
            if self.delivery_metadata
            else default
        )

    def get_delivery_duration(self) -> int | None:
        """Get delivery duration in seconds"""
        if self.sent_at and self.delivered_at:
            duration = self.delivered_at - self.sent_at
            return int(duration.total_seconds())
        return None

    def get_read_duration(self) -> int | None:
        """Get time to read in seconds"""
        if self.delivered_at and self.read_at:
            duration = self.read_at - self.delivered_at
            return int(duration.total_seconds())
        return None

    def get_click_rate(self) -> float:
        """Get click rate percentage"""
        if self.open_count == 0:
            return 0.0
        return (self.click_count / self.open_count) * 100

    def get_bounce_rate(self) -> float:
        """Get bounce rate percentage"""
        if self.sent_at is None:
            return 0.0
        return (self.bounce_count / 1) * 100  # This would need total sent count

    def to_public_dict(self) -> dict[str, Any]:
        """Convert to public dictionary, excluding sensitive information"""
        data = self.to_dict(
            exclude_fields=[
                'error_details',
                'delivery_attempts',
                'tracking_data',
                'user_agent',
                'ip_address',
                'user_agent_string',
            ]
        )

        # Add computed fields
        data['is_expired'] = self.is_expired()
        data['is_scheduled'] = self.is_scheduled()
        data['is_ready_to_send'] = self.is_ready_to_send()
        data['can_retry'] = self.can_retry()
        data['is_retry_ready'] = self.is_retry_ready()
        data['delivery_duration'] = self.get_delivery_duration()
        data['read_duration'] = self.get_read_duration()
        data['click_rate'] = self.get_click_rate()
        data['bounce_rate'] = self.get_bounce_rate()

        return data
