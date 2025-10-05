from datetime import datetime
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class CacheType(str, Enum):
    """Cache types"""

    FEED_ITEMS = "feed_items"
    USER_PREFERENCES = "user_preferences"
    ALGORITHM_RESULTS = "algorithm_results"
    TRENDING_DATA = "trending_data"
    RECOMMENDATIONS = "recommendations"
    PERSONALIZATION = "personalization"
    CONTENT_METADATA = "content_metadata"
    USER_PROFILES = "user_profiles"


class CacheStatus(str, Enum):
    """Cache status"""

    ACTIVE = "active"
    EXPIRED = "expired"
    INVALIDATED = "invalidated"
    PENDING = "pending"
    FAILED = "failed"


class CachePriority(str, Enum):
    """Cache priority"""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class FeedCache(BaseDocument):
    """
    Feed cache model for managing cached feed data and optimization
    """

    # Basic information
    cache_key = fields.StrField(
        required=True, unique=True, help_text="Unique cache key"
    )
    cache_type = fields.StrField(
        required=True, choices=CacheType, help_text="Type of cache"
    )
    status = fields.StrField(
        choices=CacheStatus, default=CacheStatus.ACTIVE, help_text="Cache status"
    )
    priority = fields.StrField(
        choices=CachePriority, default=CachePriority.NORMAL, help_text="Cache priority"
    )

    # Cache content
    cached_data = fields.DictField(default=dict, help_text="Cached data")
    data_size = fields.IntField(default=0, help_text="Data size in bytes")
    compression_enabled = fields.BoolField(
        default=False, help_text="Whether data is compressed"
    )
    compression_ratio = fields.FloatField(help_text="Compression ratio")

    # Cache metadata
    cache_metadata = fields.DictField(default=dict, help_text="Cache metadata")
    tags = fields.ListField(fields.StrField(), default=list, help_text="Cache tags")
    dependencies = fields.ListField(
        fields.StrField(), default=list, help_text="Cache dependencies"
    )

    # Entity references
    user_id = fields.ObjectIdField(help_text="User ID for user-specific cache")
    feed_id = fields.ObjectIdField(help_text="Feed ID for feed-specific cache")
    algorithm_id = fields.ObjectIdField(
        help_text="Algorithm ID for algorithm-specific cache"
    )

    # Timing information
    created_at = fields.DateTimeField(
        default=get_current_utc_datetime(), help_text="Cache creation timestamp"
    )
    expires_at = fields.DateTimeField(help_text="Cache expiration timestamp")
    last_accessed_at = fields.DateTimeField(help_text="Last access timestamp")
    last_updated_at = fields.DateTimeField(help_text="Last update timestamp")

    # Cache statistics
    hit_count = fields.IntField(default=0, help_text="Cache hit count")
    miss_count = fields.IntField(default=0, help_text="Cache miss count")
    access_count = fields.IntField(default=0, help_text="Total access count")
    update_count = fields.IntField(default=0, help_text="Update count")

    # Performance metrics
    average_access_time = fields.FloatField(help_text="Average access time in seconds")
    average_update_time = fields.FloatField(help_text="Average update time in seconds")
    hit_rate = fields.FloatField(default=0.0, help_text="Cache hit rate percentage")

    # Cache configuration
    ttl_seconds = fields.IntField(default=3600, help_text="Time to live in seconds")
    max_size_bytes = fields.IntField(help_text="Maximum cache size in bytes")
    auto_refresh_enabled = fields.BoolField(
        default=False, help_text="Whether auto-refresh is enabled"
    )
    refresh_interval = fields.IntField(help_text="Auto-refresh interval in seconds")

    # Cache invalidation
    invalidation_rules = fields.ListField(
        fields.DictField(), default=list, help_text="Invalidation rules"
    )
    invalidation_triggers = fields.ListField(
        fields.StrField(), default=list, help_text="Invalidation triggers"
    )
    last_invalidated_at = fields.DateTimeField(help_text="Last invalidation timestamp")
    invalidation_reason = fields.StrField(help_text="Invalidation reason")

    # Cache warming
    warm_up_enabled = fields.BoolField(
        default=False, help_text="Whether cache warming is enabled"
    )
    warm_up_priority = fields.IntField(default=0, help_text="Warm-up priority")
    warm_up_schedule = fields.StrField(help_text="Warm-up schedule")
    last_warmed_at = fields.DateTimeField(help_text="Last warm-up timestamp")

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "feed_cache"
        indexes = [
            "cache_key",
            "cache_type",
            "status",
            "priority",
            "user_id",
            "feed_id",
            "algorithm_id",
            "created_at",
            "expires_at",
            "last_accessed_at",
            "last_updated_at",
            ("cache_type", "status"),
            ("user_id", "cache_type"),
            ("feed_id", "cache_type"),
            ("algorithm_id", "cache_type"),
            ("status", "expires_at"),
            ("priority", "created_at"),
        ]

    def is_expired(self) -> bool:
        """Check if cache has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def is_valid(self) -> bool:
        """Check if cache is valid"""
        return self.status == CacheStatus.ACTIVE and not self.is_expired()

    def is_invalidated(self) -> bool:
        """Check if cache is invalidated"""
        return self.status == CacheStatus.INVALIDATED

    def is_pending(self) -> bool:
        """Check if cache is pending"""
        return self.status == CacheStatus.PENDING

    def is_failed(self) -> bool:
        """Check if cache has failed"""
        return self.status == CacheStatus.FAILED

    def mark_as_expired(self):
        """Mark cache as expired"""
        self.status = CacheStatus.EXPIRED

    def mark_as_invalidated(self, reason: str | None = None):
        """Mark cache as invalidated"""
        self.status = CacheStatus.INVALIDATED
        self.last_invalidated_at = get_current_utc_datetime()
        if reason:
            self.invalidation_reason = reason

    def mark_as_pending(self):
        """Mark cache as pending"""
        self.status = CacheStatus.PENDING

    def mark_as_failed(self, reason: str | None = None):
        """Mark cache as failed"""
        self.status = CacheStatus.FAILED
        if reason:
            self.invalidation_reason = reason

    def activate(self):
        """Activate cache"""
        self.status = CacheStatus.ACTIVE

    def update_cache_data(
        self, data: dict[str, Any], metadata: dict[str, Any] | None = None
    ):
        """Update cached data"""
        self.cached_data = data
        self.data_size = len(str(data).encode('utf-8'))
        self.last_updated_at = get_current_utc_datetime()
        self.update_count += 1

        if metadata:
            self.cache_metadata.update(metadata)

    def get_cache_data(self) -> dict[str, Any] | None:
        """Get cached data"""
        if not self.is_valid():
            return None

        self.last_accessed_at = get_current_utc_datetime()
        self.access_count += 1
        self.hit_count += 1
        self.update_hit_rate()

        return self.cached_data

    def record_cache_miss(self):
        """Record cache miss"""
        self.miss_count += 1
        self.update_hit_rate()

    def update_hit_rate(self):
        """Update cache hit rate"""
        total_requests = self.hit_count + self.miss_count
        if total_requests > 0:
            self.hit_rate = (self.hit_count / total_requests) * 100

    def add_tag(self, tag: str):
        """Add cache tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove cache tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_dependency(self, dependency: str):
        """Add cache dependency"""
        if dependency not in self.dependencies:
            self.dependencies.append(dependency)

    def remove_dependency(self, dependency: str):
        """Remove cache dependency"""
        if dependency in self.dependencies:
            self.dependencies.remove(dependency)

    def add_invalidation_rule(self, rule: dict[str, Any]):
        """Add invalidation rule"""
        self.invalidation_rules.append(rule)

    def remove_invalidation_rule(self, rule_index: int):
        """Remove invalidation rule"""
        if 0 <= rule_index < len(self.invalidation_rules):
            del self.invalidation_rules[rule_index]

    def add_invalidation_trigger(self, trigger: str):
        """Add invalidation trigger"""
        if trigger not in self.invalidation_triggers:
            self.invalidation_triggers.append(trigger)

    def remove_invalidation_trigger(self, trigger: str):
        """Remove invalidation trigger"""
        if trigger in self.invalidation_triggers:
            self.invalidation_triggers.remove(trigger)

    def set_cache_metadata(self, key: str, value: Any):
        """Set cache metadata"""
        if not self.cache_metadata:
            self.cache_metadata = {}
        self.cache_metadata[key] = value

    def get_cache_metadata(self, key: str, default: Any = None) -> Any:
        """Get cache metadata"""
        return self.cache_metadata.get(key, default) if self.cache_metadata else default

    def set_ttl(self, ttl_seconds: int):
        """Set time to live"""
        self.ttl_seconds = ttl_seconds
        self.expires_at = get_current_utc_datetime() + datetime.timedelta(
            seconds=ttl_seconds
        )

    def extend_ttl(self, additional_seconds: int):
        """Extend time to live"""
        if self.expires_at:
            self.expires_at += datetime.timedelta(seconds=additional_seconds)
        else:
            self.set_ttl(self.ttl_seconds + additional_seconds)

    def refresh_ttl(self):
        """Refresh time to live"""
        self.set_ttl(self.ttl_seconds)

    def enable_auto_refresh(self, interval_seconds: int):
        """Enable auto-refresh"""
        self.auto_refresh_enabled = True
        self.refresh_interval = interval_seconds

    def disable_auto_refresh(self):
        """Disable auto-refresh"""
        self.auto_refresh_enabled = False
        self.refresh_interval = None

    def enable_warm_up(self, priority: int = 0, schedule: str | None = None):
        """Enable cache warming"""
        self.warm_up_enabled = True
        self.warm_up_priority = priority
        if schedule:
            self.warm_up_schedule = schedule

    def disable_warm_up(self):
        """Disable cache warming"""
        self.warm_up_enabled = False
        self.warm_up_priority = 0
        self.warm_up_schedule = None

    def mark_as_warmed(self):
        """Mark cache as warmed"""
        self.last_warmed_at = get_current_utc_datetime()

    def update_access_time(self, access_time: float):
        """Update average access time"""
        if self.average_access_time is None:
            self.average_access_time = access_time
        else:
            # Simple moving average
            self.average_access_time = (self.average_access_time + access_time) / 2

    def update_update_time(self, update_time: float):
        """Update average update time"""
        if self.average_update_time is None:
            self.average_update_time = update_time
        else:
            # Simple moving average
            self.average_update_time = (self.average_update_time + update_time) / 2

    def get_age_seconds(self) -> int:
        """Get cache age in seconds"""
        return int((get_current_utc_datetime() - self.created_at).total_seconds())

    def get_age_minutes(self) -> int:
        """Get cache age in minutes"""
        return int((get_current_utc_datetime() - self.created_at).total_seconds() / 60)

    def get_age_hours(self) -> int:
        """Get cache age in hours"""
        return int(
            (get_current_utc_datetime() - self.created_at).total_seconds() / 3600
        )

    def get_time_until_expiry(self) -> int | None:
        """Get time until expiry in seconds"""
        if not self.expires_at:
            return None
        return int((self.expires_at - get_current_utc_datetime()).total_seconds())

    def get_time_since_last_access(self) -> int | None:
        """Get time since last access in seconds"""
        if not self.last_accessed_at:
            return None
        return int((get_current_utc_datetime() - self.last_accessed_at).total_seconds())

    def get_time_since_last_update(self) -> int | None:
        """Get time since last update in seconds"""
        if not self.last_updated_at:
            return None
        return int((get_current_utc_datetime() - self.last_updated_at).total_seconds())

    def is_ready_for_warm_up(self) -> bool:
        """Check if cache is ready for warm-up"""
        if not self.warm_up_enabled:
            return False

        if not self.last_warmed_at:
            return True

        # Check if enough time has passed since last warm-up
        time_since_warm_up = (
            get_current_utc_datetime() - self.last_warmed_at
        ).total_seconds()
        return time_since_warm_up >= (self.refresh_interval or 3600)

    def is_ready_for_refresh(self) -> bool:
        """Check if cache is ready for refresh"""
        if not self.auto_refresh_enabled:
            return False

        if not self.last_updated_at:
            return True

        # Check if enough time has passed since last update
        time_since_update = (
            get_current_utc_datetime() - self.last_updated_at
        ).total_seconds()
        return time_since_update >= (self.refresh_interval or 3600)

    def get_cache_efficiency_score(self) -> float:
        """Get cache efficiency score"""
        # Weighted combination of hit rate, access frequency, and age
        hit_rate_weight = 0.4
        access_weight = 0.3
        age_weight = 0.3

        hit_rate_score = self.hit_rate / 100
        access_score = min(1.0, self.access_count / 100)  # Normalize access count
        age_score = max(0.0, 1.0 - (self.get_age_hours() / 24))  # Decay over 24 hours

        return (
            hit_rate_score * hit_rate_weight
            + access_score * access_weight
            + age_score * age_weight
        )

    def set_analytics_data(self, key: str, value: Any):
        """Set analytics data"""
        if not self.analytics_data:
            self.analytics_data = {}
        self.analytics_data[key] = value

    def get_analytics_data(self, key: str, default: Any = None) -> Any:
        """Get analytics data"""
        return self.analytics_data.get(key, default) if self.analytics_data else default

    def to_public_dict(self) -> dict[str, Any]:
        """Convert to public dictionary, excluding sensitive information"""
        data = self.to_dict(
            exclude_fields=['cached_data', 'analytics_data', 'cache_metadata']
        )

        # Add computed fields
        data['is_expired'] = self.is_expired()
        data['is_valid'] = self.is_valid()
        data['is_invalidated'] = self.is_invalidated()
        data['is_pending'] = self.is_pending()
        data['is_failed'] = self.is_failed()
        data['age_seconds'] = self.get_age_seconds()
        data['age_minutes'] = self.get_age_minutes()
        data['age_hours'] = self.get_age_hours()
        data['time_until_expiry'] = self.get_time_until_expiry()
        data['time_since_last_access'] = self.get_time_since_last_access()
        data['time_since_last_update'] = self.get_time_since_last_update()
        data['is_ready_for_warm_up'] = self.is_ready_for_warm_up()
        data['is_ready_for_refresh'] = self.is_ready_for_refresh()
        data['cache_efficiency_score'] = self.get_cache_efficiency_score()

        return data
