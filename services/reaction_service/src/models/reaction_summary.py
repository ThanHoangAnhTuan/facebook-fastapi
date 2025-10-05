"""
Reaction summary model for reaction service
"""

from datetime import datetime, timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class SummaryType(str, Enum):
    """Summary types"""

    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"
    REAL_TIME = "real_time"
    CUSTOM = "custom"


class ReactionSummary(BaseDocument):
    """
    Reaction summary model for aggregated reaction data
    """

    # Basic information
    target_type = fields.StrField(
        required=True
    )  # "post", "comment", "reply", "user", "page"
    target_id = fields.ObjectIdField(required=True)

    # Summary period
    summary_type = fields.StrField(required=True)
    period_start = fields.DateTimeField(required=True)
    period_end = fields.DateTimeField(required=True)

    # Reaction counts by type
    like_count = fields.IntField(default=0)
    love_count = fields.IntField(default=0)
    laugh_count = fields.IntField(default=0)
    wow_count = fields.IntField(default=0)
    sad_count = fields.IntField(default=0)
    angry_count = fields.IntField(default=0)
    care_count = fields.IntField(default=0)
    haha_count = fields.IntField(default=0)
    thumbs_up_count = fields.IntField(default=0)
    thumbs_down_count = fields.IntField(default=0)
    heart_count = fields.IntField(default=0)
    fire_count = fields.IntField(default=0)
    clap_count = fields.IntField(default=0)
    party_count = fields.IntField(default=0)
    dislike_count = fields.IntField(default=0)
    confused_count = fields.IntField(default=0)
    celebrate_count = fields.IntField(default=0)
    support_count = fields.IntField(default=0)
    insightful_count = fields.IntField(default=0)
    funny_count = fields.IntField(default=0)

    # Total counts
    total_reactions = fields.IntField(default=0)
    unique_users = fields.IntField(default=0)
    anonymous_reactions = fields.IntField(default=0)

    # Reaction breakdown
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
    top_reactors = fields.ListField(fields.ObjectIdField(), default=list)

    # Time-based metrics
    peak_reaction_time = fields.DateTimeField(allow_none=True)
    reaction_velocity = fields.FloatField(default=0.0)  # Reactions per hour
    reaction_acceleration = fields.FloatField(default=0.0)  # Change in velocity

    # Geographic distribution
    top_countries = fields.ListField(fields.StrField(), default=list)
    country_distribution = fields.DictField(default=dict)

    # Device/platform distribution
    device_distribution = fields.DictField(default=dict)
    platform_distribution = fields.DictField(default=dict)

    # Content analysis
    content_sentiment = fields.FloatField(default=0.0)  # -1 to 1
    trending_topics = fields.ListField(fields.StrField(), default=list)
    content_categories = fields.ListField(fields.StrField(), default=list)

    # Quality metrics
    reaction_quality_score = fields.FloatField(default=0.0)
    spam_reactions = fields.IntField(default=0)
    moderated_reactions = fields.IntField(default=0)

    # Network effects
    network_reach = fields.IntField(default=0)
    network_depth = fields.IntField(default=0)
    influence_score = fields.FloatField(default=0.0)

    # Comparative metrics
    previous_period_growth = fields.FloatField(default=0.0)
    benchmark_comparison = fields.DictField(default=dict)

    # Summary metadata
    is_processed = fields.BoolField(default=False)
    processing_status = fields.StrField(
        default="pending"
    )  # "pending", "processing", "completed", "failed"
    processing_notes = fields.StrField(allow_none=True)
    last_updated = fields.DateTimeField(default=get_current_utc_datetime)

    # Summary context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)

    class Meta:
        collection_name = "reaction_summaries"
        indexes = [
            ("target_type", "target_id", "summary_type"),
            "target_type",
            "target_id",
            "summary_type",
            "period_start",
            "period_end",
            "is_processed",
            "processing_status",
            "last_updated",
            "created_at",
        ]

    def is_daily(self) -> bool:
        """Check if summary is daily"""
        return self.summary_type == SummaryType.DAILY

    def is_weekly(self) -> bool:
        """Check if summary is weekly"""
        return self.summary_type == SummaryType.WEEKLY

    def is_monthly(self) -> bool:
        """Check if summary is monthly"""
        return self.summary_type == SummaryType.MONTHLY

    def is_yearly(self) -> bool:
        """Check if summary is yearly"""
        return self.summary_type == SummaryType.YEARLY

    def is_real_time(self) -> bool:
        """Check if summary is real-time"""
        return self.summary_type == SummaryType.REAL_TIME

    def is_custom(self) -> bool:
        """Check if summary is custom period"""
        return self.summary_type == SummaryType.CUSTOM

    def is_processing(self) -> bool:
        """Check if summary is processing"""
        return self.processing_status == "processing"

    def is_completed(self) -> bool:
        """Check if summary is completed"""
        return self.processing_status == "completed"

    def is_failed(self) -> bool:
        """Check if summary is failed"""
        return self.processing_status == "failed"

    def mark_processing(self):
        """Mark summary as processing"""
        self.processing_status = "processing"
        self.is_processed = False

    def mark_completed(self, notes: str | None = None):
        """Mark summary as completed"""
        self.processing_status = "completed"
        self.is_processed = True
        self.last_updated = get_current_utc_datetime()
        if notes:
            self.processing_notes = notes

    def mark_failed(self, notes: str | None = None):
        """Mark summary as failed"""
        self.processing_status = "failed"
        self.is_processed = False
        if notes:
            self.processing_notes = notes

    def update_reaction_count(self, reaction_type: str, count: int):
        """Update reaction count by type"""
        reaction_fields = {
            "like": "like_count",
            "love": "love_count",
            "laugh": "laugh_count",
            "wow": "wow_count",
            "sad": "sad_count",
            "angry": "angry_count",
            "care": "care_count",
            "haha": "haha_count",
            "thumbs_up": "thumbs_up_count",
            "thumbs_down": "thumbs_down_count",
            "heart": "heart_count",
            "fire": "fire_count",
            "clap": "clap_count",
            "party": "party_count",
            "dislike": "dislike_count",
            "confused": "confused_count",
            "celebrate": "celebrate_count",
            "support": "support_count",
            "insightful": "insightful_count",
            "funny": "funny_count",
        }
        if field_name := reaction_fields.get(reaction_type):
            setattr(self, field_name, count)

    def get_reaction_count(self, reaction_type: str) -> int:
        """Get reaction count by type"""
        reaction_map = {
            "like": self.like_count,
            "love": self.love_count,
            "laugh": self.laugh_count,
            "wow": self.wow_count,
            "sad": self.sad_count,
            "angry": self.angry_count,
            "care": self.care_count,
            "haha": self.haha_count,
            "thumbs_up": self.thumbs_up_count,
            "thumbs_down": self.thumbs_down_count,
            "heart": self.heart_count,
            "fire": self.fire_count,
            "clap": self.clap_count,
            "party": self.party_count,
            "dislike": self.dislike_count,
            "confused": self.confused_count,
            "celebrate": self.celebrate_count,
            "support": self.support_count,
            "insightful": self.insightful_count,
            "funny": self.funny_count,
        }
        return reaction_map.get(reaction_type, 0)

    def calculate_total_reactions(self):
        """Calculate total reactions"""
        self.total_reactions = (
            self.like_count
            + self.love_count
            + self.laugh_count
            + self.wow_count
            + self.sad_count
            + self.angry_count
            + self.care_count
            + self.haha_count
            + self.thumbs_up_count
            + self.thumbs_down_count
            + self.heart_count
            + self.fire_count
            + self.clap_count
            + self.party_count
            + self.dislike_count
            + self.confused_count
            + self.celebrate_count
            + self.support_count
            + self.insightful_count
            + self.funny_count
        )

    def calculate_positive_reactions(self):
        """Calculate positive reactions"""
        self.positive_reactions = (
            self.like_count
            + self.love_count
            + self.laugh_count
            + self.wow_count
            + self.care_count
            + self.haha_count
            + self.thumbs_up_count
            + self.heart_count
            + self.fire_count
            + self.clap_count
            + self.party_count
            + self.celebrate_count
            + self.support_count
            + self.insightful_count
            + self.funny_count
        )

    def calculate_negative_reactions(self):
        """Calculate negative reactions"""
        self.negative_reactions = (
            self.sad_count
            + self.angry_count
            + self.thumbs_down_count
            + self.dislike_count
            + self.confused_count
        )

    def calculate_neutral_reactions(self):
        """Calculate neutral reactions"""
        self.neutral_reactions = (
            self.total_reactions - self.positive_reactions - self.negative_reactions
        )

    def set_engagement_metrics(
        self, engagement_rate: float, reaction_rate: float, viral_coefficient: float
    ):
        """Set engagement metrics"""
        self.engagement_rate = engagement_rate
        self.reaction_rate = reaction_rate
        self.viral_coefficient = viral_coefficient

    def set_user_behavior(
        self, new_reactors: int, returning_reactors: int, top_reactors: list[str]
    ):
        """Set user behavior data"""
        self.new_reactors = new_reactors
        self.returning_reactors = returning_reactors
        self.top_reactors = top_reactors

    def set_time_metrics(
        self, peak_time: datetime, velocity: float, acceleration: float
    ):
        """Set time-based metrics"""
        self.peak_reaction_time = peak_time
        self.reaction_velocity = velocity
        self.reaction_acceleration = acceleration

    def add_country_data(self, country: str, count: int):
        """Add country data"""
        if not self.country_distribution:
            self.country_distribution = {}
        self.country_distribution[country] = count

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

    def set_content_analysis(
        self, sentiment: float, topics: list[str], categories: list[str]
    ):
        """Set content analysis"""
        self.content_sentiment = sentiment
        self.trending_topics = topics
        self.content_categories = categories

    def set_quality_metrics(
        self, quality_score: float, spam_count: int, moderated_count: int
    ):
        """Set quality metrics"""
        self.reaction_quality_score = quality_score
        self.spam_reactions = spam_count
        self.moderated_reactions = moderated_count

    def set_network_metrics(self, reach: int, depth: int, influence: float):
        """Set network metrics"""
        self.network_reach = reach
        self.network_depth = depth
        self.influence_score = influence

    def set_comparative_metrics(self, growth: float, benchmark: dict[str, Any]):
        """Set comparative metrics"""
        self.previous_period_growth = growth
        self.benchmark_comparison = benchmark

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

    def get_top_reaction_type(self) -> str:
        """Get top reaction type"""
        reaction_counts = {
            "like": self.like_count,
            "love": self.love_count,
            "laugh": self.laugh_count,
            "wow": self.wow_count,
            "sad": self.sad_count,
            "angry": self.angry_count,
            "care": self.care_count,
            "haha": self.haha_count,
            "thumbs_up": self.thumbs_up_count,
            "thumbs_down": self.thumbs_down_count,
            "heart": self.heart_count,
            "fire": self.fire_count,
            "clap": self.clap_count,
            "party": self.party_count,
            "dislike": self.dislike_count,
            "confused": self.confused_count,
            "celebrate": self.celebrate_count,
            "support": self.support_count,
            "insightful": self.insightful_count,
            "funny": self.funny_count,
        }

        return max(reaction_counts, key=reaction_counts.get)

    def get_top_country(self) -> str | None:
        """Get top country"""
        if not self.country_distribution:
            return None
        return max(self.country_distribution, key=self.country_distribution.get)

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
        """Convert summary to dictionary"""
        return {
            'id': str(self.id),
            'target_type': self.target_type,
            'target_id': str(self.target_id),
            'summary_type': self.summary_type,
            'period_start': self.period_start.isoformat(),
            'period_end': self.period_end.isoformat(),
            'like_count': self.like_count,
            'love_count': self.love_count,
            'laugh_count': self.laugh_count,
            'wow_count': self.wow_count,
            'sad_count': self.sad_count,
            'angry_count': self.angry_count,
            'care_count': self.care_count,
            'haha_count': self.haha_count,
            'thumbs_up_count': self.thumbs_up_count,
            'thumbs_down_count': self.thumbs_down_count,
            'heart_count': self.heart_count,
            'fire_count': self.fire_count,
            'clap_count': self.clap_count,
            'party_count': self.party_count,
            'dislike_count': self.dislike_count,
            'confused_count': self.confused_count,
            'celebrate_count': self.celebrate_count,
            'support_count': self.support_count,
            'insightful_count': self.insightful_count,
            'funny_count': self.funny_count,
            'total_reactions': self.total_reactions,
            'unique_users': self.unique_users,
            'anonymous_reactions': self.anonymous_reactions,
            'positive_reactions': self.positive_reactions,
            'negative_reactions': self.negative_reactions,
            'neutral_reactions': self.neutral_reactions,
            'engagement_rate': self.engagement_rate,
            'reaction_rate': self.reaction_rate,
            'viral_coefficient': self.viral_coefficient,
            'new_reactors': self.new_reactors,
            'returning_reactors': self.returning_reactors,
            'top_reactors': [str(reactor) for reactor in self.top_reactors],
            'peak_reaction_time': (
                self.peak_reaction_time.isoformat() if self.peak_reaction_time else None
            ),
            'reaction_velocity': self.reaction_velocity,
            'reaction_acceleration': self.reaction_acceleration,
            'top_countries': self.top_countries,
            'country_distribution': self.country_distribution,
            'device_distribution': self.device_distribution,
            'platform_distribution': self.platform_distribution,
            'content_sentiment': self.content_sentiment,
            'trending_topics': self.trending_topics,
            'content_categories': self.content_categories,
            'reaction_quality_score': self.reaction_quality_score,
            'spam_reactions': self.spam_reactions,
            'moderated_reactions': self.moderated_reactions,
            'network_reach': self.network_reach,
            'network_depth': self.network_depth,
            'influence_score': self.influence_score,
            'previous_period_growth': self.previous_period_growth,
            'benchmark_comparison': self.benchmark_comparison,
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
        cls, target_type: str, target_id: str, summary_type: str | None = None
    ):
        """Find summaries by target"""
        query = {'target_type': target_type, 'target_id': target_id}
        if summary_type:
            query['summary_type'] = summary_type
        return cls.find(query)

    @classmethod
    async def find_by_period(
        cls,
        period_start: datetime,
        period_end: datetime,
        summary_type: str | None = None,
    ):
        """Find summaries by period"""
        query = {
            'period_start': {'$gte': period_start},
            'period_end': {'$lte': period_end},
        }
        if summary_type:
            query['summary_type'] = summary_type
        return cls.find(query)

    @classmethod
    async def find_pending_summaries(cls, limit: int = 100):
        """Find pending summaries"""
        return cls.find({'processing_status': 'pending'}).limit(limit)

    @classmethod
    async def find_high_engagement_summaries(
        cls, min_engagement: float = 0.1, limit: int = 50
    ):
        """Find high engagement summaries"""
        return (
            cls.find({'engagement_rate': {'$gte': min_engagement}})
            .sort([('engagement_rate', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_trending_summaries(
        cls, min_viral_coefficient: float = 1.0, limit: int = 50
    ):
        """Find trending summaries"""
        return (
            cls.find({'viral_coefficient': {'$gte': min_viral_coefficient}})
            .sort([('viral_coefficient', -1)])
            .limit(limit)
        )

    @classmethod
    async def get_summary_stats(
        cls, target_type: str, target_id: str, summary_type: str
    ) -> dict[str, Any]:
        """Get summary statistics"""
        summaries = await cls.find_by_target(
            target_type, target_id, summary_type
        ).to_list(None)

        if not summaries:
            return {}

        total_reactions = sum(s.total_reactions for s in summaries)
        total_users = sum(s.unique_users for s in summaries)
        avg_engagement = sum(s.engagement_rate for s in summaries) / len(summaries)

        return {
            'total_reactions': total_reactions,
            'total_users': total_users,
            'average_engagement': avg_engagement,
            'summary_count': len(summaries),
        }

    @classmethod
    async def cleanup_old_summaries(cls, days: int = 365):
        """Clean up old summaries"""
        cutoff_date = get_current_utc_datetime() - timedelta(days=days)

        old_summaries = await cls.find(
            {'period_end': {'$lte': cutoff_date}, 'processing_status': 'completed'}
        ).to_list(None)

        for summary in old_summaries:
            await summary.delete()

        return len(old_summaries)
