from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp


class AnalyticsType(str, Enum):
    """Analytics types"""

    QUERY_PERFORMANCE = "query_performance"
    SEARCH_BEHAVIOR = "search_behavior"
    RESULT_ANALYSIS = "result_analysis"
    INDEX_PERFORMANCE = "index_performance"
    USER_ENGAGEMENT = "user_engagement"
    CONTENT_ANALYSIS = "content_analysis"
    TRENDING_SEARCHES = "trending_searches"
    SEARCH_QUALITY = "search_quality"


class AnalyticsPeriod(str, Enum):
    """Analytics periods"""

    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


class SearchAnalytics(BaseDocument):
    """
    Search analytics model for tracking search performance and user behavior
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
    index_id = fields.ObjectIdField(help_text="Specific index ID")
    user_id = fields.ObjectIdField(help_text="Specific user ID")

    # Query performance metrics
    total_queries = fields.IntField(default=0, help_text="Total number of queries")
    successful_queries = fields.IntField(default=0, help_text="Successful queries")
    failed_queries = fields.IntField(default=0, help_text="Failed queries")
    timeout_queries = fields.IntField(default=0, help_text="Timeout queries")
    cancelled_queries = fields.IntField(default=0, help_text="Cancelled queries")

    # Performance metrics
    average_query_time = fields.FloatField(help_text="Average query time in seconds")
    median_query_time = fields.FloatField(help_text="Median query time in seconds")
    p95_query_time = fields.FloatField(help_text="95th percentile query time")
    p99_query_time = fields.FloatField(help_text="99th percentile query time")
    max_query_time = fields.FloatField(help_text="Maximum query time in seconds")

    # Cache performance
    cache_hits = fields.IntField(default=0, help_text="Cache hits")
    cache_misses = fields.IntField(default=0, help_text="Cache misses")
    cache_hit_rate = fields.FloatField(help_text="Cache hit rate percentage")
    cache_size_bytes = fields.IntField(default=0, help_text="Cache size in bytes")

    # Search behavior metrics
    unique_users = fields.IntField(default=0, help_text="Unique users")
    new_users = fields.IntField(default=0, help_text="New users")
    returning_users = fields.IntField(default=0, help_text="Returning users")
    average_queries_per_user = fields.FloatField(help_text="Average queries per user")
    session_duration_avg = fields.FloatField(
        help_text="Average session duration in seconds"
    )

    # Query analysis
    query_types_breakdown = fields.DictField(
        default=dict, help_text="Query types breakdown"
    )
    query_length_analysis = fields.DictField(
        default=dict, help_text="Query length analysis"
    )
    language_breakdown = fields.DictField(default=dict, help_text="Language breakdown")
    device_breakdown = fields.DictField(default=dict, help_text="Device breakdown")
    platform_breakdown = fields.DictField(default=dict, help_text="Platform breakdown")

    # Result analysis
    total_results = fields.IntField(default=0, help_text="Total results returned")
    average_results_per_query = fields.FloatField(help_text="Average results per query")
    zero_result_queries = fields.IntField(
        default=0, help_text="Queries with zero results"
    )
    high_result_queries = fields.IntField(
        default=0, help_text="Queries with many results"
    )
    result_coverage_rate = fields.FloatField(help_text="Result coverage rate")

    # User engagement
    click_through_rate = fields.FloatField(help_text="Click-through rate")
    result_click_count = fields.IntField(default=0, help_text="Total result clicks")
    query_refinement_rate = fields.FloatField(help_text="Query refinement rate")
    search_abandonment_rate = fields.FloatField(help_text="Search abandonment rate")
    conversion_rate = fields.FloatField(help_text="Conversion rate")

    # Content analysis
    content_types_breakdown = fields.DictField(
        default=dict, help_text="Content types breakdown"
    )
    top_content = fields.ListField(
        fields.DictField(), default=list, help_text="Top performing content"
    )
    trending_content = fields.ListField(
        fields.DictField(), default=list, help_text="Trending content"
    )
    content_quality_score = fields.FloatField(help_text="Content quality score")

    # Trending searches
    trending_queries = fields.ListField(
        fields.DictField(), default=list, help_text="Trending search queries"
    )
    trending_keywords = fields.ListField(
        fields.DictField(), default=list, help_text="Trending keywords"
    )
    trending_topics = fields.ListField(
        fields.DictField(), default=list, help_text="Trending topics"
    )
    search_volume_trends = fields.DictField(
        default=dict, help_text="Search volume trends"
    )

    # Geographic analysis
    country_breakdown = fields.DictField(default=dict, help_text="Country breakdown")
    region_breakdown = fields.DictField(default=dict, help_text="Region breakdown")
    city_breakdown = fields.DictField(default=dict, help_text="City breakdown")

    # Time-based analysis
    hourly_breakdown = fields.DictField(default=dict, help_text="Hourly breakdown")
    daily_breakdown = fields.DictField(default=dict, help_text="Daily breakdown")
    weekly_breakdown = fields.DictField(default=dict, help_text="Weekly breakdown")
    peak_usage_times = fields.ListField(
        fields.DictField(), default=list, help_text="Peak usage times"
    )

    # Index performance
    index_usage_breakdown = fields.DictField(
        default=dict, help_text="Index usage breakdown"
    )
    index_performance_scores = fields.DictField(
        default=dict, help_text="Index performance scores"
    )
    index_health_scores = fields.DictField(
        default=dict, help_text="Index health scores"
    )
    index_optimization_metrics = fields.DictField(
        default=dict, help_text="Index optimization metrics"
    )

    # Search quality metrics
    relevance_score_avg = fields.FloatField(help_text="Average relevance score")
    user_satisfaction_score = fields.FloatField(help_text="User satisfaction score")
    search_quality_score = fields.FloatField(help_text="Overall search quality score")
    error_rate = fields.FloatField(help_text="Error rate percentage")
    success_rate = fields.FloatField(help_text="Success rate percentage")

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
        collection = "search_analytics"
        indexes = [
            "analytics_type",
            "period",
            "period_start",
            "period_end",
            "index_id",
            "user_id",
            ("analytics_type", "period"),
            ("period_start", "period_end"),
            ("analytics_type", "period_start"),
            ("index_id", "analytics_type", "period"),
            ("user_id", "analytics_type", "period"),
        ]

    def calculate_success_rate(self):
        """Calculate success rate"""
        if self.total_queries == 0:
            self.success_rate = 0.0
        else:
            self.success_rate = (self.successful_queries / self.total_queries) * 100

    def calculate_error_rate(self):
        """Calculate error rate"""
        if self.total_queries == 0:
            self.error_rate = 0.0
        else:
            failed_total = (
                self.failed_queries + self.timeout_queries + self.cancelled_queries
            )
            self.error_rate = (failed_total / self.total_queries) * 100

    def calculate_cache_hit_rate(self):
        """Calculate cache hit rate"""
        total_cache_requests = self.cache_hits + self.cache_misses
        if total_cache_requests == 0:
            self.cache_hit_rate = 0.0
        else:
            self.cache_hit_rate = (self.cache_hits / total_cache_requests) * 100

    def calculate_click_through_rate(self):
        """Calculate click-through rate"""
        if self.total_queries == 0:
            self.click_through_rate = 0.0
        else:
            self.click_through_rate = (
                self.result_click_count / self.total_queries
            ) * 100

    def calculate_conversion_rate(self):
        """Calculate conversion rate"""
        if self.result_click_count == 0:
            self.conversion_rate = 0.0
        else:
            # This would need conversion data
            self.conversion_rate = 0.0  # Placeholder

    def calculate_search_abandonment_rate(self):
        """Calculate search abandonment rate"""
        if self.total_queries == 0:
            self.search_abandonment_rate = 0.0
        else:
            # This would need abandonment data
            self.search_abandonment_rate = 0.0  # Placeholder

    def add_query_type_metric(self, query_type: str, count: int):
        """Add query type metric"""
        if not self.query_types_breakdown:
            self.query_types_breakdown = {}
        self.query_types_breakdown[query_type] = count

    def add_language_metric(self, language: str, count: int):
        """Add language metric"""
        if not self.language_breakdown:
            self.language_breakdown = {}
        self.language_breakdown[language] = count

    def add_device_metric(self, device: str, count: int):
        """Add device metric"""
        if not self.device_breakdown:
            self.device_breakdown = {}
        self.device_breakdown[device] = count

    def add_platform_metric(self, platform: str, count: int):
        """Add platform metric"""
        if not self.platform_breakdown:
            self.platform_breakdown = {}
        self.platform_breakdown[platform] = count

    def add_content_type_metric(
        self, content_type: str, count: int, engagement: int = 0
    ):
        """Add content type metric"""
        if not self.content_types_breakdown:
            self.content_types_breakdown = {}
        self.content_types_breakdown[content_type] = {
            "count": count,
            "engagement": engagement,
        }

    def add_geographic_metric(self, country: str, count: int):
        """Add geographic metric"""
        if not self.country_breakdown:
            self.country_breakdown = {}
        self.country_breakdown[country] = count

    def add_time_metric(self, time_key: str, count: int):
        """Add time-based metric"""
        if not self.hourly_breakdown:
            self.hourly_breakdown = {}
        self.hourly_breakdown[time_key] = count

    def add_trending_query(self, query: str, count: int, growth_rate: float):
        """Add trending query"""
        self.trending_queries.append(
            {
                "query": query,
                "count": count,
                "growth_rate": growth_rate,
                "timestamp": get_current_timestamp(),
            }
        )

    def add_trending_keyword(self, keyword: str, count: int, growth_rate: float):
        """Add trending keyword"""
        self.trending_keywords.append(
            {
                "keyword": keyword,
                "count": count,
                "growth_rate": growth_rate,
                "timestamp": get_current_timestamp(),
            }
        )

    def add_trending_topic(self, topic: str, count: int, growth_rate: float):
        """Add trending topic"""
        self.trending_topics.append(
            {
                "topic": topic,
                "count": count,
                "growth_rate": growth_rate,
                "timestamp": get_current_timestamp(),
            }
        )

    def add_top_content(
        self, content_id: ObjectId, content_type: str, score: float, engagement: int
    ):
        """Add top performing content"""
        self.top_content.append(
            {
                "content_id": content_id,
                "content_type": content_type,
                "score": score,
                "engagement": engagement,
                "timestamp": get_current_timestamp(),
            }
        )

    def add_trending_content(
        self, content_id: ObjectId, content_type: str, viral_score: float, shares: int
    ):
        """Add trending content"""
        self.trending_content.append(
            {
                "content_id": content_id,
                "content_type": content_type,
                "viral_score": viral_score,
                "shares": shares,
                "timestamp": get_current_timestamp(),
            }
        )

    def add_index_performance(
        self, index_id: ObjectId, performance_score: float, health_score: float
    ):
        """Add index performance data"""
        if not self.index_performance_scores:
            self.index_performance_scores = {}
        if not self.index_health_scores:
            self.index_health_scores = {}

        self.index_performance_scores[str(index_id)] = performance_score
        self.index_health_scores[str(index_id)] = health_score

    def calculate_growth_rate(self, previous_analytics: 'SearchAnalytics') -> float:
        """Calculate growth rate compared to previous period"""
        if not previous_analytics:
            return 0.0

        current_total = self.total_queries
        previous_total = previous_analytics.total_queries

        if previous_total == 0:
            return 100.0 if current_total > 0 else 0.0

        return ((current_total - previous_total) / previous_total) * 100

    def calculate_search_quality_score(self) -> float:
        """Calculate overall search quality score"""
        # Weighted combination of various quality metrics
        relevance_weight = 0.3
        performance_weight = 0.25
        engagement_weight = 0.25
        satisfaction_weight = 0.2

        relevance_score = getattr(self, 'relevance_score_avg', 0.5)
        performance_score = 1.0 - (getattr(self, 'error_rate', 0.0) / 100)
        engagement_score = min(1.0, getattr(self, 'click_through_rate', 0.0) / 100)
        satisfaction_score = getattr(self, 'user_satisfaction_score', 0.5)

        self.search_quality_score = (
            relevance_score * relevance_weight
            + performance_score * performance_weight
            + engagement_score * engagement_weight
            + satisfaction_score * satisfaction_weight
        )

        return self.search_quality_score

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
                'total_queries': self.total_queries,
                'successful_queries': self.successful_queries,
                'failed_queries': self.failed_queries,
                'average_query_time': self.average_query_time,
                'success_rate': self.success_rate,
                'error_rate': self.error_rate,
            },
            'cache': {
                'cache_hits': self.cache_hits,
                'cache_misses': self.cache_misses,
                'cache_hit_rate': self.cache_hit_rate,
                'cache_size_bytes': self.cache_size_bytes,
            },
            'engagement': {
                'unique_users': self.unique_users,
                'average_queries_per_user': self.average_queries_per_user,
                'click_through_rate': self.click_through_rate,
                'conversion_rate': self.conversion_rate,
            },
            'quality': {
                'search_quality_score': self.search_quality_score,
                'relevance_score_avg': self.relevance_score_avg,
                'user_satisfaction_score': self.user_satisfaction_score,
                'content_quality_score': self.content_quality_score,
            },
            'growth_rate': self.growth_rate,
        }
