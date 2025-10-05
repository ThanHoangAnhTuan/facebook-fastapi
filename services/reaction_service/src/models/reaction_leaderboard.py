"""
Reaction leaderboard model for reaction service
"""

from datetime import datetime, timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class LeaderboardType(str, Enum):
    """Leaderboard types"""

    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"
    ALL_TIME = "all_time"
    REAL_TIME = "real_time"
    CUSTOM = "custom"


class ReactionLeaderboard(BaseDocument):
    """
    Reaction leaderboard model for tracking top performers and rankings
    """

    # Basic information
    leaderboard_type = fields.StrField(required=True)
    period_start = fields.DateTimeField(required=True)
    period_end = fields.DateTimeField(required=True)

    # Leaderboard categories
    category = fields.StrField(
        required=True
    )  # "users", "posts", "comments", "topics", "hashtags"
    subcategory = fields.StrField(
        allow_none=True
    )  # "reactions", "engagement", "viral", "trending"

    # Leaderboard entries
    entries = fields.ListField(
        fields.DictField(), default=list
    )  # List of leaderboard entries
    total_entries = fields.IntField(default=0)

    # Leaderboard metrics
    total_reactions = fields.IntField(default=0)
    total_users = fields.IntField(default=0)
    average_reactions_per_user = fields.FloatField(default=0.0)

    # Top performers
    top_user = fields.ObjectIdField(allow_none=True)
    top_user_reactions = fields.IntField(default=0)
    top_post = fields.ObjectIdField(allow_none=True)
    top_post_reactions = fields.IntField(default=0)
    top_comment = fields.ObjectIdField(allow_none=True)
    top_comment_reactions = fields.IntField(default=0)

    # Reaction type breakdown
    reaction_type_leaderboards = fields.DictField(
        default=dict
    )  # {reaction_type: leaderboard}
    most_popular_reaction_type = fields.StrField(allow_none=True)

    # Geographic leaderboard
    geographic_leaderboard = fields.DictField(default=dict)  # {country: data}
    top_country = fields.StrField(allow_none=True)
    top_country_reactions = fields.IntField(default=0)

    # Device/platform leaderboard
    device_leaderboard = fields.DictField(default=dict)
    platform_leaderboard = fields.DictField(default=dict)

    # Time-based metrics
    peak_activity_time = fields.DateTimeField(allow_none=True)
    peak_activity_reactions = fields.IntField(default=0)
    activity_distribution = fields.DictField(default=dict)  # Hourly distribution

    # Engagement metrics
    engagement_leaderboard = fields.ListField(fields.DictField(), default=list)
    viral_leaderboard = fields.ListField(fields.DictField(), default=list)
    trending_leaderboard = fields.ListField(fields.DictField(), default=list)

    # User behavior
    new_user_leaderboard = fields.ListField(fields.DictField(), default=list)
    returning_user_leaderboard = fields.ListField(fields.DictField(), default=list)
    anonymous_user_leaderboard = fields.ListField(fields.DictField(), default=list)

    # Content analysis
    content_sentiment_leaderboard = fields.DictField(default=dict)
    content_category_leaderboard = fields.DictField(default=dict)
    trending_topics_leaderboard = fields.ListField(fields.DictField(), default=list)

    # Network effects
    network_influence_leaderboard = fields.ListField(fields.DictField(), default=list)
    network_reach_leaderboard = fields.ListField(fields.DictField(), default=list)

    # Quality metrics
    quality_leaderboard = fields.ListField(fields.DictField(), default=list)
    spam_leaderboard = fields.ListField(fields.DictField(), default=list)
    moderated_leaderboard = fields.ListField(fields.DictField(), default=list)

    # Leaderboard metadata
    is_processed = fields.BoolField(default=False)
    processing_status = fields.StrField(
        default="pending"
    )  # "pending", "processing", "completed", "failed"
    processing_notes = fields.StrField(allow_none=True)
    last_updated = fields.DateTimeField(default=get_current_utc_datetime)

    # Leaderboard context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)

    class Meta:
        collection_name = "reaction_leaderboards"
        indexes = [
            ("leaderboard_type", "category", "subcategory"),
            "leaderboard_type",
            "category",
            "subcategory",
            "period_start",
            "period_end",
            "is_processed",
            "processing_status",
            "last_updated",
            "created_at",
        ]

    def is_daily(self) -> bool:
        """Check if leaderboard is daily"""
        return self.leaderboard_type == LeaderboardType.DAILY

    def is_weekly(self) -> bool:
        """Check if leaderboard is weekly"""
        return self.leaderboard_type == LeaderboardType.WEEKLY

    def is_monthly(self) -> bool:
        """Check if leaderboard is monthly"""
        return self.leaderboard_type == LeaderboardType.MONTHLY

    def is_yearly(self) -> bool:
        """Check if leaderboard is yearly"""
        return self.leaderboard_type == LeaderboardType.YEARLY

    def is_all_time(self) -> bool:
        """Check if leaderboard is all-time"""
        return self.leaderboard_type == LeaderboardType.ALL_TIME

    def is_real_time(self) -> bool:
        """Check if leaderboard is real-time"""
        return self.leaderboard_type == LeaderboardType.REAL_TIME

    def is_custom(self) -> bool:
        """Check if leaderboard is custom period"""
        return self.leaderboard_type == LeaderboardType.CUSTOM

    def is_processing(self) -> bool:
        """Check if leaderboard is processing"""
        return self.processing_status == "processing"

    def is_completed(self) -> bool:
        """Check if leaderboard is completed"""
        return self.processing_status == "completed"

    def is_failed(self) -> bool:
        """Check if leaderboard is failed"""
        return self.processing_status == "failed"

    def mark_processing(self):
        """Mark leaderboard as processing"""
        self.processing_status = "processing"
        self.is_processed = False

    def mark_completed(self, notes: str | None = None):
        """Mark leaderboard as completed"""
        self.processing_status = "completed"
        self.is_processed = True
        self.last_updated = get_current_utc_datetime()
        if notes:
            self.processing_notes = notes

    def mark_failed(self, notes: str | None = None):
        """Mark leaderboard as failed"""
        self.processing_status = "failed"
        self.is_processed = False
        if notes:
            self.processing_notes = notes

    def add_entry(self, entry: dict[str, Any]):
        """Add leaderboard entry"""
        self.entries.append(entry)
        self.total_entries += 1

    def remove_entry(self, entry_id: str):
        """Remove leaderboard entry"""
        self.entries = [entry for entry in self.entries if entry.get('id') != entry_id]
        self.total_entries = len(self.entries)

    def update_entry(self, entry_id: str, updated_entry: dict[str, Any]):
        """Update leaderboard entry"""
        for i, entry in enumerate(self.entries):
            if entry.get('id') == entry_id:
                self.entries[i] = updated_entry
                break

    def get_entry(self, entry_id: str) -> dict[str, Any] | None:
        """Get leaderboard entry"""
        for entry in self.entries:
            if entry.get('id') == entry_id:
                return entry
        return None

    def get_top_entries(self, limit: int = 10) -> list[dict[str, Any]]:
        """Get top entries"""
        return self.entries[:limit]

    def get_entry_rank(self, entry_id: str) -> int | None:
        """Get entry rank"""
        for i, entry in enumerate(self.entries):
            if entry.get('id') == entry_id:
                return i + 1
        return None

    def set_top_performers(
        self,
        top_user: str,
        top_user_reactions: int,
        top_post: str,
        top_post_reactions: int,
        top_comment: str,
        top_comment_reactions: int,
    ):
        """Set top performers"""
        self.top_user = top_user
        self.top_user_reactions = top_user_reactions
        self.top_post = top_post
        self.top_post_reactions = top_post_reactions
        self.top_comment = top_comment
        self.top_comment_reactions = top_comment_reactions

    def add_reaction_type_leaderboard(
        self, reaction_type: str, leaderboard: list[dict[str, Any]]
    ):
        """Add reaction type leaderboard"""
        if not self.reaction_type_leaderboards:
            self.reaction_type_leaderboards = {}
        self.reaction_type_leaderboards[reaction_type] = leaderboard

    def get_reaction_type_leaderboard(self, reaction_type: str) -> list[dict[str, Any]]:
        """Get reaction type leaderboard"""
        if not self.reaction_type_leaderboards:
            return []
        return self.reaction_type_leaderboards.get(reaction_type, [])

    def set_geographic_leaderboard(self, country: str, data: dict[str, Any]):
        """Set geographic leaderboard"""
        if not self.geographic_leaderboard:
            self.geographic_leaderboard = {}
        self.geographic_leaderboard[country] = data

    def get_geographic_leaderboard(self, country: str) -> dict[str, Any]:
        """Get geographic leaderboard"""
        if not self.geographic_leaderboard:
            return {}
        return self.geographic_leaderboard.get(country, {})

    def set_device_leaderboard(self, device_type: str, data: dict[str, Any]):
        """Set device leaderboard"""
        if not self.device_leaderboard:
            self.device_leaderboard = {}
        self.device_leaderboard[device_type] = data

    def set_platform_leaderboard(self, platform: str, data: dict[str, Any]):
        """Set platform leaderboard"""
        if not self.platform_leaderboard:
            self.platform_leaderboard = {}
        self.platform_leaderboard[platform] = data

    def set_peak_activity(self, peak_time: datetime, peak_reactions: int):
        """Set peak activity"""
        self.peak_activity_time = peak_time
        self.peak_activity_reactions = peak_reactions

    def add_activity_distribution(self, hour: int, reactions: int):
        """Add activity distribution"""
        if not self.activity_distribution:
            self.activity_distribution = {}
        self.activity_distribution[str(hour)] = reactions

    def add_engagement_leaderboard(self, entry: dict[str, Any]):
        """Add engagement leaderboard entry"""
        self.engagement_leaderboard.append(entry)

    def add_viral_leaderboard(self, entry: dict[str, Any]):
        """Add viral leaderboard entry"""
        self.viral_leaderboard.append(entry)

    def add_trending_leaderboard(self, entry: dict[str, Any]):
        """Add trending leaderboard entry"""
        self.trending_leaderboard.append(entry)

    def add_new_user_leaderboard(self, entry: dict[str, Any]):
        """Add new user leaderboard entry"""
        self.new_user_leaderboard.append(entry)

    def add_returning_user_leaderboard(self, entry: dict[str, Any]):
        """Add returning user leaderboard entry"""
        self.returning_user_leaderboard.append(entry)

    def add_anonymous_user_leaderboard(self, entry: dict[str, Any]):
        """Add anonymous user leaderboard entry"""
        self.anonymous_user_leaderboard.append(entry)

    def add_content_sentiment_leaderboard(self, sentiment: str, data: dict[str, Any]):
        """Add content sentiment leaderboard"""
        if not self.content_sentiment_leaderboard:
            self.content_sentiment_leaderboard = {}
        self.content_sentiment_leaderboard[sentiment] = data

    def add_content_category_leaderboard(self, category: str, data: dict[str, Any]):
        """Add content category leaderboard"""
        if not self.content_category_leaderboard:
            self.content_category_leaderboard = {}
        self.content_category_leaderboard[category] = data

    def add_trending_topics_leaderboard(self, entry: dict[str, Any]):
        """Add trending topics leaderboard entry"""
        self.trending_topics_leaderboard.append(entry)

    def add_network_influence_leaderboard(self, entry: dict[str, Any]):
        """Add network influence leaderboard entry"""
        self.network_influence_leaderboard.append(entry)

    def add_network_reach_leaderboard(self, entry: dict[str, Any]):
        """Add network reach leaderboard entry"""
        self.network_reach_leaderboard.append(entry)

    def add_quality_leaderboard(self, entry: dict[str, Any]):
        """Add quality leaderboard entry"""
        self.quality_leaderboard.append(entry)

    def add_spam_leaderboard(self, entry: dict[str, Any]):
        """Add spam leaderboard entry"""
        self.spam_leaderboard.append(entry)

    def add_moderated_leaderboard(self, entry: dict[str, Any]):
        """Add moderated leaderboard entry"""
        self.moderated_leaderboard.append(entry)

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

    def get_average_reactions_per_user(self) -> float:
        """Get average reactions per user"""
        if self.total_users == 0:
            return 0.0
        return self.total_reactions / self.total_users

    def get_top_reaction_type(self) -> str | None:
        """Get top reaction type"""
        if not self.reaction_type_leaderboards:
            return None

        max_reactions = 0
        top_type = None

        for reaction_type, leaderboard in self.reaction_type_leaderboards.items():
            total_reactions = sum(entry.get('reactions', 0) for entry in leaderboard)
            if total_reactions > max_reactions:
                max_reactions = total_reactions
                top_type = reaction_type

        return top_type

    def get_top_country(self) -> str | None:
        """Get top country"""
        if not self.geographic_leaderboard:
            return None

        max_reactions = 0
        top_country = None

        for country, data in self.geographic_leaderboard.items():
            reactions = data.get('reactions', 0)
            if reactions > max_reactions:
                max_reactions = reactions
                top_country = country

        return top_country

    def get_peak_hour(self) -> int | None:
        """Get peak activity hour"""
        if not self.activity_distribution:
            return None

        max_reactions = 0
        peak_hour = None

        for hour_str, reactions in self.activity_distribution.items():
            if reactions > max_reactions:
                max_reactions = reactions
                peak_hour = int(hour_str)

        return peak_hour

    def to_dict(self) -> dict[str, Any]:
        """Convert leaderboard to dictionary"""
        return {
            'id': str(self.id),
            'leaderboard_type': self.leaderboard_type,
            'period_start': self.period_start.isoformat(),
            'period_end': self.period_end.isoformat(),
            'category': self.category,
            'subcategory': self.subcategory,
            'entries': self.entries,
            'total_entries': self.total_entries,
            'total_reactions': self.total_reactions,
            'total_users': self.total_users,
            'average_reactions_per_user': self.average_reactions_per_user,
            'top_user': str(self.top_user) if self.top_user else None,
            'top_user_reactions': self.top_user_reactions,
            'top_post': str(self.top_post) if self.top_post else None,
            'top_post_reactions': self.top_post_reactions,
            'top_comment': str(self.top_comment) if self.top_comment else None,
            'top_comment_reactions': self.top_comment_reactions,
            'reaction_type_leaderboards': self.reaction_type_leaderboards,
            'most_popular_reaction_type': self.most_popular_reaction_type,
            'geographic_leaderboard': self.geographic_leaderboard,
            'top_country': self.top_country,
            'top_country_reactions': self.top_country_reactions,
            'device_leaderboard': self.device_leaderboard,
            'platform_leaderboard': self.platform_leaderboard,
            'peak_activity_time': (
                self.peak_activity_time.isoformat() if self.peak_activity_time else None
            ),
            'peak_activity_reactions': self.peak_activity_reactions,
            'activity_distribution': self.activity_distribution,
            'engagement_leaderboard': self.engagement_leaderboard,
            'viral_leaderboard': self.viral_leaderboard,
            'trending_leaderboard': self.trending_leaderboard,
            'new_user_leaderboard': self.new_user_leaderboard,
            'returning_user_leaderboard': self.returning_user_leaderboard,
            'anonymous_user_leaderboard': self.anonymous_user_leaderboard,
            'content_sentiment_leaderboard': self.content_sentiment_leaderboard,
            'content_category_leaderboard': self.content_category_leaderboard,
            'trending_topics_leaderboard': self.trending_topics_leaderboard,
            'network_influence_leaderboard': self.network_influence_leaderboard,
            'network_reach_leaderboard': self.network_reach_leaderboard,
            'quality_leaderboard': self.quality_leaderboard,
            'spam_leaderboard': self.spam_leaderboard,
            'moderated_leaderboard': self.moderated_leaderboard,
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
    async def find_by_type(
        cls, leaderboard_type: str, category: str, subcategory: str | None = None
    ):
        """Find leaderboards by type"""
        query = {'leaderboard_type': leaderboard_type, 'category': category}
        if subcategory:
            query['subcategory'] = subcategory
        return cls.find(query)

    @classmethod
    async def find_by_period(
        cls,
        period_start: datetime,
        period_end: datetime,
        leaderboard_type: str | None = None,
    ):
        """Find leaderboards by period"""
        query = {
            'period_start': {'$gte': period_start},
            'period_end': {'$lte': period_end},
        }
        if leaderboard_type:
            query['leaderboard_type'] = leaderboard_type
        return cls.find(query)

    @classmethod
    async def find_pending_leaderboards(cls, limit: int = 100):
        """Find pending leaderboards"""
        return cls.find({'processing_status': 'pending'}).limit(limit)

    @classmethod
    async def find_top_leaderboards(cls, category: str, limit: int = 10):
        """Find top leaderboards by category"""
        return (
            cls.find({'category': category, 'processing_status': 'completed'})
            .sort([('total_reactions', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_user_leaderboards(cls, user_id: str, limit: int = 20):
        """Find user leaderboards"""
        return (
            cls.find({'category': 'users', 'processing_status': 'completed'})
            .sort([('period_end', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_content_leaderboards(cls, content_type: str, limit: int = 20):
        """Find content leaderboards"""
        return (
            cls.find({'category': content_type, 'processing_status': 'completed'})
            .sort([('period_end', -1)])
            .limit(limit)
        )

    @classmethod
    async def get_leaderboard_summary(
        cls, leaderboard_type: str, category: str
    ) -> dict[str, Any]:
        """Get leaderboard summary"""
        leaderboards = await cls.find_by_type(leaderboard_type, category).to_list(None)

        if not leaderboards:
            return {}

        total_reactions = sum(lb.total_reactions for lb in leaderboards)
        total_users = sum(lb.total_users for lb in leaderboards)
        avg_reactions_per_user = sum(
            lb.average_reactions_per_user for lb in leaderboards
        ) / len(leaderboards)

        return {
            'total_reactions': total_reactions,
            'total_users': total_users,
            'average_reactions_per_user': avg_reactions_per_user,
            'leaderboard_count': len(leaderboards),
        }

    @classmethod
    async def cleanup_old_leaderboards(cls, days: int = 365):
        """Clean up old leaderboards"""
        cutoff_date = get_current_utc_datetime() - timedelta(days=days)

        old_leaderboards = await cls.find(
            {'period_end': {'$lte': cutoff_date}, 'processing_status': 'completed'}
        ).to_list(None)

        for leaderboard in old_leaderboards:
            await leaderboard.delete()

        return len(old_leaderboards)
