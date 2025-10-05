from datetime import datetime
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class ChannelType(str, Enum):
    """Channel types"""

    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    IN_APP = "in_app"
    WEBHOOK = "webhook"
    SLACK = "slack"
    DISCORD = "discord"
    TELEGRAM = "telegram"
    WHATSAPP = "whatsapp"
    FACEBOOK_MESSENGER = "facebook_messenger"
    TWITTER_DM = "twitter_dm"


class ChannelStatus(str, Enum):
    """Channel status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    SUSPENDED = "suspended"
    DEPRECATED = "deprecated"


class ChannelPriority(str, Enum):
    """Channel priority"""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class NotificationChannel(BaseDocument):
    """
    Notification channel model for managing delivery channels
    """

    # Basic information
    name = fields.StrField(required=True, help_text="Channel name")
    channel_type = fields.StrField(
        required=True, choices=ChannelType, help_text="Type of channel"
    )
    status = fields.StrField(
        choices=ChannelStatus, default=ChannelStatus.ACTIVE, help_text="Channel status"
    )
    priority = fields.StrField(
        choices=ChannelPriority,
        default=ChannelPriority.NORMAL,
        help_text="Channel priority",
    )

    # Channel configuration
    provider = fields.StrField(required=True, help_text="Channel provider")
    provider_config = fields.DictField(default=dict, help_text="Provider configuration")
    endpoint_url = fields.StrField(help_text="Channel endpoint URL")
    api_key = fields.StrField(help_text="API key for channel")
    api_secret = fields.StrField(help_text="API secret for channel")

    # Channel settings
    enabled = fields.BoolField(default=True, help_text="Whether channel is enabled")
    rate_limit_per_minute = fields.IntField(
        default=60, help_text="Rate limit per minute"
    )
    rate_limit_per_hour = fields.IntField(default=1000, help_text="Rate limit per hour")
    rate_limit_per_day = fields.IntField(default=10000, help_text="Rate limit per day")

    # Delivery settings
    retry_attempts = fields.IntField(default=3, help_text="Number of retry attempts")
    retry_delay_seconds = fields.IntField(
        default=60, help_text="Retry delay in seconds"
    )
    timeout_seconds = fields.IntField(
        default=30, help_text="Request timeout in seconds"
    )
    max_message_size = fields.IntField(help_text="Maximum message size in bytes")

    # Quality settings
    delivery_guarantee = fields.StrField(
        default="at_most_once", help_text="Delivery guarantee"
    )
    encryption_enabled = fields.BoolField(
        default=False, help_text="Whether encryption is enabled"
    )
    compression_enabled = fields.BoolField(
        default=False, help_text="Whether compression is enabled"
    )

    # Monitoring and health
    health_check_url = fields.StrField(help_text="Health check URL")
    health_check_interval = fields.IntField(
        default=300, help_text="Health check interval in seconds"
    )
    last_health_check = fields.DateTimeField(help_text="Last health check timestamp")
    health_status = fields.StrField(default="unknown", help_text="Health status")
    health_score = fields.FloatField(default=1.0, help_text="Health score (0-1)")

    # Usage tracking
    total_sent = fields.IntField(default=0, help_text="Total messages sent")
    total_delivered = fields.IntField(default=0, help_text="Total messages delivered")
    total_failed = fields.IntField(default=0, help_text="Total messages failed")
    total_bounced = fields.IntField(default=0, help_text="Total messages bounced")

    # Performance metrics
    average_delivery_time = fields.FloatField(
        help_text="Average delivery time in seconds"
    )
    success_rate = fields.FloatField(default=1.0, help_text="Success rate (0-1)")
    error_rate = fields.FloatField(default=0.0, help_text="Error rate (0-1)")
    bounce_rate = fields.FloatField(default=0.0, help_text="Bounce rate (0-1)")

    # Cost tracking
    cost_per_message = fields.FloatField(default=0.0, help_text="Cost per message")
    currency = fields.StrField(default="USD", help_text="Currency code")
    monthly_cost_limit = fields.FloatField(help_text="Monthly cost limit")
    daily_cost_limit = fields.FloatField(help_text="Daily cost limit")

    # Channel metadata
    description = fields.StrField(help_text="Channel description")
    tags = fields.ListField(fields.StrField(), default=list, help_text="Channel tags")
    supported_features = fields.ListField(
        fields.StrField(), default=list, help_text="Supported features"
    )
    limitations = fields.ListField(
        fields.StrField(), default=list, help_text="Channel limitations"
    )

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    # Maintenance
    maintenance_mode = fields.BoolField(
        default=False, help_text="Whether in maintenance mode"
    )
    maintenance_message = fields.StrField(help_text="Maintenance message")
    maintenance_start = fields.DateTimeField(help_text="Maintenance start time")
    maintenance_end = fields.DateTimeField(help_text="Maintenance end time")

    class Meta:
        collection = "notification_channels"
        indexes = [
            "name",
            "channel_type",
            "status",
            "enabled",
            "provider",
            "health_status",
            "last_health_check",
            ("channel_type", "status"),
            ("provider", "status"),
            ("enabled", "status"),
            ("health_status", "last_health_check"),
        ]

    def activate(self):
        """Activate the channel"""
        self.status = ChannelStatus.ACTIVE
        self.enabled = True

    def deactivate(self):
        """Deactivate the channel"""
        self.status = ChannelStatus.INACTIVE
        self.enabled = False

    def suspend(self, reason: str | None = None):
        """Suspend the channel"""
        self.status = ChannelStatus.SUSPENDED
        self.enabled = False
        if reason:
            self.maintenance_message = reason

    def unsuspend(self):
        """Unsuspend the channel"""
        self.status = ChannelStatus.ACTIVE
        self.enabled = True
        self.maintenance_message = None

    def enable_maintenance(
        self, start_time: datetime, end_time: datetime, message: str | None = None
    ):
        """Enable maintenance mode"""
        self.maintenance_mode = True
        self.maintenance_start = start_time
        self.maintenance_end = end_time
        if message:
            self.maintenance_message = message

    def disable_maintenance(self):
        """Disable maintenance mode"""
        self.maintenance_mode = False
        self.maintenance_start = None
        self.maintenance_end = None
        self.maintenance_message = None

    def is_maintenance_mode(self) -> bool:
        """Check if channel is in maintenance mode"""
        if not self.maintenance_mode:
            return False

        now = get_current_utc_datetime()
        if self.maintenance_start and now < self.maintenance_start:
            return False
        if self.maintenance_end and now > self.maintenance_end:
            self.disable_maintenance()
            return False

        return True

    def is_available(self) -> bool:
        """Check if channel is available for use"""
        return (
            self.enabled
            and self.status == ChannelStatus.ACTIVE
            and not self.is_maintenance_mode()
            and self.health_status == "healthy"
        )

    def update_health_status(self, status: str, score: float | None = None):
        """Update health status"""
        self.health_status = status
        self.last_health_check = get_current_utc_datetime()
        if score is not None:
            self.health_score = score

    def increment_sent_count(self):
        """Increment sent message count"""
        self.total_sent += 1

    def increment_delivered_count(self):
        """Increment delivered message count"""
        self.total_delivered += 1

    def increment_failed_count(self):
        """Increment failed message count"""
        self.total_failed += 1

    def increment_bounced_count(self):
        """Increment bounced message count"""
        self.total_bounced += 1

    def update_success_rate(self):
        """Update success rate"""
        if self.total_sent > 0:
            self.success_rate = self.total_delivered / self.total_sent
            self.error_rate = self.total_failed / self.total_sent
            self.bounce_rate = self.total_bounced / self.total_sent

    def set_rate_limit(
        self,
        per_minute: int | None = None,
        per_hour: int | None = None,
        per_day: int | None = None,
    ):
        """Set rate limits"""
        if per_minute is not None:
            self.rate_limit_per_minute = per_minute
        if per_hour is not None:
            self.rate_limit_per_hour = per_hour
        if per_day is not None:
            self.rate_limit_per_day = per_day

    def set_cost_settings(
        self,
        cost_per_message: float,
        currency: str = "USD",
        monthly_limit: float | None = None,
        daily_limit: float | None = None,
    ):
        """Set cost settings"""
        self.cost_per_message = cost_per_message
        self.currency = currency
        if monthly_limit is not None:
            self.monthly_cost_limit = monthly_limit
        if daily_limit is not None:
            self.daily_cost_limit = daily_limit

    def add_supported_feature(self, feature: str):
        """Add supported feature"""
        if feature not in self.supported_features:
            self.supported_features.append(feature)

    def remove_supported_feature(self, feature: str):
        """Remove supported feature"""
        if feature in self.supported_features:
            self.supported_features.remove(feature)

    def add_limitation(self, limitation: str):
        """Add limitation"""
        if limitation not in self.limitations:
            self.limitations.append(limitation)

    def remove_limitation(self, limitation: str):
        """Remove limitation"""
        if limitation in self.limitations:
            self.limitations.remove(limitation)

    def add_tag(self, tag: str):
        """Add tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def set_provider_config(self, key: str, value: Any):
        """Set provider configuration"""
        if not self.provider_config:
            self.provider_config = {}
        self.provider_config[key] = value

    def get_provider_config(self, key: str, default: Any = None) -> Any:
        """Get provider configuration"""
        return (
            self.provider_config.get(key, default) if self.provider_config else default
        )

    def set_analytics_data(self, key: str, value: Any):
        """Set analytics data"""
        if not self.analytics_data:
            self.analytics_data = {}
        self.analytics_data[key] = value

    def get_analytics_data(self, key: str, default: Any = None) -> Any:
        """Get analytics data"""
        return self.analytics_data.get(key, default) if self.analytics_data else default

    def get_uptime_percentage(self) -> float:
        """Get uptime percentage"""
        if self.total_sent == 0:
            return 100.0
        return (self.total_delivered / self.total_sent) * 100

    def get_downtime_percentage(self) -> float:
        """Get downtime percentage"""
        return 100.0 - self.get_uptime_percentage()

    def to_public_dict(self) -> dict[str, Any]:
        """Convert to public dictionary, excluding sensitive information"""
        data = self.to_dict(
            exclude_fields=[
                'api_key',
                'api_secret',
                'provider_config',
                'analytics_data',
            ]
        )

        # Add computed fields
        data['is_available'] = self.is_available()
        data['is_maintenance_mode'] = self.is_maintenance_mode()
        data['uptime_percentage'] = self.get_uptime_percentage()
        data['downtime_percentage'] = self.get_downtime_percentage()

        return data
