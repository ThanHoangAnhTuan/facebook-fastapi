from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp


class AnalyticsType(str, Enum):
    """Analytics types"""

    FEED_PERFORMANCE = "feed_performance"
    USER_ENGAGEMENT = "user_engagement"
    CONTENT_ANALYSIS = "content_analysis"
    ALGORITHM_PERFORMANCE = "algorithm_performance"
    TRENDING_ANALYSIS = "trending_analysis"
    PERSONALIZATION = "personalization"
    QUALITY_METRICS = "quality_metrics"
    USER_BEHAVIOR = "user_behavior"


class AnalyticsPeriod(str, Enum):
    """Analytics periods"""

    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


class FeedAnalytics(BaseDocument):
    """
    Feed analytics model for tracking feed performance and user engagement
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
    feed_id = fields.ObjectIdField(help_text="Specific feed ID")
    user_id = fields.ObjectIdField(help_text="Specific user ID")
    algorithm_id = fields.ObjectIdField(help_text="Specific algorithm ID")

    # Feed performance metrics
    total_requests = fields.IntField(default=0, help_text="Total feed requests")
    successful_requests = fields.IntField(default=0, help_text="Successful requests")
    failed_requests = fields.IntField(default=0, help_text="Failed requests")
    average_response_time = fields.FloatField(
        help_text="Average response time in seconds"
    )
    cache_hit_rate = fields.FloatField(help_text="Cache hit rate percentage")
    error_rate = fields.FloatField(help_text="Error rate percentage")

    # User engagement metrics
    total_users = fields.IntField(default=0, help_text="Total unique users")
    active_users = fields.IntField(default=0, help_text="Active users")
    new_users = fields.IntField(default=0, help_text="New users")
    returning_users = fields.IntField(default=0, help_text="Returning users")
    user_retention_rate = fields.FloatField(help_text="User retention rate")
    user_engagement_score = fields.FloatField(help_text="User engagement score")

    # Content metrics
    total_items = fields.IntField(default=0, help_text="Total items")
    items_viewed = fields.IntField(default=0, help_text="Items viewed")
    items_clicked = fields.IntField(default=0, help_text="Items clicked")
    items_liked = fields.IntField(default=0, help_text="Items liked")
    items_shared = fields.IntField(default=0, help_text="Items shared")
    items_commented = fields.IntField(default=0, help_text="Items commented")

    # Engagement rates
    click_through_rate = fields.FloatField(help_text="Click-through rate")
    like_rate = fields.FloatField(help_text="Like rate")
    share_rate = fields.FloatField(help_text="Share rate")
    comment_rate = fields.FloatField(help_text="Comment rate")
    engagement_rate = fields.FloatField(help_text="Overall engagement rate")

    # Time-based metrics
    average_session_duration = fields.FloatField(
        help_text="Average session duration in seconds"
    )
    average_items_per_session = fields.FloatField(help_text="Average items per session")
    bounce_rate = fields.FloatField(help_text="Bounce rate percentage")
    scroll_depth = fields.FloatField(help_text="Average scroll depth percentage")

    # Algorithm performance
    algorithm_accuracy = fields.FloatField(help_text="Algorithm accuracy")
    algorithm_precision = fields.FloatField(help_text="Algorithm precision")
    algorithm_recall = fields.FloatField(help_text="Algorithm recall")
    algorithm_f1_score = fields.FloatField(help_text="Algorithm F1 score")
    personalization_effectiveness = fields.FloatField(
        help_text="Personalization effectiveness"
    )

    # Content analysis
    content_type_breakdown = fields.DictField(
        default=dict, help_text="Content type breakdown"
    )
    topic_breakdown = fields.DictField(default=dict, help_text="Topic breakdown")
    source_breakdown = fields.DictField(default=dict, help_text="Source breakdown")
    language_breakdown = fields.DictField(default=dict, help_text="Language breakdown")
    quality_breakdown = fields.DictField(default=dict, help_text="Quality breakdown")

    # User behavior analysis
    user_behavior_patterns = fields.DictField(
        default=dict, help_text="User behavior patterns"
    )
    peak_usage_hours = fields.ListField(
        fields.IntField(), default=list, help_text="Peak usage hours"
    )
    peak_usage_days = fields.ListField(
        fields.IntField(), default=list, help_text="Peak usage days"
    )
    device_breakdown = fields.DictField(default=dict, help_text="Device breakdown")
    platform_breakdown = fields.DictField(default=dict, help_text="Platform breakdown")

    # Geographic analysis
    country_breakdown = fields.DictField(default=dict, help_text="Country breakdown")
    region_breakdown = fields.DictField(default=dict, help_text="Region breakdown")
    city_breakdown = fields.DictField(default=dict, help_text="City breakdown")

    # Trending analysis
    trending_topics = fields.ListField(
        fields.DictField(), default=list, help_text="Trending topics"
    )
    trending_hashtags = fields.ListField(
        fields.DictField(), default=list, help_text="Trending hashtags"
    )
    trending_users = fields.ListField(
        fields.DictField(), default=list, help_text="Trending users"
    )
    viral_content = fields.ListField(
        fields.DictField(), default=list, help_text="Viral content"
    )

    # Quality metrics
    content_quality_score = fields.FloatField(help_text="Content quality score")
    spam_rate = fields.FloatField(help_text="Spam rate percentage")
    moderation_rate = fields.FloatField(help_text="Content moderation rate")
    user_satisfaction_score = fields.FloatField(help_text="User satisfaction score")
    content_diversity_score = fields.FloatField(help_text="Content diversity score")

    # Personalization metrics
    personalization_coverage = fields.FloatField(help_text="Personalization coverage")
    recommendation_accuracy = fields.FloatField(help_text="Recommendation accuracy")
    user_preference_alignment = fields.FloatField(help_text="User preference alignment")
    discovery_rate = fields.FloatField(help_text="Content discovery rate")

    # Performance optimization
    load_time_optimization = fields.DictField(
        default=dict, help_text="Load time optimization"
    )
    cache_performance = fields.DictField(default=dict, help_text="Cache performance")
    database_performance = fields.DictField(
        default=dict, help_text="Database performance"
    )
    api_performance = fields.DictField(default=dict, help_text="API performance")

    # Comparative analysis
    previous_period_comparison = fields.DictField(
        default=dict, help_text="Comparison with previous period"
    )
    growth_rate = fields.FloatField(help_text="Growth rate percentage")
    trend_analysis = fields.DictField(default=dict, help_text="Trend analysis data")
    benchmark_comparison = fields.DictField(
        default=dict, help_text="Benchmark comparison"
    )

    # Custom metrics
    custom_metrics = fields.DictField(default=dict, help_text="Custom metrics and KPIs")
    alerts_triggered = fields.IntField(
        default=0, help_text="Number of alerts triggered"
    )
    anomalies_detected = fields.IntField(
        default=0, help_text="Number of anomalies detected"
    )

    class Meta:
        collection = "feed_analytics"
        indexes = [
            "analytics_type",
            "period",
            "period_start",
            "period_end",
            "feed_id",
            "user_id",
            "algorithm_id",
            ("analytics_type", "period"),
            ("period_start", "period_end"),
            ("analytics_type", "period_start"),
            ("feed_id", "analytics_type", "period"),
            ("user_id", "analytics_type", "period"),
            ("algorithm_id", "analytics_type", "period"),
        ]

    def calculate_engagement_rate(self):
        """Calculate overall engagement rate"""
        if self.items_viewed > 0:
            total_engagement = (
                self.items_clicked
                + self.items_liked
                + self.items_shared
                + self.items_commented
            )
            self.engagement_rate = (total_engagement / self.items_viewed) * 100

    def calculate_click_through_rate(self):
        """Calculate click-through rate"""
        if self.items_viewed > 0:
            self.click_through_rate = (self.items_clicked / self.items_viewed) * 100

    def calculate_like_rate(self):
        """Calculate like rate"""
        if self.items_viewed > 0:
            self.like_rate = (self.items_liked / self.items_viewed) * 100

    def calculate_share_rate(self):
        """Calculate share rate"""
        if self.items_viewed > 0:
            self.share_rate = (self.items_shared / self.items_viewed) * 100

    def calculate_comment_rate(self):
        """Calculate comment rate"""
        if self.items_viewed > 0:
            self.comment_rate = (self.items_commented / self.items_viewed) * 100

    def calculate_user_retention_rate(self):
        """Calculate user retention rate"""
        if self.total_users > 0:
            self.user_retention_rate = (self.returning_users / self.total_users) * 100

    def calculate_error_rate(self):
        """Calculate error rate"""
        if self.total_requests > 0:
            self.error_rate = (self.failed_requests / self.total_requests) * 100

    def calculate_cache_hit_rate(self):
        """Calculate cache hit rate"""
        if self.total_requests > 0:
            # This would need cache hit data
            self.cache_hit_rate = 0.0  # Placeholder

    def add_content_type_metric(
        self, content_type: str, count: int, engagement: int = 0
    ):
        """Add content type metric"""
        if not self.content_type_breakdown:
            self.content_type_breakdown = {}

        if content_type not in self.content_type_breakdown:
            self.content_type_breakdown[content_type] = {"count": 0, "engagement": 0}

        self.content_type_breakdown[content_type]["count"] += count
        self.content_type_breakdown[content_type]["engagement"] += engagement

    def add_topic_metric(self, topic: str, count: int, engagement: int = 0):
        """Add topic metric"""
        if not self.topic_breakdown:
            self.topic_breakdown = {}

        if topic not in self.topic_breakdown:
            self.topic_breakdown[topic] = {"count": 0, "engagement": 0}

        self.topic_breakdown[topic]["count"] += count
        self.topic_breakdown[topic]["engagement"] += engagement

    def add_source_metric(self, source: str, count: int, engagement: int = 0):
        """Add source metric"""
        if not self.source_breakdown:
            self.source_breakdown = {}

        if source not in self.source_breakdown:
            self.source_breakdown[source] = {"count": 0, "engagement": 0}

        self.source_breakdown[source]["count"] += count
        self.source_breakdown[source]["engagement"] += engagement

    def add_language_metric(self, language: str, count: int, engagement: int = 0):
        """Add language metric"""
        if not self.language_breakdown:
            self.language_breakdown = {}

        if language not in self.language_breakdown:
            self.language_breakdown[language] = {"count": 0, "engagement": 0}

        self.language_breakdown[language]["count"] += count
        self.language_breakdown[language]["engagement"] += engagement

    def add_device_metric(self, device: str, count: int, engagement: int = 0):
        """Add device metric"""
        if not self.device_breakdown:
            self.device_breakdown = {}

        if device not in self.device_breakdown:
            self.device_breakdown[device] = {"count": 0, "engagement": 0}

        self.device_breakdown[device]["count"] += count
        self.device_breakdown[device]["engagement"] += engagement

    def add_platform_metric(self, platform: str, count: int, engagement: int = 0):
        """Add platform metric"""
        if not self.platform_breakdown:
            self.platform_breakdown = {}

        if platform not in self.platform_breakdown:
            self.platform_breakdown[platform] = {"count": 0, "engagement": 0}

        self.platform_breakdown[platform]["count"] += count
        self.platform_breakdown[platform]["engagement"] += engagement

    def add_geographic_metric(self, country: str, count: int, engagement: int = 0):
        """Add geographic metric"""
        if not self.country_breakdown:
            self.country_breakdown = {}

        if country not in self.country_breakdown:
            self.country_breakdown[country] = {"count": 0, "engagement": 0}

        self.country_breakdown[country]["count"] += count
        self.country_breakdown[country]["engagement"] += engagement

    def add_trending_topic(self, topic: str, score: float, growth_rate: float):
        """Add trending topic"""
        self.trending_topics.append(
            {
                "topic": topic,
                "score": score,
                "growth_rate": growth_rate,
                "timestamp": get_current_timestamp(),
            }
        )

    def add_trending_hashtag(self, hashtag: str, score: float, usage_count: int):
        """Add trending hashtag"""
        self.trending_hashtags.append(
            {
                "hashtag": hashtag,
                "score": score,
                "usage_count": usage_count,
                "timestamp": get_current_timestamp(),
            }
        )

    def add_trending_user(self, user_id: ObjectId, score: float, engagement: int):
        """Add trending user"""
        self.trending_users.append(
            {
                "user_id": user_id,
                "score": score,
                "engagement": engagement,
                "timestamp": get_current_timestamp(),
            }
        )

    def add_viral_content(self, content_id: ObjectId, viral_score: float, shares: int):
        """Add viral content"""
        self.viral_content.append(
            {
                "content_id": content_id,
                "viral_score": viral_score,
                "shares": shares,
                "timestamp": get_current_timestamp(),
            }
        )

    def calculate_growth_rate(self, previous_analytics: 'FeedAnalytics') -> float:
        """Calculate growth rate compared to previous period"""
        if not previous_analytics:
            return 0.0

        current_total = self.total_requests
        previous_total = previous_analytics.total_requests

        if previous_total == 0:
            return 100.0 if current_total > 0 else 0.0

        return ((current_total - previous_total) / previous_total) * 100

    def calculate_user_engagement_score(self) -> float:
        """Calculate user engagement score"""
        if self.total_users == 0:
            return 0.0

        total_engagement = (
            self.items_clicked
            + self.items_liked
            + self.items_shared
            + self.items_commented
        )
        return total_engagement / self.total_users

    def calculate_content_quality_score(self) -> float:
        """Calculate content quality score"""
        # Weighted combination of quality metrics
        quality_weight = 0.4
        engagement_weight = 0.3
        diversity_weight = 0.2
        satisfaction_weight = 0.1

        # Normalize scores (assuming they're between 0-1)
        quality_score = getattr(self, 'content_quality_score', 0.5)
        engagement_score = (
            min(1.0, self.engagement_rate / 100) if self.engagement_rate else 0.0
        )
        diversity_score = getattr(self, 'content_diversity_score', 0.5)
        satisfaction_score = getattr(self, 'user_satisfaction_score', 0.5)

        self.content_quality_score = (
            quality_score * quality_weight
            + engagement_score * engagement_weight
            + diversity_score * diversity_weight
            + satisfaction_score * satisfaction_weight
        )

        return self.content_quality_score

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
            'performance': {
                'total_requests': self.total_requests,
                'successful_requests': self.successful_requests,
                'failed_requests': self.failed_requests,
                'average_response_time': self.average_response_time,
                'cache_hit_rate': self.cache_hit_rate,
                'error_rate': self.error_rate,
            },
            'engagement': {
                'total_users': self.total_users,
                'active_users': self.active_users,
                'user_retention_rate': self.user_retention_rate,
                'user_engagement_score': self.user_engagement_score,
                'engagement_rate': self.engagement_rate,
                'click_through_rate': self.click_through_rate,
            },
            'content': {
                'total_items': self.total_items,
                'items_viewed': self.items_viewed,
                'items_clicked': self.items_clicked,
                'items_liked': self.items_liked,
                'items_shared': self.items_shared,
                'items_commented': self.items_commented,
            },
            'quality': {
                'content_quality_score': self.content_quality_score,
                'spam_rate': self.spam_rate,
                'user_satisfaction_score': self.user_satisfaction_score,
                'content_diversity_score': self.content_diversity_score,
            },
            'growth_rate': self.growth_rate,
        }
