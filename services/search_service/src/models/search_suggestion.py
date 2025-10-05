from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class SuggestionType(str, Enum):
    """Suggestion types"""

    AUTOCOMPLETE = "autocomplete"
    SPELLING = "spelling"
    RELATED = "related"
    TRENDING = "trending"
    POPULAR = "popular"
    RECENT = "recent"
    PERSONALIZED = "personalized"
    CONTEXTUAL = "contextual"


class SuggestionStatus(str, Enum):
    """Suggestion status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    DEPRECATED = "deprecated"


class SuggestionPriority(str, Enum):
    """Suggestion priority"""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class SearchSuggestion(BaseDocument):
    """
    Search suggestion model for managing search suggestions and autocomplete
    """

    # Basic information
    suggestion_text = fields.StrField(required=True, help_text="Suggestion text")
    suggestion_type = fields.StrField(
        required=True, choices=SuggestionType, help_text="Type of suggestion"
    )
    status = fields.StrField(
        choices=SuggestionStatus,
        default=SuggestionStatus.ACTIVE,
        help_text="Suggestion status",
    )
    priority = fields.StrField(
        choices=SuggestionPriority,
        default=SuggestionPriority.NORMAL,
        help_text="Suggestion priority",
    )

    # Suggestion metadata
    original_query = fields.StrField(
        help_text="Original query that triggered this suggestion"
    )
    query_prefix = fields.StrField(help_text="Query prefix for autocomplete")
    suggestion_language = fields.StrField(default="en", help_text="Suggestion language")
    suggestion_locale = fields.StrField(default="en_US", help_text="Suggestion locale")

    # Suggestion content
    display_text = fields.StrField(help_text="Display text for the suggestion")
    description = fields.StrField(help_text="Suggestion description")
    category = fields.StrField(help_text="Suggestion category")
    tags = fields.ListField(
        fields.StrField(), default=list, help_text="Suggestion tags"
    )

    # Scoring and ranking
    relevance_score = fields.FloatField(default=0.0, help_text="Relevance score")
    popularity_score = fields.FloatField(default=0.0, help_text="Popularity score")
    quality_score = fields.FloatField(default=0.0, help_text="Quality score")
    final_score = fields.FloatField(default=0.0, help_text="Final ranking score")
    position = fields.IntField(help_text="Suggestion position")

    # Usage statistics
    usage_count = fields.IntField(
        default=0, help_text="Number of times suggestion was used"
    )
    click_count = fields.IntField(
        default=0, help_text="Number of times suggestion was clicked"
    )
    impression_count = fields.IntField(
        default=0, help_text="Number of times suggestion was shown"
    )
    conversion_count = fields.IntField(
        default=0, help_text="Number of conversions from suggestion"
    )

    # Performance metrics
    click_through_rate = fields.FloatField(default=0.0, help_text="Click-through rate")
    conversion_rate = fields.FloatField(default=0.0, help_text="Conversion rate")
    success_rate = fields.FloatField(default=0.0, help_text="Success rate")

    # User behavior
    user_interactions = fields.DictField(
        default=dict, help_text="User interaction data"
    )
    user_segments = fields.ListField(
        fields.StrField(), default=list, help_text="Target user segments"
    )
    user_preferences = fields.DictField(default=dict, help_text="User preference data")

    # Context and conditions
    context_conditions = fields.DictField(
        default=dict, help_text="Context conditions for showing suggestion"
    )
    time_conditions = fields.DictField(default=dict, help_text="Time-based conditions")
    location_conditions = fields.DictField(
        default=dict, help_text="Location-based conditions"
    )
    device_conditions = fields.DictField(
        default=dict, help_text="Device-based conditions"
    )

    # Related suggestions
    related_suggestions = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Related suggestion IDs"
    )
    parent_suggestion_id = fields.ObjectIdField(help_text="Parent suggestion ID")
    child_suggestions = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Child suggestion IDs"
    )

    # Content associations
    associated_content = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Associated content IDs"
    )
    content_types = fields.ListField(
        fields.StrField(), default=list, help_text="Associated content types"
    )
    content_categories = fields.ListField(
        fields.StrField(), default=list, help_text="Associated content categories"
    )

    # Moderation and quality
    moderation_status = fields.StrField(
        default="approved", help_text="Moderation status"
    )
    quality_flags = fields.ListField(
        fields.StrField(), default=list, help_text="Quality flags"
    )
    is_verified = fields.BoolField(
        default=False, help_text="Whether suggestion is verified"
    )
    is_featured = fields.BoolField(
        default=False, help_text="Whether suggestion is featured"
    )

    # Timing information
    created_at = fields.DateTimeField(
        default=get_current_utc_datetime, help_text="Creation timestamp"
    )
    updated_at = fields.DateTimeField(
        default=get_current_utc_datetime, help_text="Last update timestamp"
    )
    last_used_at = fields.DateTimeField(help_text="Last usage timestamp")
    expires_at = fields.DateTimeField(help_text="Expiration timestamp")

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "search_suggestions"
        indexes = [
            "suggestion_text",
            "suggestion_type",
            "status",
            "priority",
            "original_query",
            "query_prefix",
            "suggestion_language",
            "category",
            "moderation_status",
            "created_at",
            "updated_at",
            "last_used_at",
            "expires_at",
            ("suggestion_type", "status"),
            ("query_prefix", "suggestion_type"),
            ("suggestion_language", "status"),
            ("category", "status"),
            ("status", "priority"),
            ("final_score", "position"),
        ]

    def set_relevance_score(self, score: float):
        """Set relevance score"""
        self.relevance_score = max(0.0, min(1.0, score))

    def set_popularity_score(self, score: float):
        """Set popularity score"""
        self.popularity_score = max(0.0, min(1.0, score))

    def set_quality_score(self, score: float):
        """Set quality score"""
        self.quality_score = max(0.0, min(1.0, score))

    def calculate_final_score(self, weights: dict[str, float] | None = None):
        """Calculate final ranking score"""
        if weights is None:
            weights = {'relevance': 0.4, 'popularity': 0.3, 'quality': 0.3}

        self.final_score = (
            self.relevance_score * weights.get('relevance', 0.4)
            + self.popularity_score * weights.get('popularity', 0.3)
            + self.quality_score * weights.get('quality', 0.3)
        )

    def set_position(self, position: int):
        """Set suggestion position"""
        self.position = position

    def increment_usage_count(self):
        """Increment usage count"""
        self.usage_count += 1
        self.last_used_at = get_current_utc_datetime()

    def increment_click_count(self):
        """Increment click count"""
        self.click_count += 1

    def increment_impression_count(self):
        """Increment impression count"""
        self.impression_count += 1

    def increment_conversion_count(self):
        """Increment conversion count"""
        self.conversion_count += 1

    def calculate_click_through_rate(self):
        """Calculate click-through rate"""
        if self.impression_count == 0:
            self.click_through_rate = 0.0
        else:
            self.click_through_rate = (self.click_count / self.impression_count) * 100

    def calculate_conversion_rate(self):
        """Calculate conversion rate"""
        if self.click_count == 0:
            self.conversion_rate = 0.0
        else:
            self.conversion_rate = (self.conversion_count / self.click_count) * 100

    def calculate_success_rate(self):
        """Calculate success rate"""
        if self.usage_count == 0:
            self.success_rate = 0.0
        else:
            # Success rate based on conversions and positive feedback
            self.success_rate = (self.conversion_count / self.usage_count) * 100

    def add_tag(self, tag: str):
        """Add suggestion tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove suggestion tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_user_segment(self, segment: str):
        """Add user segment"""
        if segment not in self.user_segments:
            self.user_segments.append(segment)

    def remove_user_segment(self, segment: str):
        """Remove user segment"""
        if segment in self.user_segments:
            self.user_segments.remove(segment)

    def set_user_preference(self, key: str, value: Any):
        """Set user preference"""
        if not self.user_preferences:
            self.user_preferences = {}
        self.user_preferences[key] = value

    def get_user_preference(self, key: str, default: Any = None) -> Any:
        """Get user preference"""
        return (
            self.user_preferences.get(key, default)
            if self.user_preferences
            else default
        )

    def set_context_condition(self, key: str, value: Any):
        """Set context condition"""
        if not self.context_conditions:
            self.context_conditions = {}
        self.context_conditions[key] = value

    def get_context_condition(self, key: str, default: Any = None) -> Any:
        """Get context condition"""
        return (
            self.context_conditions.get(key, default)
            if self.context_conditions
            else default
        )

    def set_time_condition(self, key: str, value: Any):
        """Set time condition"""
        if not self.time_conditions:
            self.time_conditions = {}
        self.time_conditions[key] = value

    def get_time_condition(self, key: str, default: Any = None) -> Any:
        """Get time condition"""
        return (
            self.time_conditions.get(key, default) if self.time_conditions else default
        )

    def set_location_condition(self, key: str, value: Any):
        """Set location condition"""
        if not self.location_conditions:
            self.location_conditions = {}
        self.location_conditions[key] = value

    def get_location_condition(self, key: str, default: Any = None) -> Any:
        """Get location condition"""
        return (
            self.location_conditions.get(key, default)
            if self.location_conditions
            else default
        )

    def set_device_condition(self, key: str, value: Any):
        """Set device condition"""
        if not self.device_conditions:
            self.device_conditions = {}
        self.device_conditions[key] = value

    def get_device_condition(self, key: str, default: Any = None) -> Any:
        """Get device condition"""
        return (
            self.device_conditions.get(key, default)
            if self.device_conditions
            else default
        )

    def add_related_suggestion(self, suggestion_id: ObjectId):
        """Add related suggestion"""
        if suggestion_id not in self.related_suggestions:
            self.related_suggestions.append(suggestion_id)

    def remove_related_suggestion(self, suggestion_id: ObjectId):
        """Remove related suggestion"""
        if suggestion_id in self.related_suggestions:
            self.related_suggestions.remove(suggestion_id)

    def set_parent_suggestion(self, parent_id: ObjectId):
        """Set parent suggestion"""
        self.parent_suggestion_id = parent_id

    def add_child_suggestion(self, child_id: ObjectId):
        """Add child suggestion"""
        if child_id not in self.child_suggestions:
            self.child_suggestions.append(child_id)

    def remove_child_suggestion(self, child_id: ObjectId):
        """Remove child suggestion"""
        if child_id in self.child_suggestions:
            self.child_suggestions.remove(child_id)

    def add_associated_content(self, content_id: ObjectId):
        """Add associated content"""
        if content_id not in self.associated_content:
            self.associated_content.append(content_id)

    def remove_associated_content(self, content_id: ObjectId):
        """Remove associated content"""
        if content_id in self.associated_content:
            self.associated_content.remove(content_id)

    def add_content_type(self, content_type: str):
        """Add content type"""
        if content_type not in self.content_types:
            self.content_types.append(content_type)

    def remove_content_type(self, content_type: str):
        """Remove content type"""
        if content_type in self.content_types:
            self.content_types.remove(content_type)

    def add_content_category(self, category: str):
        """Add content category"""
        if category not in self.content_categories:
            self.content_categories.append(category)

    def remove_content_category(self, category: str):
        """Remove content category"""
        if category in self.content_categories:
            self.content_categories.remove(category)

    def add_quality_flag(self, flag: str):
        """Add quality flag"""
        if flag not in self.quality_flags:
            self.quality_flags.append(flag)

    def remove_quality_flag(self, flag: str):
        """Remove quality flag"""
        if flag in self.quality_flags:
            self.quality_flags.remove(flag)

    def set_moderation_status(self, status: str):
        """Set moderation status"""
        self.moderation_status = status

    def verify_suggestion(self):
        """Mark suggestion as verified"""
        self.is_verified = True

    def unverify_suggestion(self):
        """Unmark suggestion as verified"""
        self.is_verified = False

    def feature_suggestion(self):
        """Feature the suggestion"""
        self.is_featured = True

    def unfeature_suggestion(self):
        """Unfeature the suggestion"""
        self.is_featured = False

    def activate(self):
        """Activate the suggestion"""
        self.status = SuggestionStatus.ACTIVE

    def deactivate(self):
        """Deactivate the suggestion"""
        self.status = SuggestionStatus.INACTIVE

    def approve(self):
        """Approve the suggestion"""
        self.status = SuggestionStatus.APPROVED

    def reject(self):
        """Reject the suggestion"""
        self.status = SuggestionStatus.REJECTED

    def deprecate(self):
        """Deprecate the suggestion"""
        self.status = SuggestionStatus.DEPRECATED

    def is_active(self) -> bool:
        """Check if suggestion is active"""
        return self.status == SuggestionStatus.ACTIVE

    def is_approved(self) -> bool:
        """Check if suggestion is approved"""
        return self.status == SuggestionStatus.APPROVED

    def is_rejected(self) -> bool:
        """Check if suggestion is rejected"""
        return self.status == SuggestionStatus.REJECTED

    def is_deprecated(self) -> bool:
        """Check if suggestion is deprecated"""
        return self.status == SuggestionStatus.DEPRECATED

    def is_expired(self) -> bool:
        """Check if suggestion has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def get_age_days(self) -> int:
        """Get suggestion age in days"""
        return int(
            (get_current_utc_datetime() - self.created_at).total_seconds() / 86400
        )

    def get_age_hours(self) -> int:
        """Get suggestion age in hours"""
        return int(
            (get_current_utc_datetime() - self.created_at).total_seconds() / 3600
        )

    def get_time_since_last_use(self) -> int | None:
        """Get time since last use in seconds"""
        if not self.last_used_at:
            return None
        return int((get_current_utc_datetime() - self.last_used_at).total_seconds())

    def set_user_interaction(self, user_id: ObjectId, action: str, value: Any):
        """Set user interaction data"""
        user_key = str(user_id)
        if user_key not in self.user_interactions:
            self.user_interactions[user_key] = {}
        self.user_interactions[user_key][action] = value

    def get_user_interaction(
        self, user_id: ObjectId, action: str, default: Any = None
    ) -> Any:
        """Get user interaction data"""
        user_key = str(user_id)
        if user_key in self.user_interactions:
            return self.user_interactions[user_key].get(action, default)
        return default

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
                'user_interactions',
                'quality_flags',
                'user_preferences',
                'context_conditions',
                'time_conditions',
                'location_conditions',
                'device_conditions',
            ]
        )

        # Add computed fields
        data['is_active'] = self.is_active()
        data['is_approved'] = self.is_approved()
        data['is_rejected'] = self.is_rejected()
        data['is_deprecated'] = self.is_deprecated()
        data['is_expired'] = self.is_expired()
        data['age_days'] = self.get_age_days()
        data['age_hours'] = self.get_age_hours()
        data['time_since_last_use'] = self.get_time_since_last_use()

        return data
