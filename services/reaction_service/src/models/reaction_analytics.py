"""
Reaction analytics model for reaction service
"""

from datetime import datetime, timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class AnalyticsType(str, Enum):
    """Analytics types"""

    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"
    REAL_TIME = "real_time"
    CUSTOM = "custom"


class ReactionAnalytics(BaseDocument):
    """
    Reaction analytics model for tracking reaction statistics and trends
    """

    # Basic information
    target_type = fields.StrField(
        required=True
    )  # "post", "comment", "reply", "user", "page"
    target_id = fields.ObjectIdField(required=True)

    # Analytics period
    analytics_type = fields.StrField(required=True)
    period_start = fields.DateTimeField(required=True)
    period_end = fields.DateTimeField(required=True)

    # Reaction statistics
    total_reactions = fields.IntField(default=0)
    unique_users = fields.IntField(default=0)
    reaction_types_count = fields.DictField(default=dict)  # {reaction_type: count}

    # Positive/negative breakdown
    positive_reactions = fields.IntField(default=0)
    negative_reactions = fields.IntField(default=0)
    neutral_reactions = fields.IntField(default=0)

    # Engagement metrics
    engagement_rate = fields.FloatField(default=0.0)
    reaction_rate = fields.FloatField(default=0.0)
    viral_coefficient = fields.FloatField(default=0.0)

    # User behavior
    new_reactors = fields.IntField(default=0)
    returning_reactors = fields.IntField(default=0)
    anonymous_reactions = fields.IntField(default=0)

    # Time-based metrics
    peak_reaction_time = fields.DateTimeField(allow_none=True)
    reaction_velocity = fields.FloatField(default=0.0)  # Reactions per hour
    reaction_acceleration = fields.FloatField(default=0.0)  # Change in velocity

    # Geographic data
    geographic_distribution = fields.DictField(default=dict)  # {country: count}
    top_countries = fields.ListField(fields.StrField(), default=list)

    # Device/platform data
    device_distribution = fields.DictField(default=dict)  # {device_type: count}
    platform_distribution = fields.DictField(default=dict)  # {platform: count}

    # Content analysis
    content_sentiment = fields.FloatField(default=0.0)  # -1 to 1
    content_categories = fields.ListField(fields.StrField(), default=list)
    trending_topics = fields.ListField(fields.StrField(), default=list)

    # Comparative metrics
    previous_period_comparison = fields.DictField(default=dict)
    benchmark_comparison = fields.DictField(default=dict)

    # Quality metrics
    reaction_quality_score = fields.FloatField(default=0.0)
    spam_reactions = fields.IntField(default=0)
    moderated_reactions = fields.IntField(default=0)

    # Network effects
    network_reach = fields.IntField(default=0)
    network_depth = fields.IntField(default=0)
    influence_score = fields.FloatField(default=0.0)

    # Revenue impact (if applicable)
    revenue_impact = fields.FloatField(default=0.0)
    conversion_rate = fields.FloatField(default=0.0)

    # Analytics metadata
    is_processed = fields.BoolField(default=False)
    processing_status = fields.StrField(
        default="pending"
    )  # "pending", "processing", "completed", "failed"
    processing_notes = fields.StrField(allow_none=True)

    # Analytics context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)

    class Meta:
        collection_name = "reaction_analytics"
        indexes = [
            ("target_type", "target_id", "analytics_type"),
            "target_type",
            "target_id",
            "analytics_type",
            "period_start",
            "period_end",
            "is_processed",
            "processing_status",
            "created_at",
        ]

    def is_daily(self) -> bool:
        """Check if analytics is daily"""
        return self.analytics_type == AnalyticsType.DAILY

    def is_weekly(self) -> bool:
        """Check if analytics is weekly"""
        return self.analytics_type == AnalyticsType.WEEKLY

    def is_monthly(self) -> bool:
        """Check if analytics is monthly"""
        return self.analytics_type == AnalyticsType.MONTHLY

    def is_yearly(self) -> bool:
        """Check if analytics is yearly"""
        return self.analytics_type == AnalyticsType.YEARLY

    def is_real_time(self) -> bool:
        """Check if analytics is real-time"""
        return self.analytics_type == AnalyticsType.REAL_TIME

    def is_custom(self) -> bool:
        """Check if analytics is custom period"""
        return self.analytics_type == AnalyticsType.CUSTOM

    def is_processing(self) -> bool:
        """Check if analytics is processing"""
        return self.processing_status == "processing"

    def is_completed(self) -> bool:
        """Check if analytics is completed"""
        return self.processing_status == "completed"

    def is_failed(self) -> bool:
        """Check if analytics is failed"""
        return self.processing_status == "failed"

    def mark_processing(self):
        """Mark analytics as processing"""
        self.processing_status = "processing"
        self.is_processed = False

    def mark_completed(self, notes: str | None = None):
        """Mark analytics as completed"""
        self.processing_status = "completed"
        self.is_processed = True
        if notes:
            self.processing_notes = notes

    def mark_failed(self, notes: str | None = None):
        """Mark analytics as failed"""
        self.processing_status = "failed"
        self.is_processed = False
        if notes:
            self.processing_notes = notes

    def add_reaction_type_count(self, reaction_type: str, count: int):
        """Add reaction type count"""
        if not self.reaction_types_count:
            self.reaction_types_count = {}
        self.reaction_types_count[reaction_type] = count

    def get_reaction_type_count(self, reaction_type: str) -> int:
        """Get reaction type count"""
        if not self.reaction_types_count:
            return 0
        return self.reaction_types_count.get(reaction_type, 0)

    def increment_positive_reactions(self, count: int = 1):
        """Increment positive reactions"""
        self.positive_reactions += count

    def increment_negative_reactions(self, count: int = 1):
        """Increment negative reactions"""
        self.negative_reactions += count

    def increment_neutral_reactions(self, count: int = 1):
        """Increment neutral reactions"""
        self.neutral_reactions += count

    def set_engagement_rate(self, rate: float):
        """Set engagement rate"""
        self.engagement_rate = rate

    def set_reaction_rate(self, rate: float):
        """Set reaction rate"""
        self.reaction_rate = rate

    def set_viral_coefficient(self, coefficient: float):
        """Set viral coefficient"""
        self.viral_coefficient = coefficient

    def set_peak_reaction_time(self, peak_time: datetime):
        """Set peak reaction time"""
        self.peak_reaction_time = peak_time

    def set_reaction_velocity(self, velocity: float):
        """Set reaction velocity"""
        self.reaction_velocity = velocity

    def set_reaction_acceleration(self, acceleration: float):
        """Set reaction acceleration"""
        self.reaction_acceleration = acceleration

    def add_geographic_data(self, country: str, count: int):
        """Add geographic data"""
        if not self.geographic_distribution:
            self.geographic_distribution = {}
        self.geographic_distribution[country] = count

    def add_device_data(self, device_type: str, count: int):
        """Add device data"""
        if not self.device_distribution:
            self.device_distribution = {}
        self.device_distribution[device_type] = count

    def add_platform_data(self, platform: str, count: int):
        """Add platform data"""
        if not self.platform_distribution:
            self.platform_distribution = {}
        self.platform_distribution[platform] = count

    def set_content_sentiment(self, sentiment: float):
        """Set content sentiment (-1 to 1)"""
        self.content_sentiment = sentiment

    def add_content_category(self, category: str):
        """Add content category"""
        if category not in self.content_categories:
            self.content_categories.append(category)

    def add_trending_topic(self, topic: str):
        """Add trending topic"""
        if topic not in self.trending_topics:
            self.trending_topics.append(topic)

    def set_previous_period_comparison(self, comparison_data: dict[str, Any]):
        """Set previous period comparison"""
        self.previous_period_comparison = comparison_data

    def set_benchmark_comparison(self, benchmark_data: dict[str, Any]):
        """Set benchmark comparison"""
        self.benchmark_comparison = benchmark_data

    def set_reaction_quality_score(self, score: float):
        """Set reaction quality score"""
        self.reaction_quality_score = score

    def increment_spam_reactions(self, count: int = 1):
        """Increment spam reactions"""
        self.spam_reactions += count

    def increment_moderated_reactions(self, count: int = 1):
        """Increment moderated reactions"""
        self.moderated_reactions += count

    def set_network_metrics(self, reach: int, depth: int, influence: float):
        """Set network metrics"""
        self.network_reach = reach
        self.network_depth = depth
        self.influence_score = influence

    def set_revenue_impact(self, impact: float, conversion_rate: float):
        """Set revenue impact"""
        self.revenue_impact = impact
        self.conversion_rate = conversion_rate

    def set_context(self, key: str, value: Any):
        """Set context data"""
        if not self.context:
            self.context = {}
        self.context[key] = value

    def get_context(self, key: str, default: Any = None) -> Any:
        """Get context data"""
        if not self.context:
            return default
        return self.context.get(key, default)

    def get_period_duration(self) -> int:
        """Get period duration in hours"""
        duration = self.period_end - self.period_start
        return int(duration.total_seconds() / 3600)

    def get_reaction_density(self) -> float:
        """Get reaction density (reactions per hour)"""
        duration_hours = self.get_period_duration()
        if duration_hours == 0:
            return 0.0
        return self.total_reactions / duration_hours

    def get_sentiment_ratio(self) -> float:
        """Get sentiment ratio (positive / total)"""
        if self.total_reactions == 0:
            return 0.0
        return self.positive_reactions / self.total_reactions

    def get_quality_ratio(self) -> float:
        """Get quality ratio (quality reactions / total)"""
        if self.total_reactions == 0:
            return 0.0
        quality_reactions = (
            self.total_reactions - self.spam_reactions - self.moderated_reactions
        )
        return quality_reactions / self.total_reactions

    def get_top_reaction_type(self) -> str | None:
        """Get top reaction type"""
        if not self.reaction_types_count:
            return None
        return max(self.reaction_types_count, key=self.reaction_types_count.get)

    def get_top_country(self) -> str | None:
        """Get top country"""
        if not self.geographic_distribution:
            return None
        return max(self.geographic_distribution, key=self.geographic_distribution.get)

    def get_top_device(self) -> str | None:
        """Get top device type"""
        if not self.device_distribution:
            return None
        return max(self.device_distribution, key=self.device_distribution.get)

    def get_top_platform(self) -> str | None:
        """Get top platform"""
        if not self.platform_distribution:
            return None
        return max(self.platform_distribution, key=self.platform_distribution.get)

    def to_dict(self) -> dict[str, Any]:
        """Convert analytics to dictionary"""
        return {
            'id': str(self.id),
            'target_type': self.target_type,
            'target_id': str(self.target_id),
            'analytics_type': self.analytics_type,
            'period_start': self.period_start.isoformat(),
            'period_end': self.period_end.isoformat(),
            'total_reactions': self.total_reactions,
            'unique_users': self.unique_users,
            'reaction_types_count': self.reaction_types_count,
            'positive_reactions': self.positive_reactions,
            'negative_reactions': self.negative_reactions,
            'neutral_reactions': self.neutral_reactions,
            'engagement_rate': self.engagement_rate,
            'reaction_rate': self.reaction_rate,
            'viral_coefficient': self.viral_coefficient,
            'new_reactors': self.new_reactors,
            'returning_reactors': self.returning_reactors,
            'anonymous_reactions': self.anonymous_reactions,
            'peak_reaction_time': (
                self.peak_reaction_time.isoformat() if self.peak_reaction_time else None
            ),
            'reaction_velocity': self.reaction_velocity,
            'reaction_acceleration': self.reaction_acceleration,
            'geographic_distribution': self.geographic_distribution,
            'top_countries': self.top_countries,
            'device_distribution': self.device_distribution,
            'platform_distribution': self.platform_distribution,
            'content_sentiment': self.content_sentiment,
            'content_categories': self.content_categories,
            'trending_topics': self.trending_topics,
            'previous_period_comparison': self.previous_period_comparison,
            'benchmark_comparison': self.benchmark_comparison,
            'reaction_quality_score': self.reaction_quality_score,
            'spam_reactions': self.spam_reactions,
            'moderated_reactions': self.moderated_reactions,
            'network_reach': self.network_reach,
            'network_depth': self.network_depth,
            'influence_score': self.influence_score,
            'revenue_impact': self.revenue_impact,
            'conversion_rate': self.conversion_rate,
            'is_processed': self.is_processed,
            'processing_status': self.processing_status,
            'processing_notes': self.processing_notes,
            'context': self.context,
            'source': self.source,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_target(
        cls, target_type: str, target_id: str, analytics_type: str | None = None
    ):
        """Find analytics by target"""
        query = {'target_type': target_type, 'target_id': target_id}
        if analytics_type:
            query['analytics_type'] = analytics_type
        return cls.find(query)

    @classmethod
    async def find_by_period(
        cls,
        period_start: datetime,
        period_end: datetime,
        analytics_type: str | None = None,
    ):
        """Find analytics by period"""
        query = {
            'period_start': {'$gte': period_start},
            'period_end': {'$lte': period_end},
        }
        if analytics_type:
            query['analytics_type'] = analytics_type
        return cls.find(query)

    @classmethod
    async def find_pending_analytics(cls, limit: int = 100):
        """Find pending analytics"""
        return cls.find({'processing_status': 'pending'}).limit(limit)

    @classmethod
    async def find_failed_analytics(cls, limit: int = 50):
        """Find failed analytics"""
        return cls.find({'processing_status': 'failed'}).limit(limit)

    @classmethod
    async def find_high_engagement_analytics(
        cls, min_engagement: float = 0.1, limit: int = 50
    ):
        """Find high engagement analytics"""
        return (
            cls.find({'engagement_rate': {'$gte': min_engagement}})
            .sort([('engagement_rate', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_trending_analytics(
        cls, min_viral_coefficient: float = 1.0, limit: int = 50
    ):
        """Find trending analytics"""
        return (
            cls.find({'viral_coefficient': {'$gte': min_viral_coefficient}})
            .sort([('viral_coefficient', -1)])
            .limit(limit)
        )

    @classmethod
    async def get_analytics_summary(
        cls, target_type: str, target_id: str, analytics_type: str
    ) -> dict[str, Any]:
        """Get analytics summary"""
        analytics = await cls.find_by_target(
            target_type, target_id, analytics_type
        ).to_list(None)

        if not analytics:
            return {}

        total_reactions = sum(a.total_reactions for a in analytics)
        total_users = sum(a.unique_users for a in analytics)
        avg_engagement = sum(a.engagement_rate for a in analytics) / len(analytics)

        return {
            'total_reactions': total_reactions,
            'total_users': total_users,
            'average_engagement': avg_engagement,
            'analytics_count': len(analytics),
        }

    @classmethod
    async def cleanup_old_analytics(cls, days: int = 365):
        """Clean up old analytics"""
        cutoff_date = get_current_utc_datetime() - timedelta(days=days)

        old_analytics = await cls.find(
            {'period_end': {'$lte': cutoff_date}, 'processing_status': 'completed'}
        ).to_list(None)

        for analytics in old_analytics:
            await analytics.delete()

        return len(old_analytics)
