from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp


class AnalyticsType(str, Enum):
    """Analytics types"""

    DELIVERY = "delivery"
    ENGAGEMENT = "engagement"
    PERFORMANCE = "performance"
    COST = "cost"
    USER_BEHAVIOR = "user_behavior"
    CHANNEL_ANALYSIS = "channel_analysis"
    TEMPLATE_ANALYSIS = "template_analysis"
    ERROR_ANALYSIS = "error_analysis"


class AnalyticsPeriod(str, Enum):
    """Analytics periods"""

    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


class NotificationAnalytics(BaseDocument):
    """
    Notification analytics model for tracking notification performance and usage
    """

    # Analytics identification
    analytics_type = fields.StrField(
        required=True, choices=AnalyticsType, help_text="Type of analytics"
    )
    period = fields.StrField(
        required=True, choices=AnalyticsPeriod, help_text="Analytics period"
    )
    period_start = fields.DateTimeField(
        required=True, help_text="Period start timestamp"
    )
    period_end = fields.DateTimeField(required=True, help_text="Period end timestamp")

    # Entity references
    user_id = fields.ObjectIdField(help_text="Specific user ID")
    channel_id = fields.ObjectIdField(help_text="Specific channel ID")
    template_id = fields.ObjectIdField(help_text="Specific template ID")
    notification_type = fields.StrField(help_text="Specific notification type")

    # Delivery statistics
    total_sent = fields.IntField(default=0, help_text="Total notifications sent")
    total_delivered = fields.IntField(
        default=0, help_text="Total notifications delivered"
    )
    total_failed = fields.IntField(default=0, help_text="Total notifications failed")
    total_bounced = fields.IntField(default=0, help_text="Total notifications bounced")
    total_rejected = fields.IntField(
        default=0, help_text="Total notifications rejected"
    )

    # Engagement statistics
    total_opened = fields.IntField(default=0, help_text="Total notifications opened")
    total_clicked = fields.IntField(default=0, help_text="Total notifications clicked")
    total_read = fields.IntField(default=0, help_text="Total notifications read")
    total_dismissed = fields.IntField(
        default=0, help_text="Total notifications dismissed"
    )
    total_unsubscribed = fields.IntField(default=0, help_text="Total unsubscribes")

    # Performance metrics
    delivery_rate = fields.FloatField(default=0.0, help_text="Delivery rate percentage")
    open_rate = fields.FloatField(default=0.0, help_text="Open rate percentage")
    click_rate = fields.FloatField(default=0.0, help_text="Click rate percentage")
    read_rate = fields.FloatField(default=0.0, help_text="Read rate percentage")
    bounce_rate = fields.FloatField(default=0.0, help_text="Bounce rate percentage")
    error_rate = fields.FloatField(default=0.0, help_text="Error rate percentage")

    # Timing metrics
    average_delivery_time = fields.FloatField(
        help_text="Average delivery time in seconds"
    )
    average_read_time = fields.FloatField(help_text="Average read time in seconds")
    average_click_time = fields.FloatField(help_text="Average click time in seconds")
    median_delivery_time = fields.FloatField(
        help_text="Median delivery time in seconds"
    )
    p95_delivery_time = fields.FloatField(help_text="95th percentile delivery time")
    p99_delivery_time = fields.FloatField(help_text="99th percentile delivery time")

    # Cost metrics
    total_cost = fields.FloatField(default=0.0, help_text="Total cost")
    average_cost_per_message = fields.FloatField(
        default=0.0, help_text="Average cost per message"
    )
    cost_per_delivery = fields.FloatField(default=0.0, help_text="Cost per delivery")
    cost_per_click = fields.FloatField(default=0.0, help_text="Cost per click")
    cost_per_open = fields.FloatField(default=0.0, help_text="Cost per open")

    # Channel breakdown
    channel_breakdown = fields.DictField(
        default=dict, help_text="Statistics by channel"
    )
    channel_performance = fields.DictField(
        default=dict, help_text="Performance by channel"
    )
    channel_costs = fields.DictField(default=dict, help_text="Costs by channel")

    # Template breakdown
    template_breakdown = fields.DictField(
        default=dict, help_text="Statistics by template"
    )
    template_performance = fields.DictField(
        default=dict, help_text="Performance by template"
    )
    template_engagement = fields.DictField(
        default=dict, help_text="Engagement by template"
    )

    # Notification type breakdown
    type_breakdown = fields.DictField(
        default=dict, help_text="Statistics by notification type"
    )
    type_performance = fields.DictField(
        default=dict, help_text="Performance by notification type"
    )
    type_engagement = fields.DictField(
        default=dict, help_text="Engagement by notification type"
    )

    # User behavior analysis
    user_engagement_score = fields.FloatField(help_text="User engagement score")
    user_retention_rate = fields.FloatField(help_text="User retention rate")
    user_churn_rate = fields.FloatField(help_text="User churn rate")
    active_users = fields.IntField(default=0, help_text="Number of active users")
    new_users = fields.IntField(default=0, help_text="Number of new users")
    returning_users = fields.IntField(default=0, help_text="Number of returning users")

    # Geographic analysis
    country_breakdown = fields.DictField(
        default=dict, help_text="Statistics by country"
    )
    region_breakdown = fields.DictField(default=dict, help_text="Statistics by region")
    city_breakdown = fields.DictField(default=dict, help_text="Statistics by city")

    # Device and platform analysis
    device_breakdown = fields.DictField(
        default=dict, help_text="Statistics by device type"
    )
    platform_breakdown = fields.DictField(
        default=dict, help_text="Statistics by platform"
    )
    browser_breakdown = fields.DictField(
        default=dict, help_text="Statistics by browser"
    )
    os_breakdown = fields.DictField(
        default=dict, help_text="Statistics by operating system"
    )

    # Time-based analysis
    hourly_breakdown = fields.DictField(
        default=dict, help_text="Statistics by hour of day"
    )
    daily_breakdown = fields.DictField(
        default=dict, help_text="Statistics by day of week"
    )
    monthly_breakdown = fields.DictField(default=dict, help_text="Statistics by month")

    # Error analysis
    error_breakdown = fields.DictField(default=dict, help_text="Error statistics")
    error_trends = fields.DictField(default=dict, help_text="Error trends")
    top_errors = fields.ListField(
        fields.DictField(), default=list, help_text="Top error types"
    )

    # Quality metrics
    spam_rate = fields.FloatField(default=0.0, help_text="Spam rate percentage")
    complaint_rate = fields.FloatField(
        default=0.0, help_text="Complaint rate percentage"
    )
    reputation_score = fields.FloatField(help_text="Sender reputation score")
    quality_score = fields.FloatField(help_text="Overall quality score")

    # Comparative analysis
    previous_period_comparison = fields.DictField(
        default=dict, help_text="Comparison with previous period"
    )
    growth_rate = fields.FloatField(help_text="Growth rate percentage")
    trend_analysis = fields.DictField(default=dict, help_text="Trend analysis data")

    # Custom metrics
    custom_metrics = fields.DictField(default=dict, help_text="Custom metrics and KPIs")
    alerts_triggered = fields.IntField(
        default=0, help_text="Number of alerts triggered"
    )
    anomalies_detected = fields.IntField(
        default=0, help_text="Number of anomalies detected"
    )

    class Meta:
        collection = "notification_analytics"
        indexes = [
            "analytics_type",
            "period",
            "period_start",
            "period_end",
            "user_id",
            "channel_id",
            "template_id",
            "notification_type",
            ("analytics_type", "period"),
            ("period_start", "period_end"),
            ("analytics_type", "period_start"),
            ("user_id", "analytics_type", "period"),
            ("channel_id", "analytics_type", "period"),
            ("template_id", "analytics_type", "period"),
        ]

    def calculate_delivery_rate(self):
        """Calculate delivery rate"""
        if self.total_sent > 0:
            self.delivery_rate = (self.total_delivered / self.total_sent) * 100

    def calculate_open_rate(self):
        """Calculate open rate"""
        if self.total_delivered > 0:
            self.open_rate = (self.total_opened / self.total_delivered) * 100

    def calculate_click_rate(self):
        """Calculate click rate"""
        if self.total_opened > 0:
            self.click_rate = (self.total_clicked / self.total_opened) * 100

    def calculate_read_rate(self):
        """Calculate read rate"""
        if self.total_delivered > 0:
            self.read_rate = (self.total_read / self.total_delivered) * 100

    def calculate_bounce_rate(self):
        """Calculate bounce rate"""
        if self.total_sent > 0:
            self.bounce_rate = (self.total_bounced / self.total_sent) * 100

    def calculate_error_rate(self):
        """Calculate error rate"""
        if self.total_sent > 0:
            self.error_rate = (self.total_failed / self.total_sent) * 100

    def calculate_cost_metrics(self):
        """Calculate cost metrics"""
        if self.total_sent > 0:
            self.average_cost_per_message = self.total_cost / self.total_sent
        if self.total_delivered > 0:
            self.cost_per_delivery = self.total_cost / self.total_delivered
        if self.total_clicked > 0:
            self.cost_per_click = self.total_cost / self.total_clicked
        if self.total_opened > 0:
            self.cost_per_open = self.total_cost / self.total_opened

    def add_channel_statistics(self, channel: str, stats: dict[str, Any]):
        """Add channel statistics"""
        if not self.channel_breakdown:
            self.channel_breakdown = {}
        self.channel_breakdown[channel] = stats

    def add_template_statistics(self, template: str, stats: dict[str, Any]):
        """Add template statistics"""
        if not self.template_breakdown:
            self.template_breakdown = {}
        self.template_breakdown[template] = stats

    def add_type_statistics(self, notification_type: str, stats: dict[str, Any]):
        """Add notification type statistics"""
        if not self.type_breakdown:
            self.type_breakdown = {}
        self.type_breakdown[notification_type] = stats

    def add_geographic_statistics(self, country: str, stats: dict[str, Any]):
        """Add geographic statistics"""
        if not self.country_breakdown:
            self.country_breakdown = {}
        self.country_breakdown[country] = stats

    def add_device_statistics(self, device: str, stats: dict[str, Any]):
        """Add device statistics"""
        if not self.device_breakdown:
            self.device_breakdown = {}
        self.device_breakdown[device] = stats

    def add_time_statistics(self, time_key: str, stats: dict[str, Any]):
        """Add time-based statistics"""
        if not self.hourly_breakdown:
            self.hourly_breakdown = {}
        self.hourly_breakdown[time_key] = stats

    def add_error_statistics(
        self, error_type: str, count: int, details: dict[str, Any] | None = None
    ):
        """Add error statistics"""
        if not self.error_breakdown:
            self.error_breakdown = {}

        if error_type not in self.error_breakdown:
            self.error_breakdown[error_type] = {"count": 0, "details": {}}

        self.error_breakdown[error_type]["count"] += count
        if details:
            self.error_breakdown[error_type]["details"].update(details)

    def calculate_growth_rate(
        self, previous_analytics: 'NotificationAnalytics'
    ) -> float:
        """Calculate growth rate compared to previous period"""
        if not previous_analytics:
            return 0.0

        current_total = self.total_sent
        previous_total = previous_analytics.total_sent

        if previous_total == 0:
            return 100.0 if current_total > 0 else 0.0

        return ((current_total - previous_total) / previous_total) * 100

    def calculate_user_engagement_score(self) -> float:
        """Calculate user engagement score"""
        if self.active_users == 0:
            return 0.0

        total_engagement = self.total_opened + self.total_clicked + self.total_read
        return total_engagement / self.active_users

    def calculate_quality_score(self) -> float:
        """Calculate overall quality score"""
        # Weighted combination of various quality metrics
        delivery_weight = 0.3
        engagement_weight = 0.3
        error_weight = 0.2
        spam_weight = 0.2

        delivery_score = self.delivery_rate / 100
        engagement_score = (self.open_rate + self.click_rate) / 200
        error_score = 1 - (self.error_rate / 100)
        spam_score = 1 - (self.spam_rate / 100)

        self.quality_score = (
            delivery_score * delivery_weight
            + engagement_score * engagement_weight
            + error_score * error_weight
            + spam_score * spam_weight
        )

        return self.quality_score

    def set_custom_metric(self, key: str, value: Any):
        """Set custom metric"""
        if not self.custom_metrics:
            self.custom_metrics = {}
        self.custom_metrics[key] = value

    def get_custom_metric(self, key: str, default: Any = None) -> Any:
        """Get custom metric"""
        return self.custom_metrics.get(key, default) if self.custom_metrics else default

    def trigger_alert(self, alert_type: str, message: str):
        """Trigger an alert"""
        self.alerts_triggered += 1
        if not hasattr(self, 'alert_history'):
            self.alert_history = []
        self.alert_history.append(
            {
                'type': alert_type,
                'message': message,
                'timestamp': get_current_timestamp(),
            }
        )

    def detect_anomaly(self, anomaly_type: str, details: dict[str, Any]):
        """Detect an anomaly"""
        self.anomalies_detected += 1
        if not hasattr(self, 'anomaly_history'):
            self.anomaly_history = []
        self.anomaly_history.append(
            {
                'type': anomaly_type,
                'details': details,
                'timestamp': get_current_timestamp(),
            }
        )

    def to_summary_dict(self) -> dict[str, Any]:
        """Convert to summary dictionary with key metrics"""
        return {
            'period': self.period,
            'period_start': self.period_start.isoformat(),
            'period_end': self.period_end.isoformat(),
            'analytics_type': self.analytics_type,
            'delivery': {
                'total_sent': self.total_sent,
                'total_delivered': self.total_delivered,
                'total_failed': self.total_failed,
                'delivery_rate': self.delivery_rate,
                'bounce_rate': self.bounce_rate,
                'error_rate': self.error_rate,
            },
            'engagement': {
                'total_opened': self.total_opened,
                'total_clicked': self.total_clicked,
                'total_read': self.total_read,
                'open_rate': self.open_rate,
                'click_rate': self.click_rate,
                'read_rate': self.read_rate,
            },
            'performance': {
                'average_delivery_time': self.average_delivery_time,
                'average_read_time': self.average_read_time,
                'quality_score': self.quality_score,
                'reputation_score': self.reputation_score,
            },
            'costs': {
                'total_cost': self.total_cost,
                'average_cost_per_message': self.average_cost_per_message,
                'cost_per_delivery': self.cost_per_delivery,
                'cost_per_click': self.cost_per_click,
            },
            'growth_rate': self.growth_rate,
            'user_engagement_score': self.user_engagement_score,
        }
