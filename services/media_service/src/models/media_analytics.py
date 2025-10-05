from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp


class AnalyticsType(str, Enum):
    """Analytics types"""

    USAGE = "usage"
    PERFORMANCE = "performance"
    STORAGE = "storage"
    BANDWIDTH = "bandwidth"
    PROCESSING = "processing"
    MODERATION = "moderation"
    USER_BEHAVIOR = "user_behavior"
    CONTENT_ANALYSIS = "content_analysis"


class AnalyticsPeriod(str, Enum):
    """Analytics periods"""

    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


class MediaAnalytics(BaseDocument):
    """
    Media analytics model for tracking usage statistics and performance metrics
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
    media_file_id = fields.ObjectIdField(help_text="Specific media file ID")
    album_id = fields.ObjectIdField(help_text="Specific album ID")
    user_id = fields.ObjectIdField(help_text="Specific user ID")

    # Usage statistics
    view_count = fields.IntField(default=0, help_text="Number of views")
    download_count = fields.IntField(default=0, help_text="Number of downloads")
    share_count = fields.IntField(default=0, help_text="Number of shares")
    like_count = fields.IntField(default=0, help_text="Number of likes")
    comment_count = fields.IntField(default=0, help_text="Number of comments")

    # Performance metrics
    average_load_time = fields.FloatField(help_text="Average load time in seconds")
    cache_hit_rate = fields.FloatField(help_text="Cache hit rate percentage")
    error_rate = fields.FloatField(help_text="Error rate percentage")
    success_rate = fields.FloatField(help_text="Success rate percentage")

    # Storage metrics
    total_storage_used = fields.IntField(
        default=0, help_text="Total storage used in bytes"
    )
    storage_cost = fields.FloatField(help_text="Storage cost for the period")
    bandwidth_used = fields.IntField(default=0, help_text="Bandwidth used in bytes")
    bandwidth_cost = fields.FloatField(help_text="Bandwidth cost for the period")

    # Processing metrics
    processing_jobs_completed = fields.IntField(
        default=0, help_text="Number of completed processing jobs"
    )
    processing_jobs_failed = fields.IntField(
        default=0, help_text="Number of failed processing jobs"
    )
    average_processing_time = fields.FloatField(
        help_text="Average processing time in seconds"
    )
    processing_cost = fields.FloatField(help_text="Processing cost for the period")

    # Content analysis
    moderation_reviews = fields.IntField(
        default=0, help_text="Number of moderation reviews"
    )
    content_flags = fields.IntField(default=0, help_text="Number of content flags")
    auto_approved = fields.IntField(
        default=0, help_text="Number of auto-approved content"
    )
    manual_reviews = fields.IntField(default=0, help_text="Number of manual reviews")

    # User behavior
    unique_users = fields.IntField(default=0, help_text="Number of unique users")
    new_users = fields.IntField(default=0, help_text="Number of new users")
    returning_users = fields.IntField(default=0, help_text="Number of returning users")
    user_engagement_score = fields.FloatField(help_text="User engagement score")

    # Device and platform breakdown
    device_breakdown = fields.DictField(default=dict, help_text="Usage by device type")
    platform_breakdown = fields.DictField(default=dict, help_text="Usage by platform")
    browser_breakdown = fields.DictField(default=dict, help_text="Usage by browser")

    # Geographic breakdown
    country_breakdown = fields.DictField(default=dict, help_text="Usage by country")
    region_breakdown = fields.DictField(default=dict, help_text="Usage by region")
    city_breakdown = fields.DictField(default=dict, help_text="Usage by city")

    # Time-based analysis
    hourly_breakdown = fields.DictField(default=dict, help_text="Usage by hour of day")
    daily_breakdown = fields.DictField(default=dict, help_text="Usage by day of week")
    monthly_breakdown = fields.DictField(default=dict, help_text="Usage by month")

    # Content type analysis
    media_type_breakdown = fields.DictField(
        default=dict, help_text="Usage by media type"
    )
    file_size_breakdown = fields.DictField(
        default=dict, help_text="Usage by file size ranges"
    )
    quality_breakdown = fields.DictField(
        default=dict, help_text="Usage by quality levels"
    )

    # Quality metrics
    average_quality_score = fields.FloatField(help_text="Average content quality score")
    compression_ratio = fields.FloatField(help_text="Average compression ratio")
    optimization_savings = fields.IntField(
        default=0, help_text="Storage savings from optimization"
    )

    # Network and CDN metrics
    cdn_hit_rate = fields.FloatField(help_text="CDN hit rate percentage")
    origin_requests = fields.IntField(default=0, help_text="Number of origin requests")
    cdn_requests = fields.IntField(default=0, help_text="Number of CDN requests")
    cache_miss_rate = fields.FloatField(help_text="Cache miss rate percentage")

    # Revenue and cost analysis
    revenue_generated = fields.FloatField(default=0.0, help_text="Revenue generated")
    cost_per_view = fields.FloatField(help_text="Cost per view")
    cost_per_download = fields.FloatField(help_text="Cost per download")
    roi_percentage = fields.FloatField(help_text="Return on investment percentage")

    # Comparative analysis
    previous_period_comparison = fields.DictField(
        default=dict, help_text="Comparison with previous period"
    )
    growth_rate = fields.FloatField(help_text="Growth rate percentage")
    trend_analysis = fields.DictField(default=dict, help_text="Trend analysis data")

    # Additional metrics
    custom_metrics = fields.DictField(default=dict, help_text="Custom metrics and KPIs")
    alerts_triggered = fields.IntField(
        default=0, help_text="Number of alerts triggered"
    )
    anomalies_detected = fields.IntField(
        default=0, help_text="Number of anomalies detected"
    )

    class Meta:
        collection = "media_analytics"
        indexes = [
            "analytics_type",
            "period",
            "period_start",
            "period_end",
            "media_file_id",
            "album_id",
            "user_id",
            ("analytics_type", "period"),
            ("period_start", "period_end"),
            ("analytics_type", "period_start"),
            ("user_id", "analytics_type", "period"),
            ("media_file_id", "analytics_type", "period"),
        ]

    def add_view(
        self,
        user_id: ObjectId | None = None,
        device_type: str | None = None,
        platform: str | None = None,
        country: str | None = None,
    ):
        """Add a view to analytics"""
        self.view_count += 1
        if user_id:
            self.unique_users = max(
                self.unique_users, 1
            )  # This should be calculated properly

        # Update breakdowns
        if device_type:
            self.device_breakdown[device_type] = (
                self.device_breakdown.get(device_type, 0) + 1
            )
        if platform:
            self.platform_breakdown[platform] = (
                self.platform_breakdown.get(platform, 0) + 1
            )
        if country:
            self.country_breakdown[country] = self.country_breakdown.get(country, 0) + 1

    def add_download(self, user_id: ObjectId | None = None):
        """Add a download to analytics"""
        self.download_count += 1

    def add_share(self, user_id: ObjectId | None = None):
        """Add a share to analytics"""
        self.share_count += 1

    def add_like(self, user_id: ObjectId | None = None):
        """Add a like to analytics"""
        self.like_count += 1

    def add_comment(self, user_id: ObjectId | None = None):
        """Add a comment to analytics"""
        self.comment_count += 1

    def update_performance_metrics(
        self, load_time: float, cache_hit: bool, success: bool
    ):
        """Update performance metrics"""
        # Update average load time (simplified calculation)
        if self.average_load_time is None:
            self.average_load_time = load_time
        else:
            self.average_load_time = (self.average_load_time + load_time) / 2

        # Update cache hit rate (simplified calculation)
        if cache_hit:
            self.cache_hit_rate = (self.cache_hit_rate or 0) + 1
        else:
            self.cache_hit_rate = (self.cache_hit_rate or 0) - 1

        # Update success rate (simplified calculation)
        if success:
            self.success_rate = (self.success_rate or 0) + 1
        else:
            self.success_rate = (self.success_rate or 0) - 1

    def update_storage_metrics(self, storage_used: int, bandwidth_used: int):
        """Update storage and bandwidth metrics"""
        self.total_storage_used += storage_used
        self.bandwidth_used += bandwidth_used

    def update_processing_metrics(self, completed: bool, processing_time: float):
        """Update processing metrics"""
        if completed:
            self.processing_jobs_completed += 1
        else:
            self.processing_jobs_failed += 1

        # Update average processing time (simplified calculation)
        if self.average_processing_time is None:
            self.average_processing_time = processing_time
        else:
            self.average_processing_time = (
                self.average_processing_time + processing_time
            ) / 2

    def update_moderation_metrics(self, auto_approved: bool, flagged: bool):
        """Update moderation metrics"""
        self.moderation_reviews += 1
        if auto_approved:
            self.auto_approved += 1
        else:
            self.manual_reviews += 1

        if flagged:
            self.content_flags += 1

    def calculate_engagement_score(self) -> float:
        """Calculate user engagement score"""
        total_interactions = (
            self.view_count
            + self.download_count
            + self.share_count
            + self.like_count
            + self.comment_count
        )
        if self.unique_users > 0:
            return total_interactions / self.unique_users
        return 0.0

    def calculate_growth_rate(self, previous_analytics: 'MediaAnalytics') -> float:
        """Calculate growth rate compared to previous period"""
        if not previous_analytics:
            return 0.0

        current_total = self.view_count + self.download_count + self.share_count
        previous_total = (
            previous_analytics.view_count
            + previous_analytics.download_count
            + previous_analytics.share_count
        )

        if previous_total == 0:
            return 100.0 if current_total > 0 else 0.0

        return ((current_total - previous_total) / previous_total) * 100

    def calculate_cost_metrics(self):
        """Calculate cost-related metrics"""
        if self.view_count > 0:
            self.cost_per_view = (
                self.storage_cost + self.bandwidth_cost + self.processing_cost
            ) / self.view_count

        if self.download_count > 0:
            self.cost_per_download = (
                self.storage_cost + self.bandwidth_cost + self.processing_cost
            ) / self.download_count

        total_cost = self.storage_cost + self.bandwidth_cost + self.processing_cost
        if total_cost > 0:
            self.roi_percentage = (self.revenue_generated / total_cost) * 100

    def get_top_countries(self, limit: int = 10) -> list[tuple]:
        """Get top countries by usage"""
        return sorted(self.country_breakdown.items(), key=lambda x: x[1], reverse=True)[
            :limit
        ]

    def get_top_devices(self, limit: int = 10) -> list[tuple]:
        """Get top devices by usage"""
        return sorted(self.device_breakdown.items(), key=lambda x: x[1], reverse=True)[
            :limit
        ]

    def get_top_platforms(self, limit: int = 10) -> list[tuple]:
        """Get top platforms by usage"""
        return sorted(
            self.platform_breakdown.items(), key=lambda x: x[1], reverse=True
        )[:limit]

    def get_peak_hours(self, limit: int = 5) -> list[tuple]:
        """Get peak usage hours"""
        return sorted(self.hourly_breakdown.items(), key=lambda x: x[1], reverse=True)[
            :limit
        ]

    def get_peak_days(self, limit: int = 7) -> list[tuple]:
        """Get peak usage days"""
        return sorted(self.daily_breakdown.items(), key=lambda x: x[1], reverse=True)[
            :limit
        ]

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
            'usage': {
                'views': self.view_count,
                'downloads': self.download_count,
                'shares': self.share_count,
                'likes': self.like_count,
                'comments': self.comment_count,
                'unique_users': self.unique_users,
            },
            'performance': {
                'average_load_time': self.average_load_time,
                'cache_hit_rate': self.cache_hit_rate,
                'success_rate': self.success_rate,
                'error_rate': self.error_rate,
            },
            'costs': {
                'storage_cost': self.storage_cost,
                'bandwidth_cost': self.bandwidth_cost,
                'processing_cost': self.processing_cost,
                'total_cost': (self.storage_cost or 0)
                + (self.bandwidth_cost or 0)
                + (self.processing_cost or 0),
                'revenue': self.revenue_generated,
                'roi': self.roi_percentage,
            },
            'engagement_score': self.calculate_engagement_score(),
            'growth_rate': self.growth_rate,
        }
