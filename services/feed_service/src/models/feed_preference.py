from datetime import datetime
from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp


class PreferenceLevel(str, Enum):
    """Preference levels"""

    DISLIKE = "dislike"
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    FAVORITE = "favorite"


class ContentType(str, Enum):
    """Content types"""

    POST = "post"
    COMMENT = "comment"
    SHARE = "share"
    MEDIA = "media"
    LINK = "link"
    POLL = "poll"
    EVENT = "event"
    STORY = "story"
    REEL = "reel"
    LIVE = "live"
    AD = "ad"


class FeedPreference(BaseDocument):
    """
    Feed preference model for managing user feed preferences and personalization
    """

    # Basic information
    user_id = fields.ObjectIdField(required=True, help_text="User ID")

    # Content preferences
    content_type_preferences = fields.DictField(
        default=dict, help_text="Content type preferences"
    )
    topic_preferences = fields.DictField(default=dict, help_text="Topic preferences")
    source_preferences = fields.DictField(default=dict, help_text="Source preferences")
    language_preferences = fields.DictField(
        default=dict, help_text="Language preferences"
    )

    # User preferences
    user_preferences = fields.DictField(
        default=dict, help_text="User-specific preferences"
    )
    blocked_users = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Blocked user IDs"
    )
    muted_users = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Muted user IDs"
    )
    followed_users = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Followed user IDs"
    )

    # Content filtering
    content_filters = fields.DictField(
        default=dict, help_text="Content filtering rules"
    )
    keyword_filters = fields.ListField(
        fields.StrField(), default=list, help_text="Filtered keywords"
    )
    hashtag_filters = fields.ListField(
        fields.StrField(), default=list, help_text="Filtered hashtags"
    )
    domain_filters = fields.ListField(
        fields.StrField(), default=list, help_text="Filtered domains"
    )

    # Quality preferences
    quality_preferences = fields.DictField(
        default=dict, help_text="Quality preferences"
    )
    min_quality_score = fields.FloatField(
        default=0.0, help_text="Minimum quality score"
    )
    max_quality_score = fields.FloatField(
        default=1.0, help_text="Maximum quality score"
    )
    quality_weights = fields.DictField(
        default=dict, help_text="Quality weight preferences"
    )

    # Engagement preferences
    engagement_preferences = fields.DictField(
        default=dict, help_text="Engagement preferences"
    )
    min_engagement_score = fields.FloatField(
        default=0.0, help_text="Minimum engagement score"
    )
    engagement_weights = fields.DictField(
        default=dict, help_text="Engagement weight preferences"
    )
    interaction_history = fields.DictField(
        default=dict, help_text="User interaction history"
    )

    # Timing preferences
    timing_preferences = fields.DictField(default=dict, help_text="Timing preferences")
    preferred_hours = fields.ListField(
        fields.IntField(), default=list, help_text="Preferred hours (0-23)"
    )
    preferred_days = fields.ListField(
        fields.IntField(), default=list, help_text="Preferred days (0-6)"
    )
    timezone = fields.StrField(default="UTC", help_text="User timezone")

    # Algorithm preferences
    algorithm_preferences = fields.DictField(
        default=dict, help_text="Algorithm preferences"
    )
    preferred_algorithm = fields.StrField(help_text="Preferred algorithm type")
    algorithm_weights = fields.DictField(
        default=dict, help_text="Algorithm weight preferences"
    )
    personalization_level = fields.StrField(
        default="medium", help_text="Personalization level"
    )

    # Feed customization
    feed_customization = fields.DictField(
        default=dict, help_text="Feed customization settings"
    )
    items_per_page = fields.IntField(default=20, help_text="Items per page preference")
    auto_refresh_enabled = fields.BoolField(
        default=True, help_text="Whether auto-refresh is enabled"
    )
    refresh_interval = fields.IntField(
        default=300, help_text="Refresh interval in seconds"
    )
    infinite_scroll_enabled = fields.BoolField(
        default=True, help_text="Whether infinite scroll is enabled"
    )

    # Notification preferences
    notification_preferences = fields.DictField(
        default=dict, help_text="Notification preferences"
    )
    push_notifications_enabled = fields.BoolField(
        default=True, help_text="Whether push notifications are enabled"
    )
    email_notifications_enabled = fields.BoolField(
        default=False, help_text="Whether email notifications are enabled"
    )
    notification_frequency = fields.StrField(
        default="normal", help_text="Notification frequency"
    )

    # Privacy preferences
    privacy_preferences = fields.DictField(
        default=dict, help_text="Privacy preferences"
    )
    data_collection_enabled = fields.BoolField(
        default=True, help_text="Whether data collection is enabled"
    )
    personalization_enabled = fields.BoolField(
        default=True, help_text="Whether personalization is enabled"
    )
    analytics_enabled = fields.BoolField(
        default=True, help_text="Whether analytics are enabled"
    )

    # Learning preferences
    learning_preferences = fields.DictField(
        default=dict, help_text="Learning preferences"
    )
    learning_enabled = fields.BoolField(
        default=True, help_text="Whether learning is enabled"
    )
    learning_rate = fields.FloatField(default=0.1, help_text="Learning rate")
    adaptation_speed = fields.StrField(default="medium", help_text="Adaptation speed")

    # Custom preferences
    custom_preferences = fields.DictField(
        default=dict, help_text="Custom user preferences"
    )

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "feed_preferences"
        indexes = [
            "user_id",
            "preferred_algorithm",
            "personalization_level",
            "data_collection_enabled",
            "personalization_enabled",
            "learning_enabled",
        ]

    def set_content_type_preference(self, content_type: str, preference: str):
        """Set content type preference"""
        self.content_type_preferences[content_type] = preference

    def get_content_type_preference(
        self, content_type: str, default: str = PreferenceLevel.NORMAL
    ) -> str:
        """Get content type preference"""
        return self.content_type_preferences.get(content_type, default)

    def set_topic_preference(self, topic: str, preference: str):
        """Set topic preference"""
        self.topic_preferences[topic] = preference

    def get_topic_preference(
        self, topic: str, default: str = PreferenceLevel.NORMAL
    ) -> str:
        """Get topic preference"""
        return self.topic_preferences.get(topic, default)

    def set_source_preference(self, source: str, preference: str):
        """Set source preference"""
        self.source_preferences[source] = preference

    def get_source_preference(
        self, source: str, default: str = PreferenceLevel.NORMAL
    ) -> str:
        """Get source preference"""
        return self.source_preferences.get(source, default)

    def set_language_preference(self, language: str, preference: str):
        """Set language preference"""
        self.language_preferences[language] = preference

    def get_language_preference(
        self, language: str, default: str = PreferenceLevel.NORMAL
    ) -> str:
        """Get language preference"""
        return self.language_preferences.get(language, default)

    def block_user(self, user_id: ObjectId):
        """Block user"""
        if user_id not in self.blocked_users:
            self.blocked_users.append(user_id)

    def unblock_user(self, user_id: ObjectId):
        """Unblock user"""
        if user_id in self.blocked_users:
            self.blocked_users.remove(user_id)

    def mute_user(self, user_id: ObjectId):
        """Mute user"""
        if user_id not in self.muted_users:
            self.muted_users.append(user_id)

    def unmute_user(self, user_id: ObjectId):
        """Unmute user"""
        if user_id in self.muted_users:
            self.muted_users.remove(user_id)

    def follow_user(self, user_id: ObjectId):
        """Follow user"""
        if user_id not in self.followed_users:
            self.followed_users.append(user_id)

    def unfollow_user(self, user_id: ObjectId):
        """Unfollow user"""
        if user_id in self.followed_users:
            self.followed_users.remove(user_id)

    def is_user_blocked(self, user_id: ObjectId) -> bool:
        """Check if user is blocked"""
        return user_id in self.blocked_users

    def is_user_muted(self, user_id: ObjectId) -> bool:
        """Check if user is muted"""
        return user_id in self.muted_users

    def is_user_followed(self, user_id: ObjectId) -> bool:
        """Check if user is followed"""
        return user_id in self.followed_users

    def add_keyword_filter(self, keyword: str):
        """Add keyword filter"""
        if keyword not in self.keyword_filters:
            self.keyword_filters.append(keyword)

    def remove_keyword_filter(self, keyword: str):
        """Remove keyword filter"""
        if keyword in self.keyword_filters:
            self.keyword_filters.remove(keyword)

    def add_hashtag_filter(self, hashtag: str):
        """Add hashtag filter"""
        if hashtag not in self.hashtag_filters:
            self.hashtag_filters.append(hashtag)

    def remove_hashtag_filter(self, hashtag: str):
        """Remove hashtag filter"""
        if hashtag in self.hashtag_filters:
            self.hashtag_filters.remove(hashtag)

    def add_domain_filter(self, domain: str):
        """Add domain filter"""
        if domain not in self.domain_filters:
            self.domain_filters.append(domain)

    def remove_domain_filter(self, domain: str):
        """Remove domain filter"""
        if domain in self.domain_filters:
            self.domain_filters.remove(domain)

    def set_quality_preference(self, key: str, value: Any):
        """Set quality preference"""
        if not self.quality_preferences:
            self.quality_preferences = {}
        self.quality_preferences[key] = value

    def get_quality_preference(self, key: str, default: Any = None) -> Any:
        """Get quality preference"""
        return (
            self.quality_preferences.get(key, default)
            if self.quality_preferences
            else default
        )

    def set_engagement_preference(self, key: str, value: Any):
        """Set engagement preference"""
        if not self.engagement_preferences:
            self.engagement_preferences = {}
        self.engagement_preferences[key] = value

    def get_engagement_preference(self, key: str, default: Any = None) -> Any:
        """Get engagement preference"""
        return (
            self.engagement_preferences.get(key, default)
            if self.engagement_preferences
            else default
        )

    def set_timing_preference(self, key: str, value: Any):
        """Set timing preference"""
        if not self.timing_preferences:
            self.timing_preferences = {}
        self.timing_preferences[key] = value

    def get_timing_preference(self, key: str, default: Any = None) -> Any:
        """Get timing preference"""
        return (
            self.timing_preferences.get(key, default)
            if self.timing_preferences
            else default
        )

    def set_algorithm_preference(self, key: str, value: Any):
        """Set algorithm preference"""
        if not self.algorithm_preferences:
            self.algorithm_preferences = {}
        self.algorithm_preferences[key] = value

    def get_algorithm_preference(self, key: str, default: Any = None) -> Any:
        """Get algorithm preference"""
        return (
            self.algorithm_preferences.get(key, default)
            if self.algorithm_preferences
            else default
        )

    def set_feed_customization(self, key: str, value: Any):
        """Set feed customization"""
        if not self.feed_customization:
            self.feed_customization = {}
        self.feed_customization[key] = value

    def get_feed_customization(self, key: str, default: Any = None) -> Any:
        """Get feed customization"""
        return (
            self.feed_customization.get(key, default)
            if self.feed_customization
            else default
        )

    def set_notification_preference(self, key: str, value: Any):
        """Set notification preference"""
        if not self.notification_preferences:
            self.notification_preferences = {}
        self.notification_preferences[key] = value

    def get_notification_preference(self, key: str, default: Any = None) -> Any:
        """Get notification preference"""
        return (
            self.notification_preferences.get(key, default)
            if self.notification_preferences
            else default
        )

    def set_privacy_preference(self, key: str, value: Any):
        """Set privacy preference"""
        if not self.privacy_preferences:
            self.privacy_preferences = {}
        self.privacy_preferences[key] = value

    def get_privacy_preference(self, key: str, default: Any = None) -> Any:
        """Get privacy preference"""
        return (
            self.privacy_preferences.get(key, default)
            if self.privacy_preferences
            else default
        )

    def set_learning_preference(self, key: str, value: Any):
        """Set learning preference"""
        if not self.learning_preferences:
            self.learning_preferences = {}
        self.learning_preferences[key] = value

    def get_learning_preference(self, key: str, default: Any = None) -> Any:
        """Get learning preference"""
        return (
            self.learning_preferences.get(key, default)
            if self.learning_preferences
            else default
        )

    def set_custom_preference(self, key: str, value: Any):
        """Set custom preference"""
        if not self.custom_preferences:
            self.custom_preferences = {}
        self.custom_preferences[key] = value

    def get_custom_preference(self, key: str, default: Any = None) -> Any:
        """Get custom preference"""
        return (
            self.custom_preferences.get(key, default)
            if self.custom_preferences
            else default
        )

    def update_interaction_history(
        self, action: str, item_id: ObjectId, score: float = 1.0
    ):
        """Update user interaction history"""
        if not self.interaction_history:
            self.interaction_history = {}

        if action not in self.interaction_history:
            self.interaction_history[action] = []

        self.interaction_history[action].append(
            {
                'item_id': item_id,
                'score': score,
                'timestamp': get_current_timestamp(),
            }
        )

    def get_interaction_history(self, action: str | None = None) -> dict[str, Any]:
        """Get user interaction history"""
        if not self.interaction_history:
            return {}

        if action:
            return self.interaction_history.get(action, [])

        return self.interaction_history

    def is_preferred_hour(self, hour: int) -> bool:
        """Check if hour is preferred"""
        if not self.preferred_hours:
            return True  # No preference means all hours are preferred
        return hour in self.preferred_hours

    def is_preferred_day(self, day: int) -> bool:
        """Check if day is preferred"""
        if not self.preferred_days:
            return True  # No preference means all days are preferred
        return day in self.preferred_days

    def is_preferred_time(self, timestamp: datetime) -> bool:
        """Check if timestamp is in preferred time"""
        hour = timestamp.hour
        day = timestamp.weekday()
        return self.is_preferred_hour(hour) and self.is_preferred_day(day)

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
                'interaction_history',
                'custom_preferences',
            ]
        )

        # Add computed fields
        data['blocked_users_count'] = len(self.blocked_users)
        data['muted_users_count'] = len(self.muted_users)
        data['followed_users_count'] = len(self.followed_users)
        data['keyword_filters_count'] = len(self.keyword_filters)
        data['hashtag_filters_count'] = len(self.hashtag_filters)
        data['domain_filters_count'] = len(self.domain_filters)

        return data
