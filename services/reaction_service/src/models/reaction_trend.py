"""
Reaction trend model for reaction service
"""

from datetime import datetime, timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime

# Trend strength thresholds
TREND_STRENGTH_WEAK = 0.1
TREND_STRENGTH_MODERATE = 0.3
TREND_STRENGTH_STRONG = 0.7

# Volatility level thresholds
VOLATILITY_LOW = 0.1
VOLATILITY_MEDIUM = 0.3
VOLATILITY_HIGH = 0.7

# Confidence level thresholds
CONFIDENCE_LOW = 0.3
CONFIDENCE_MEDIUM = 0.6
CONFIDENCE_HIGH = 0.8


class TrendType(str, Enum):
    """Trend types"""

    RISING = "rising"
    FALLING = "falling"
    STABLE = "stable"
    VOLATILE = "volatile"
    SEASONAL = "seasonal"
    VIRAL = "viral"
    TRENDING = "trending"
    DECLINING = "declining"


class ReactionTrend(BaseDocument):
    """
    Reaction trend model for tracking reaction trends and patterns
    """

    # Basic information
    target_type = fields.StrField(
        required=True
    )  # "post", "comment", "reply", "user", "page", "topic"
    target_id = fields.ObjectIdField(required=True)

    # Trend period
    trend_type = fields.StrField(required=True)
    period_start = fields.DateTimeField(required=True)
    period_end = fields.DateTimeField(required=True)

    # Trend metrics
    trend_score = fields.FloatField(default=0.0)  # Overall trend score
    trend_direction = fields.StrField(
        required=True
    )  # "up", "down", "stable", "volatile"
    trend_magnitude = fields.FloatField(default=0.0)  # How strong the trend is

    # Reaction trend data
    reaction_type_trends = fields.DictField(default=dict)  # {reaction_type: trend_data}
    total_reactions_trend = fields.ListField(
        fields.DictField(), default=list
    )  # Time series data

    # Trend analysis
    trend_velocity = fields.FloatField(default=0.0)  # Rate of change
    trend_acceleration = fields.FloatField(default=0.0)  # Change in velocity
    trend_volatility = fields.FloatField(default=0.0)  # How much it fluctuates

    # Peak analysis
    peak_reaction_time = fields.DateTimeField(allow_none=True)
    peak_reaction_count = fields.IntField(default=0)
    peak_reaction_type = fields.StrField(allow_none=True)

    # Trend patterns
    is_seasonal = fields.BoolField(default=False)
    seasonal_pattern = fields.DictField(default=dict)
    is_cyclical = fields.BoolField(default=False)
    cyclical_period = fields.IntField(allow_none=True)  # Period in hours

    # Trend predictions
    predicted_next_peak = fields.DateTimeField(allow_none=True)
    predicted_trend_direction = fields.StrField(allow_none=True)
    confidence_score = fields.FloatField(default=0.0)  # 0-1 confidence in prediction

    # Trend context
    trend_triggers = fields.ListField(
        fields.StrField(), default=list
    )  # What caused the trend
    trend_influencers = fields.ListField(
        fields.ObjectIdField(), default=list
    )  # Users who influenced trend
    trend_hashtags = fields.ListField(fields.StrField(), default=list)
    trend_topics = fields.ListField(fields.StrField(), default=list)

    # Geographic trends
    geographic_trends = fields.DictField(default=dict)  # {country: trend_data}
    top_trending_countries = fields.ListField(fields.StrField(), default=list)

    # Device/platform trends
    device_trends = fields.DictField(default=dict)
    platform_trends = fields.DictField(default=dict)

    # User behavior trends
    user_engagement_trend = fields.ListField(fields.DictField(), default=list)
    new_user_trend = fields.ListField(fields.DictField(), default=list)
    returning_user_trend = fields.ListField(fields.DictField(), default=list)

    # Content trends
    content_sentiment_trend = fields.ListField(fields.DictField(), default=list)
    content_category_trends = fields.DictField(default=dict)

    # Network effects
    network_growth_trend = fields.ListField(fields.DictField(), default=list)
    influence_spread_trend = fields.ListField(fields.DictField(), default=list)

    # Trend alerts
    is_alert_triggered = fields.BoolField(default=False)
    alert_threshold = fields.FloatField(default=0.0)
    alert_type = fields.StrField(allow_none=True)  # "spike", "drop", "anomaly"
    alert_severity = fields.StrField(
        allow_none=True
    )  # "low", "medium", "high", "critical"

    # Trend metadata
    is_processed = fields.BoolField(default=False)
    processing_status = fields.StrField(
        default="pending"
    )  # "pending", "processing", "completed", "failed"
    processing_notes = fields.StrField(allow_none=True)
    last_updated = fields.DateTimeField(default=get_current_utc_datetime)

    # Trend context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)

    class Meta:
        collection_name = "reaction_trends"
        indexes = [
            ("target_type", "target_id", "trend_type"),
            "target_type",
            "target_id",
            "trend_type",
            "trend_direction",
            "period_start",
            "period_end",
            "is_alert_triggered",
            "is_processed",
            "processing_status",
            "last_updated",
            "created_at",
        ]

    def is_rising(self) -> bool:
        """Check if trend is rising"""
        return self.trend_direction == "up"

    def is_falling(self) -> bool:
        """Check if trend is falling"""
        return self.trend_direction == "down"

    def is_stable(self) -> bool:
        """Check if trend is stable"""
        return self.trend_direction == "stable"

    def is_volatile(self) -> bool:
        """Check if trend is volatile"""
        return self.trend_direction == "volatile"

    def is_processing(self) -> bool:
        """Check if trend is processing"""
        return self.processing_status == "processing"

    def is_completed(self) -> bool:
        """Check if trend is completed"""
        return self.processing_status == "completed"

    def is_failed(self) -> bool:
        """Check if trend is failed"""
        return self.processing_status == "failed"

    def mark_processing(self):
        """Mark trend as processing"""
        self.processing_status = "processing"
        self.is_processed = False

    def mark_completed(self, notes: str | None = None):
        """Mark trend as completed"""
        self.processing_status = "completed"
        self.is_processed = True
        self.last_updated = get_current_utc_datetime()
        if notes:
            self.processing_notes = notes

    def mark_failed(self, notes: str | None = None):
        """Mark trend as failed"""
        self.processing_status = "failed"
        self.is_processed = False
        if notes:
            self.processing_notes = notes

    def set_trend_metrics(self, score: float, direction: str, magnitude: float):
        """Set trend metrics"""
        self.trend_score = score
        self.trend_direction = direction
        self.trend_magnitude = magnitude

    def set_trend_analysis(
        self, velocity: float, acceleration: float, volatility: float
    ):
        """Set trend analysis"""
        self.trend_velocity = velocity
        self.trend_acceleration = acceleration
        self.trend_volatility = volatility

    def set_peak_analysis(self, peak_time: datetime, peak_count: int, peak_type: str):
        """Set peak analysis"""
        self.peak_reaction_time = peak_time
        self.peak_reaction_count = peak_count
        self.peak_reaction_type = peak_type

    def set_seasonal_pattern(self, is_seasonal: bool, pattern: dict[str, Any]):
        """Set seasonal pattern"""
        self.is_seasonal = is_seasonal
        self.seasonal_pattern = pattern

    def set_cyclical_pattern(self, is_cyclical: bool, period: int):
        """Set cyclical pattern"""
        self.is_cyclical = is_cyclical
        self.cyclical_period = period

    def set_trend_prediction(
        self, next_peak: datetime, direction: str, confidence: float
    ):
        """Set trend prediction"""
        self.predicted_next_peak = next_peak
        self.predicted_trend_direction = direction
        self.confidence_score = confidence

    def add_trend_trigger(self, trigger: str):
        """Add trend trigger"""
        if trigger not in self.trend_triggers:
            self.trend_triggers.append(trigger)

    def add_trend_influencer(self, user_id: str):
        """Add trend influencer"""
        if user_id not in self.trend_influencers:
            self.trend_influencers.append(user_id)

    def add_trend_hashtag(self, hashtag: str):
        """Add trend hashtag"""
        if hashtag not in self.trend_hashtags:
            self.trend_hashtags.append(hashtag)

    def add_trend_topic(self, topic: str):
        """Add trend topic"""
        if topic not in self.trend_topics:
            self.trend_topics.append(topic)

    def add_geographic_trend(self, country: str, trend_data: dict[str, Any]):
        """Add geographic trend"""
        if not self.geographic_trends:
            self.geographic_trends = {}
        self.geographic_trends[country] = trend_data

    def add_device_trend(self, device_type: str, trend_data: dict[str, Any]):
        """Add device trend"""
        if not self.device_trends:
            self.device_trends = {}
        self.device_trends[device_type] = trend_data

    def add_platform_trend(self, platform: str, trend_data: dict[str, Any]):
        """Add platform trend"""
        if not self.platform_trends:
            self.platform_trends = {}
        self.platform_trends[platform] = trend_data

    def add_reaction_type_trend(self, reaction_type: str, trend_data: dict[str, Any]):
        """Add reaction type trend"""
        if not self.reaction_type_trends:
            self.reaction_type_trends = {}
        self.reaction_type_trends[reaction_type] = trend_data

    def add_total_reactions_trend(self, timestamp: datetime, count: int):
        """Add total reactions trend data point"""
        trend_point = {'timestamp': timestamp.isoformat(), 'count': count}
        self.total_reactions_trend.append(trend_point)

    def add_user_engagement_trend(self, timestamp: datetime, engagement: float):
        """Add user engagement trend data point"""
        trend_point = {'timestamp': timestamp.isoformat(), 'engagement': engagement}
        self.user_engagement_trend.append(trend_point)

    def add_content_sentiment_trend(self, timestamp: datetime, sentiment: float):
        """Add content sentiment trend data point"""
        trend_point = {'timestamp': timestamp.isoformat(), 'sentiment': sentiment}
        self.content_sentiment_trend.append(trend_point)

    def add_network_growth_trend(self, timestamp: datetime, growth: float):
        """Add network growth trend data point"""
        trend_point = {'timestamp': timestamp.isoformat(), 'growth': growth}
        self.network_growth_trend.append(trend_point)

    def trigger_alert(self, alert_type: str, severity: str, threshold: float):
        """Trigger trend alert"""
        self.is_alert_triggered = True
        self.alert_type = alert_type
        self.alert_severity = severity
        self.alert_threshold = threshold

    def clear_alert(self):
        """Clear trend alert"""
        self.is_alert_triggered = False
        self.alert_type = None
        self.alert_severity = None
        self.alert_threshold = 0.0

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

    def get_trend_strength(self) -> str:
        """Get trend strength description"""
        if self.trend_magnitude < TREND_STRENGTH_WEAK:
            return "weak"
        elif self.trend_magnitude < TREND_STRENGTH_MODERATE:
            return "moderate"
        elif self.trend_magnitude < TREND_STRENGTH_STRONG:
            return "strong"
        else:
            return "very_strong"

    def get_trend_volatility_level(self) -> str:
        """Get trend volatility level"""
        if self.trend_volatility < VOLATILITY_LOW:
            return "low"
        elif self.trend_volatility < VOLATILITY_MEDIUM:
            return "medium"
        elif self.trend_volatility < VOLATILITY_HIGH:
            return "high"
        else:
            return "very_high"

    def get_confidence_level(self) -> str:
        """Get confidence level"""
        if self.confidence_score < CONFIDENCE_LOW:
            return "low"
        elif self.confidence_score < CONFIDENCE_MEDIUM:
            return "medium"
        elif self.confidence_score < CONFIDENCE_HIGH:
            return "high"
        else:
            return "very_high"

    def get_alert_severity_level(self) -> str:
        """Get alert severity level"""
        if self.alert_severity == "low":
            return 1
        elif self.alert_severity == "medium":
            return 2
        elif self.alert_severity == "high":
            return 3
        elif self.alert_severity == "critical":
            return 4
        else:
            return 0

    def to_dict(self) -> dict[str, Any]:
        """Convert trend to dictionary"""
        return {
            'id': str(self.id),
            'target_type': self.target_type,
            'target_id': str(self.target_id),
            'trend_type': self.trend_type,
            'period_start': self.period_start.isoformat(),
            'period_end': self.period_end.isoformat(),
            'trend_score': self.trend_score,
            'trend_direction': self.trend_direction,
            'trend_magnitude': self.trend_magnitude,
            'reaction_type_trends': self.reaction_type_trends,
            'total_reactions_trend': self.total_reactions_trend,
            'trend_velocity': self.trend_velocity,
            'trend_acceleration': self.trend_acceleration,
            'trend_volatility': self.trend_volatility,
            'peak_reaction_time': (
                self.peak_reaction_time.isoformat() if self.peak_reaction_time else None
            ),
            'peak_reaction_count': self.peak_reaction_count,
            'peak_reaction_type': self.peak_reaction_type,
            'is_seasonal': self.is_seasonal,
            'seasonal_pattern': self.seasonal_pattern,
            'is_cyclical': self.is_cyclical,
            'cyclical_period': self.cyclical_period,
            'predicted_next_peak': (
                self.predicted_next_peak.isoformat()
                if self.predicted_next_peak
                else None
            ),
            'predicted_trend_direction': self.predicted_trend_direction,
            'confidence_score': self.confidence_score,
            'trend_triggers': self.trend_triggers,
            'trend_influencers': [
                str(influencer) for influencer in self.trend_influencers
            ],
            'trend_hashtags': self.trend_hashtags,
            'trend_topics': self.trend_topics,
            'geographic_trends': self.geographic_trends,
            'top_trending_countries': self.top_trending_countries,
            'device_trends': self.device_trends,
            'platform_trends': self.platform_trends,
            'user_engagement_trend': self.user_engagement_trend,
            'new_user_trend': self.new_user_trend,
            'returning_user_trend': self.returning_user_trend,
            'content_sentiment_trend': self.content_sentiment_trend,
            'content_category_trends': self.content_category_trends,
            'network_growth_trend': self.network_growth_trend,
            'influence_spread_trend': self.influence_spread_trend,
            'is_alert_triggered': self.is_alert_triggered,
            'alert_threshold': self.alert_threshold,
            'alert_type': self.alert_type,
            'alert_severity': self.alert_severity,
            'is_processed': self.is_processed,
            'processing_status': self.processing_status,
            'processing_notes': self.processing_notes,
            'last_updated': self.last_updated.isoformat(),
            'context': self.context,
            'source': self.source,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_target(
        cls, target_type: str, target_id: str, trend_type: str | None = None
    ):
        """Find trends by target"""
        query = {'target_type': target_type, 'target_id': target_id}
        if trend_type:
            query['trend_type'] = trend_type
        return cls.find(query)

    @classmethod
    async def find_by_period(
        cls,
        period_start: datetime,
        period_end: datetime,
        trend_type: str | None = None,
    ):
        """Find trends by period"""
        query = {
            'period_start': {'$gte': period_start},
            'period_end': {'$lte': period_end},
        }
        if trend_type:
            query['trend_type'] = trend_type
        return cls.find(query)

    @classmethod
    async def find_rising_trends(cls, limit: int = 50):
        """Find rising trends"""
        return (
            cls.find({'trend_direction': 'up'})
            .sort([('trend_magnitude', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_falling_trends(cls, limit: int = 50):
        """Find falling trends"""
        return (
            cls.find({'trend_direction': 'down'})
            .sort([('trend_magnitude', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_volatile_trends(cls, limit: int = 50):
        """Find volatile trends"""
        return (
            cls.find({'trend_direction': 'volatile'})
            .sort([('trend_volatility', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_alerted_trends(cls, limit: int = 50):
        """Find alerted trends"""
        return (
            cls.find({'is_alert_triggered': True})
            .sort([('alert_severity', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_seasonal_trends(cls, limit: int = 50):
        """Find seasonal trends"""
        return cls.find({'is_seasonal': True}).limit(limit)

    @classmethod
    async def find_cyclical_trends(cls, limit: int = 50):
        """Find cyclical trends"""
        return cls.find({'is_cyclical': True}).limit(limit)

    @classmethod
    async def find_high_confidence_trends(
        cls, min_confidence: float = 0.8, limit: int = 50
    ):
        """Find high confidence trends"""
        return (
            cls.find({'confidence_score': {'$gte': min_confidence}})
            .sort([('confidence_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def get_trend_summary(
        cls, target_type: str, target_id: str, trend_type: str
    ) -> dict[str, Any]:
        """Get trend summary"""
        trends = await cls.find_by_target(target_type, target_id, trend_type).to_list(
            None
        )

        if not trends:
            return {}

        avg_score = sum(t.trend_score for t in trends) / len(trends)
        avg_magnitude = sum(t.trend_magnitude for t in trends) / len(trends)
        avg_volatility = sum(t.trend_volatility for t in trends) / len(trends)

        return {
            'average_score': avg_score,
            'average_magnitude': avg_magnitude,
            'average_volatility': avg_volatility,
            'trend_count': len(trends),
        }

    @classmethod
    async def cleanup_old_trends(cls, days: int = 365):
        """Clean up old trends"""
        cutoff_date = get_current_utc_datetime() - timedelta(days=days)

        old_trends = await cls.find(
            {'period_end': {'$lte': cutoff_date}, 'processing_status': 'completed'}
        ).to_list(None)

        for trend in old_trends:
            await trend.delete()

        return len(old_trends)
