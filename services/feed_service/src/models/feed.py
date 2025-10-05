from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp, get_current_utc_datetime


class FeedType(str, Enum):
    """Feed types"""

    PERSONAL = "personal"
    NEWS = "news"
    TRENDING = "trending"
    DISCOVER = "discover"
    FOLLOWING = "following"
    GROUP = "group"
    EVENT = "event"
    PAGE = "page"
    HASHTAG = "hashtag"
    LOCATION = "location"
    CUSTOM = "custom"


class FeedStatus(str, Enum):
    """Feed status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"
    SUSPENDED = "suspended"
    MAINTENANCE = "maintenance"


class FeedVisibility(str, Enum):
    """Feed visibility"""

    PUBLIC = "public"
    PRIVATE = "private"
    FRIENDS = "friends"
    UNLISTED = "unlisted"


class Feed(BaseDocument):
    """
    Feed model for managing user feeds and content streams
    """

    # Basic information
    name = fields.StrField(required=True, help_text="Feed name")
    description = fields.StrField(help_text="Feed description")
    feed_type = fields.StrField(
        required=True, choices=FeedType, help_text="Type of feed"
    )
    status = fields.StrField(
        choices=FeedStatus, default=FeedStatus.ACTIVE, help_text="Feed status"
    )
    visibility = fields.StrField(
        choices=FeedVisibility,
        default=FeedVisibility.PUBLIC,
        help_text="Feed visibility",
    )

    # Ownership and management
    owner_id = fields.ObjectIdField(required=True, help_text="User who owns the feed")
    moderators = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Feed moderators"
    )
    contributors = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Feed contributors"
    )

    # Feed configuration
    algorithm_id = fields.ObjectIdField(help_text="Feed algorithm ID")
    algorithm_config = fields.DictField(
        default=dict, help_text="Algorithm configuration"
    )
    refresh_interval = fields.IntField(
        default=300, help_text="Refresh interval in seconds"
    )
    max_items_per_page = fields.IntField(default=20, help_text="Maximum items per page")
    max_items_total = fields.IntField(default=1000, help_text="Maximum total items")

    # Content sources
    content_sources = fields.ListField(
        fields.StrField(), default=list, help_text="Content source types"
    )
    source_filters = fields.DictField(default=dict, help_text="Source-specific filters")
    content_types = fields.ListField(
        fields.StrField(), default=list, help_text="Allowed content types"
    )

    # Feed rules and filters
    include_rules = fields.ListField(
        fields.DictField(), default=list, help_text="Content inclusion rules"
    )
    exclude_rules = fields.ListField(
        fields.DictField(), default=list, help_text="Content exclusion rules"
    )
    quality_filters = fields.DictField(
        default=dict, help_text="Quality filtering rules"
    )
    moderation_rules = fields.DictField(
        default=dict, help_text="Content moderation rules"
    )

    # Personalization
    personalization_enabled = fields.BoolField(
        default=True, help_text="Whether personalization is enabled"
    )
    user_interests = fields.ListField(
        fields.StrField(), default=list, help_text="User interest tags"
    )
    topic_weights = fields.DictField(default=dict, help_text="Topic weight preferences")
    engagement_history = fields.DictField(
        default=dict, help_text="User engagement history"
    )

    # Feed statistics
    total_items = fields.IntField(default=0, help_text="Total number of items")
    active_items = fields.IntField(default=0, help_text="Number of active items")
    view_count = fields.IntField(default=0, help_text="Number of feed views")
    engagement_count = fields.IntField(default=0, help_text="Total engagement count")
    subscriber_count = fields.IntField(default=0, help_text="Number of subscribers")

    # Performance metrics
    average_load_time = fields.FloatField(help_text="Average load time in seconds")
    cache_hit_rate = fields.FloatField(help_text="Cache hit rate percentage")
    error_rate = fields.FloatField(help_text="Error rate percentage")
    success_rate = fields.FloatField(help_text="Success rate percentage")

    # Caching and optimization
    cache_enabled = fields.BoolField(
        default=True, help_text="Whether caching is enabled"
    )
    cache_ttl = fields.IntField(default=3600, help_text="Cache TTL in seconds")
    preload_enabled = fields.BoolField(
        default=False, help_text="Whether preloading is enabled"
    )
    lazy_load_enabled = fields.BoolField(
        default=True, help_text="Whether lazy loading is enabled"
    )

    # Related entities
    related_group_id = fields.ObjectIdField(help_text="Related group ID")
    related_event_id = fields.ObjectIdField(help_text="Related event ID")
    related_page_id = fields.ObjectIdField(help_text="Related page ID")
    related_hashtag = fields.StrField(help_text="Related hashtag")
    related_location = fields.DictField(default=dict, help_text="Related location data")

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    # Expiration
    expires_at = fields.DateTimeField(help_text="Feed expiration timestamp")

    class Meta:
        collection = "feeds"
        indexes = [
            "owner_id",
            "feed_type",
            "status",
            "visibility",
            "algorithm_id",
            "related_group_id",
            "related_event_id",
            "related_page_id",
            "related_hashtag",
            "expires_at",
            ("owner_id", "feed_type"),
            ("feed_type", "status"),
            ("status", "visibility"),
            ("owner_id", "status"),
            ("algorithm_id", "status"),
        ]

    def add_moderator(self, user_id: ObjectId):
        """Add moderator to feed"""
        if user_id not in self.moderators:
            self.moderators.append(user_id)

    def remove_moderator(self, user_id: ObjectId):
        """Remove moderator from feed"""
        if user_id in self.moderators:
            self.moderators.remove(user_id)

    def add_contributor(self, user_id: ObjectId):
        """Add contributor to feed"""
        if user_id not in self.contributors:
            self.contributors.append(user_id)

    def remove_contributor(self, user_id: ObjectId):
        """Remove contributor from feed"""
        if user_id in self.contributors:
            self.contributors.remove(user_id)

    def is_moderator(self, user_id: ObjectId) -> bool:
        """Check if user is a moderator"""
        return user_id in self.moderators or user_id == self.owner_id

    def is_contributor(self, user_id: ObjectId) -> bool:
        """Check if user is a contributor"""
        return user_id in self.contributors or self.is_moderator(user_id)

    def can_manage(self, user_id: ObjectId) -> bool:
        """Check if user can manage the feed"""
        return self.is_moderator(user_id)

    def can_contribute(self, user_id: ObjectId) -> bool:
        """Check if user can contribute to the feed"""
        return self.is_contributor(user_id)

    def add_content_source(self, source_type: str):
        """Add content source type"""
        if source_type not in self.content_sources:
            self.content_sources.append(source_type)

    def remove_content_source(self, source_type: str):
        """Remove content source type"""
        if source_type in self.content_sources:
            self.content_sources.remove(source_type)

    def add_content_type(self, content_type: str):
        """Add allowed content type"""
        if content_type not in self.content_types:
            self.content_types.append(content_type)

    def remove_content_type(self, content_type: str):
        """Remove allowed content type"""
        if content_type in self.content_types:
            self.content_types.remove(content_type)

    def add_include_rule(self, rule: dict[str, Any]):
        """Add content inclusion rule"""
        self.include_rules.append(rule)

    def remove_include_rule(self, rule_index: int):
        """Remove content inclusion rule"""
        if 0 <= rule_index < len(self.include_rules):
            del self.include_rules[rule_index]

    def add_exclude_rule(self, rule: dict[str, Any]):
        """Add content exclusion rule"""
        self.exclude_rules.append(rule)

    def remove_exclude_rule(self, rule_index: int):
        """Remove content exclusion rule"""
        if 0 <= rule_index < len(self.exclude_rules):
            del self.exclude_rules[rule_index]

    def add_user_interest(self, interest: str):
        """Add user interest tag"""
        if interest not in self.user_interests:
            self.user_interests.append(interest)

    def remove_user_interest(self, interest: str):
        """Remove user interest tag"""
        if interest in self.user_interests:
            self.user_interests.remove(interest)

    def set_topic_weight(self, topic: str, weight: float):
        """Set topic weight preference"""
        self.topic_weights[topic] = weight

    def get_topic_weight(self, topic: str, default: float = 1.0) -> float:
        """Get topic weight preference"""
        return self.topic_weights.get(topic, default)

    def increment_view_count(self):
        """Increment view count"""
        self.view_count += 1

    def increment_engagement_count(self, count: int = 1):
        """Increment engagement count"""
        self.engagement_count += count

    def increment_subscriber_count(self):
        """Increment subscriber count"""
        self.subscriber_count += 1

    def decrement_subscriber_count(self):
        """Decrement subscriber count"""
        if self.subscriber_count > 0:
            self.subscriber_count -= 1

    def update_item_counts(self, total: int, active: int):
        """Update item counts"""
        self.total_items = total
        self.active_items = active

    def set_algorithm_config(self, key: str, value: Any):
        """Set algorithm configuration"""
        if not self.algorithm_config:
            self.algorithm_config = {}
        self.algorithm_config[key] = value

    def get_algorithm_config(self, key: str, default: Any = None) -> Any:
        """Get algorithm configuration"""
        return (
            self.algorithm_config.get(key, default)
            if self.algorithm_config
            else default
        )

    def set_source_filter(self, source: str, filter_config: dict[str, Any]):
        """Set source-specific filter"""
        if not self.source_filters:
            self.source_filters = {}
        self.source_filters[source] = filter_config

    def get_source_filter(self, source: str) -> dict[str, Any] | None:
        """Get source-specific filter"""
        return self.source_filters.get(source) if self.source_filters else None

    def set_quality_filter(self, key: str, value: Any):
        """Set quality filter rule"""
        if not self.quality_filters:
            self.quality_filters = {}
        self.quality_filters[key] = value

    def get_quality_filter(self, key: str, default: Any = None) -> Any:
        """Get quality filter rule"""
        return (
            self.quality_filters.get(key, default) if self.quality_filters else default
        )

    def set_moderation_rule(self, key: str, value: Any):
        """Set moderation rule"""
        if not self.moderation_rules:
            self.moderation_rules = {}
        self.moderation_rules[key] = value

    def get_moderation_rule(self, key: str, default: Any = None) -> Any:
        """Get moderation rule"""
        return (
            self.moderation_rules.get(key, default)
            if self.moderation_rules
            else default
        )

    def update_engagement_history(
        self, user_id: ObjectId, action: str, item_id: ObjectId
    ):
        """Update user engagement history"""
        if not self.engagement_history:
            self.engagement_history = {}

        user_key = str(user_id)
        if user_key not in self.engagement_history:
            self.engagement_history[user_key] = {}

        if action not in self.engagement_history[user_key]:
            self.engagement_history[user_key][action] = []

        self.engagement_history[user_key][action].append(
            {'item_id': item_id, 'timestamp': get_current_timestamp()}
        )

    def get_engagement_history(
        self, user_id: ObjectId, action: str | None = None
    ) -> dict[str, Any]:
        """Get user engagement history"""
        if not self.engagement_history:
            return {}

        user_key = str(user_id)
        user_history = self.engagement_history.get(user_key, {})

        if action:
            return user_history.get(action, [])

        return user_history

    def is_personal_feed(self) -> bool:
        """Check if this is a personal feed"""
        return self.feed_type == FeedType.PERSONAL

    def is_news_feed(self) -> bool:
        """Check if this is a news feed"""
        return self.feed_type == FeedType.NEWS

    def is_trending_feed(self) -> bool:
        """Check if this is a trending feed"""
        return self.feed_type == FeedType.TRENDING

    def is_discover_feed(self) -> bool:
        """Check if this is a discover feed"""
        return self.feed_type == FeedType.DISCOVER

    def is_following_feed(self) -> bool:
        """Check if this is a following feed"""
        return self.feed_type == FeedType.FOLLOWING

    def is_group_feed(self) -> bool:
        """Check if this is a group feed"""
        return self.feed_type == FeedType.GROUP

    def is_expired(self) -> bool:
        """Check if feed has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def activate(self):
        """Activate the feed"""
        self.status = FeedStatus.ACTIVE

    def deactivate(self):
        """Deactivate the feed"""
        self.status = FeedStatus.INACTIVE

    def archive(self):
        """Archive the feed"""
        self.status = FeedStatus.ARCHIVED

    def suspend(self):
        """Suspend the feed"""
        self.status = FeedStatus.SUSPENDED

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
            exclude_fields=[
                'analytics_data',
                'engagement_history',
                'algorithm_config',
                'source_filters',
                'quality_filters',
                'moderation_rules',
            ]
        )

        # Add computed fields
        data['is_expired'] = self.is_expired()
        data['is_personal_feed'] = self.is_personal_feed()
        data['is_news_feed'] = self.is_news_feed()
        data['is_trending_feed'] = self.is_trending_feed()
        data['is_discover_feed'] = self.is_discover_feed()
        data['is_following_feed'] = self.is_following_feed()
        data['is_group_feed'] = self.is_group_feed()

        return data
