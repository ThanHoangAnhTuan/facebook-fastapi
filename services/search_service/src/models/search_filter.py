from datetime import datetime
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument


class FilterType(str, Enum):
    """Filter types"""

    TEXT = "text"
    NUMERIC = "numeric"
    DATE = "date"
    BOOLEAN = "boolean"
    CATEGORICAL = "categorical"
    MULTI_SELECT = "multi_select"
    RANGE = "range"
    GEOGRAPHIC = "geographic"
    CUSTOM = "custom"


class FilterStatus(str, Enum):
    """Filter status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    DEPRECATED = "deprecated"
    TESTING = "testing"
    MAINTENANCE = "maintenance"


class FilterPriority(str, Enum):
    """Filter priority"""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class SearchFilter(BaseDocument):
    """
    Search filter model for managing search filters and faceted search
    """

    # Basic information
    name = fields.StrField(required=True, help_text="Filter name")
    display_name = fields.StrField(
        required=True, help_text="Display name for the filter"
    )
    description = fields.StrField(help_text="Filter description")
    filter_type = fields.StrField(
        required=True, choices=FilterType, help_text="Type of filter"
    )
    status = fields.StrField(
        choices=FilterStatus, default=FilterStatus.ACTIVE, help_text="Filter status"
    )
    priority = fields.StrField(
        choices=FilterPriority,
        default=FilterPriority.NORMAL,
        help_text="Filter priority",
    )

    # Filter configuration
    field_name = fields.StrField(required=True, help_text="Field name to filter on")
    field_path = fields.StrField(help_text="Field path for nested fields")
    data_type = fields.StrField(required=True, help_text="Data type of the field")
    collection_name = fields.StrField(help_text="Source collection name")

    # Filter options
    options = fields.ListField(
        fields.DictField(), default=list, help_text="Filter options"
    )
    default_value = fields.AnyField(help_text="Default filter value")
    allowed_values = fields.ListField(
        fields.AnyField(), default=list, help_text="Allowed values"
    )
    min_value = fields.AnyField(help_text="Minimum value for range filters")
    max_value = fields.AnyField(help_text="Maximum value for range filters")

    # Filter behavior
    is_required = fields.BoolField(
        default=False, help_text="Whether filter is required"
    )
    is_multiple = fields.BoolField(
        default=False, help_text="Whether multiple values are allowed"
    )
    is_exclusive = fields.BoolField(
        default=False, help_text="Whether filter is exclusive"
    )
    is_faceted = fields.BoolField(
        default=True, help_text="Whether filter supports faceting"
    )
    is_searchable = fields.BoolField(
        default=False, help_text="Whether filter values are searchable"
    )

    # Display configuration
    display_order = fields.IntField(default=0, help_text="Display order")
    group_name = fields.StrField(help_text="Filter group name")
    category = fields.StrField(help_text="Filter category")
    icon = fields.StrField(help_text="Filter icon")
    color = fields.StrField(help_text="Filter color")

    # Localization
    language = fields.StrField(default="en", help_text="Filter language")
    locale = fields.StrField(default="en_US", help_text="Filter locale")
    translations = fields.DictField(default=dict, help_text="Filter translations")

    # Filter logic
    filter_logic = fields.DictField(
        default=dict, help_text="Filter logic configuration"
    )
    validation_rules = fields.DictField(default=dict, help_text="Validation rules")
    transformation_rules = fields.DictField(
        default=dict, help_text="Data transformation rules"
    )

    # Performance settings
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

    # Usage statistics
    usage_count = fields.IntField(
        default=0, help_text="Number of times filter was used"
    )
    click_count = fields.IntField(
        default=0, help_text="Number of times filter was clicked"
    )
    impression_count = fields.IntField(
        default=0, help_text="Number of times filter was shown"
    )
    conversion_count = fields.IntField(
        default=0, help_text="Number of conversions from filter"
    )

    # Performance metrics
    response_time_avg = fields.FloatField(help_text="Average response time in seconds")
    cache_hit_rate = fields.FloatField(help_text="Cache hit rate percentage")
    error_rate = fields.FloatField(help_text="Error rate percentage")
    success_rate = fields.FloatField(help_text="Success rate percentage")

    # Filter dependencies
    dependencies = fields.ListField(
        fields.StrField(), default=list, help_text="Filter dependencies"
    )
    dependent_filters = fields.ListField(
        fields.StrField(), default=list, help_text="Dependent filters"
    )
    conflict_filters = fields.ListField(
        fields.StrField(), default=list, help_text="Conflicting filters"
    )

    # Filter metadata
    metadata = fields.DictField(default=dict, help_text="Filter metadata")
    tags = fields.ListField(fields.StrField(), default=list, help_text="Filter tags")
    keywords = fields.ListField(
        fields.StrField(), default=list, help_text="Filter keywords"
    )

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "search_filters"
        indexes = [
            "name",
            "display_name",
            "filter_type",
            "status",
            "priority",
            "field_name",
            "collection_name",
            "group_name",
            "category",
            "language",
            "locale",
            ("filter_type", "status"),
            ("field_name", "status"),
            ("collection_name", "status"),
            ("group_name", "display_order"),
            ("category", "display_order"),
            ("status", "priority"),
        ]

    def add_option(self, option: dict[str, Any]):
        """Add filter option"""
        self.options.append(option)

    def remove_option(self, option_index: int):
        """Remove filter option"""
        if 0 <= option_index < len(self.options):
            del self.options[option_index]

    def update_option(self, option_index: int, option: dict[str, Any]):
        """Update filter option"""
        if 0 <= option_index < len(self.options):
            self.options[option_index] = option

    def get_option(self, option_index: int) -> dict[str, Any] | None:
        """Get filter option"""
        if 0 <= option_index < len(self.options):
            return self.options[option_index]
        return None

    def add_allowed_value(self, value: Any):
        """Add allowed value"""
        if value not in self.allowed_values:
            self.allowed_values.append(value)

    def remove_allowed_value(self, value: Any):
        """Remove allowed value"""
        if value in self.allowed_values:
            self.allowed_values.remove(value)

    def set_range(self, min_value: Any, max_value: Any):
        """Set range values"""
        self.min_value = min_value
        self.max_value = max_value

    def add_dependency(self, dependency: str):
        """Add filter dependency"""
        if dependency not in self.dependencies:
            self.dependencies.append(dependency)

    def remove_dependency(self, dependency: str):
        """Remove filter dependency"""
        if dependency in self.dependencies:
            self.dependencies.remove(dependency)

    def add_dependent_filter(self, filter_name: str):
        """Add dependent filter"""
        if filter_name not in self.dependent_filters:
            self.dependent_filters.append(filter_name)

    def remove_dependent_filter(self, filter_name: str):
        """Remove dependent filter"""
        if filter_name in self.dependent_filters:
            self.dependent_filters.remove(filter_name)

    def add_conflict_filter(self, filter_name: str):
        """Add conflicting filter"""
        if filter_name not in self.conflict_filters:
            self.conflict_filters.append(filter_name)

    def remove_conflict_filter(self, filter_name: str):
        """Remove conflicting filter"""
        if filter_name in self.conflict_filters:
            self.conflict_filters.remove(filter_name)

    def set_filter_logic(self, key: str, value: Any):
        """Set filter logic configuration"""
        if not self.filter_logic:
            self.filter_logic = {}
        self.filter_logic[key] = value

    def get_filter_logic(self, key: str, default: Any = None) -> Any:
        """Get filter logic configuration"""
        return self.filter_logic.get(key, default) if self.filter_logic else default

    def set_validation_rule(self, key: str, value: Any):
        """Set validation rule"""
        if not self.validation_rules:
            self.validation_rules = {}
        self.validation_rules[key] = value

    def get_validation_rule(self, key: str, default: Any = None) -> Any:
        """Get validation rule"""
        return (
            self.validation_rules.get(key, default)
            if self.validation_rules
            else default
        )

    def set_transformation_rule(self, key: str, value: Any):
        """Set transformation rule"""
        if not self.transformation_rules:
            self.transformation_rules = {}
        self.transformation_rules[key] = value

    def get_transformation_rule(self, key: str, default: Any = None) -> Any:
        """Get transformation rule"""
        return (
            self.transformation_rules.get(key, default)
            if self.transformation_rules
            else default
        )

    def set_translation(self, language: str, translations: dict[str, str]):
        """Set filter translations for a language"""
        self.translations[language] = translations

    def get_translation(self, language: str) -> dict[str, str] | None:
        """Get filter translations for a language"""
        return self.translations.get(language)

    def set_metadata(self, key: str, value: Any):
        """Set filter metadata"""
        if not self.metadata:
            self.metadata = {}
        self.metadata[key] = value

    def get_metadata(self, key: str, default: Any = None) -> Any:
        """Get filter metadata"""
        return self.metadata.get(key, default) if self.metadata else default

    def add_tag(self, tag: str):
        """Add filter tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove filter tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_keyword(self, keyword: str):
        """Add filter keyword"""
        if keyword not in self.keywords:
            self.keywords.append(keyword)

    def remove_keyword(self, keyword: str):
        """Remove filter keyword"""
        if keyword in self.keywords:
            self.keywords.remove(keyword)

    def increment_usage_count(self):
        """Increment usage count"""
        self.usage_count += 1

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
            self.success_rate = (self.conversion_count / self.usage_count) * 100

    def update_response_time(self, response_time: float):
        """Update average response time"""
        if self.response_time_avg is None:
            self.response_time_avg = response_time
        else:
            # Simple moving average
            self.response_time_avg = (self.response_time_avg + response_time) / 2

    def update_cache_hit_rate(self, hit_rate: float):
        """Update cache hit rate"""
        self.cache_hit_rate = max(0.0, min(100.0, hit_rate))

    def update_error_rate(self, error_rate: float):
        """Update error rate"""
        self.error_rate = max(0.0, min(100.0, error_rate))

    def activate(self):
        """Activate the filter"""
        self.status = FilterStatus.ACTIVE

    def deactivate(self):
        """Deactivate the filter"""
        self.status = FilterStatus.INACTIVE

    def deprecate(self):
        """Deprecate the filter"""
        self.status = FilterStatus.DEPRECATED

    def set_testing(self):
        """Set filter to testing mode"""
        self.status = FilterStatus.TESTING

    def set_maintenance(self):
        """Set filter to maintenance mode"""
        self.status = FilterStatus.MAINTENANCE

    def is_active(self) -> bool:
        """Check if filter is active"""
        return self.status == FilterStatus.ACTIVE

    def is_deprecated(self) -> bool:
        """Check if filter is deprecated"""
        return self.status == FilterStatus.DEPRECATED

    def is_testing(self) -> bool:
        """Check if filter is in testing mode"""
        return self.status == FilterStatus.TESTING

    def is_in_maintenance(self) -> bool:
        """Check if filter is in maintenance mode"""
        return self.status == FilterStatus.MAINTENANCE

    def is_text_filter(self) -> bool:
        """Check if filter is text type"""
        return self.filter_type == FilterType.TEXT

    def is_numeric_filter(self) -> bool:
        """Check if filter is numeric type"""
        return self.filter_type == FilterType.NUMERIC

    def is_date_filter(self) -> bool:
        """Check if filter is date type"""
        return self.filter_type == FilterType.DATE

    def is_boolean_filter(self) -> bool:
        """Check if filter is boolean type"""
        return self.filter_type == FilterType.BOOLEAN

    def is_categorical_filter(self) -> bool:
        """Check if filter is categorical type"""
        return self.filter_type == FilterType.CATEGORICAL

    def is_multi_select_filter(self) -> bool:
        """Check if filter is multi-select type"""
        return self.filter_type == FilterType.MULTI_SELECT

    def is_range_filter(self) -> bool:
        """Check if filter is range type"""
        return self.filter_type == FilterType.RANGE

    def is_geographic_filter(self) -> bool:
        """Check if filter is geographic type"""
        return self.filter_type == FilterType.GEOGRAPHIC

    def is_custom_filter(self) -> bool:
        """Check if filter is custom type"""
        return self.filter_type == FilterType.CUSTOM

    def validate_value(self, value: Any) -> bool:
        """Validate filter value"""
        # Basic validation based on filter type
        if self.is_boolean_filter():
            return isinstance(value, bool)
        elif self.is_numeric_filter():
            return isinstance(value, int | float)
        elif self.is_date_filter():
            return isinstance(value, datetime | str)
        elif self.is_categorical_filter() or self.is_multi_select_filter():
            return value in self.allowed_values
        elif self.is_range_filter():
            return (self.min_value is None or value >= self.min_value) and (
                self.max_value is None or value <= self.max_value
            )

        return True  # Default to valid

    def transform_value(self, value: Any) -> Any:
        """Transform filter value"""
        # Apply transformation rules
        if self.transformation_rules:
            for rule_key, rule_value in self.transformation_rules.items():
                if rule_key == "lowercase" and rule_value:
                    value = str(value).lower()
                elif rule_key == "uppercase" and rule_value:
                    value = str(value).upper()
                elif rule_key == "trim" and rule_value:
                    value = str(value).strip()
                # Add more transformation rules as needed

        return value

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
                'metadata',
                'filter_logic',
                'validation_rules',
                'transformation_rules',
            ]
        )

        # Add computed fields
        data['is_active'] = self.is_active()
        data['is_deprecated'] = self.is_deprecated()
        data['is_testing'] = self.is_testing()
        data['is_in_maintenance'] = self.is_in_maintenance()
        data['is_text_filter'] = self.is_text_filter()
        data['is_numeric_filter'] = self.is_numeric_filter()
        data['is_date_filter'] = self.is_date_filter()
        data['is_boolean_filter'] = self.is_boolean_filter()
        data['is_categorical_filter'] = self.is_categorical_filter()
        data['is_multi_select_filter'] = self.is_multi_select_filter()
        data['is_range_filter'] = self.is_range_filter()
        data['is_geographic_filter'] = self.is_geographic_filter()
        data['is_custom_filter'] = self.is_custom_filter()

        return data
