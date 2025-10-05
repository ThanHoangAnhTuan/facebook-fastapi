from datetime import datetime
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime

# Constants
SECONDS_IN_DAY = 86400  # 24 hours


class IndexType(str, Enum):
    """Index types"""

    TEXT = "text"
    NUMERIC = "numeric"
    DATE = "date"
    GEOGRAPHIC = "geographic"
    CATEGORICAL = "categorical"
    BOOLEAN = "boolean"
    ARRAY = "array"
    COMPOUND = "compound"


class IndexStatus(str, Enum):
    """Index status"""

    ACTIVE = "active"
    BUILDING = "building"
    REBUILDING = "rebuilding"
    FAILED = "failed"
    SUSPENDED = "suspended"
    MAINTENANCE = "maintenance"


class IndexPriority(str, Enum):
    """Index priority"""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class SearchIndex(BaseDocument):
    """
    Search index model for managing search indexes and content indexing
    """

    # Basic information
    name = fields.StrField(required=True, help_text="Index name")
    description = fields.StrField(help_text="Index description")
    index_type = fields.StrField(
        required=True, choices=IndexType, help_text="Type of index"
    )
    status = fields.StrField(
        choices=IndexStatus, default=IndexStatus.ACTIVE, help_text="Index status"
    )
    priority = fields.StrField(
        choices=IndexPriority, default=IndexPriority.NORMAL, help_text="Index priority"
    )

    # Index configuration
    collection_name = fields.StrField(required=True, help_text="Source collection name")
    fields = fields.ListField(
        fields.StrField(), default=list, help_text="Indexed fields"
    )
    field_weights = fields.DictField(
        default=dict, help_text="Field weights for scoring"
    )
    field_types = fields.DictField(default=dict, help_text="Field data types")

    # Index settings
    settings = fields.DictField(
        default=dict, help_text="Index settings and configuration"
    )
    analyzer = fields.StrField(default="standard", help_text="Text analyzer")
    tokenizer = fields.StrField(default="standard", help_text="Text tokenizer")
    filters = fields.ListField(
        fields.StrField(), default=list, help_text="Text filters"
    )

    # Search configuration
    search_config = fields.DictField(default=dict, help_text="Search configuration")
    scoring_config = fields.DictField(default=dict, help_text="Scoring configuration")
    ranking_config = fields.DictField(default=dict, help_text="Ranking configuration")

    # Index metadata
    document_count = fields.IntField(default=0, help_text="Number of indexed documents")
    index_size_bytes = fields.IntField(default=0, help_text="Index size in bytes")
    last_indexed_at = fields.DateTimeField(help_text="Last indexing timestamp")
    last_updated_at = fields.DateTimeField(help_text="Last update timestamp")

    # Performance metrics
    build_time_seconds = fields.FloatField(help_text="Index build time in seconds")
    query_time_avg = fields.FloatField(help_text="Average query time in seconds")
    query_count = fields.IntField(default=0, help_text="Total query count")
    hit_count = fields.IntField(default=0, help_text="Total hit count")

    # Index maintenance
    auto_rebuild_enabled = fields.BoolField(
        default=False, help_text="Whether auto-rebuild is enabled"
    )
    rebuild_interval_hours = fields.IntField(
        default=24, help_text="Rebuild interval in hours"
    )
    last_rebuild_at = fields.DateTimeField(help_text="Last rebuild timestamp")
    next_rebuild_at = fields.DateTimeField(help_text="Next rebuild timestamp")

    # Index optimization
    optimization_enabled = fields.BoolField(
        default=True, help_text="Whether optimization is enabled"
    )
    optimization_threshold = fields.FloatField(
        default=0.8, help_text="Optimization threshold"
    )
    last_optimized_at = fields.DateTimeField(help_text="Last optimization timestamp")

    # Index versioning
    version = fields.StrField(default="1.0", help_text="Index version")
    schema_version = fields.StrField(default="1.0", help_text="Schema version")
    compatibility_version = fields.StrField(
        default="1.0", help_text="Compatibility version"
    )

    # Index statistics
    statistics = fields.DictField(default=dict, help_text="Index statistics")
    health_score = fields.FloatField(default=1.0, help_text="Index health score")
    performance_score = fields.FloatField(
        default=1.0, help_text="Index performance score"
    )

    # Related entities
    related_service = fields.StrField(help_text="Related service name")
    related_entity_type = fields.StrField(help_text="Related entity type")

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "search_indexes"
        indexes = [
            "name",
            "index_type",
            "status",
            "priority",
            "collection_name",
            "related_service",
            "related_entity_type",
            "last_indexed_at",
            "last_updated_at",
            "last_rebuild_at",
            "next_rebuild_at",
            ("index_type", "status"),
            ("collection_name", "status"),
            ("related_service", "status"),
            ("status", "priority"),
            ("last_indexed_at", "status"),
        ]

    def activate(self):
        """Activate the index"""
        self.status = IndexStatus.ACTIVE

    def suspend(self):
        """Suspend the index"""
        self.status = IndexStatus.SUSPENDED

    def set_building(self):
        """Set index to building status"""
        self.status = IndexStatus.BUILDING

    def set_rebuilding(self):
        """Set index to rebuilding status"""
        self.status = IndexStatus.REBUILDING

    def set_failed(self):
        """Set index to failed status"""
        self.status = IndexStatus.FAILED

    def set_maintenance(self):
        """Set index to maintenance status"""
        self.status = IndexStatus.MAINTENANCE

    def add_field(self, field_name: str, field_type: str = "text", weight: float = 1.0):
        """Add field to index"""
        if field_name not in self.fields:
            self.fields.append(field_name)
        self.field_types[field_name] = field_type
        self.field_weights[field_name] = weight

    def remove_field(self, field_name: str):
        """Remove field from index"""
        if field_name in self.fields:
            self.fields.remove(field_name)
        if field_name in self.field_types:
            del self.field_types[field_name]
        if field_name in self.field_weights:
            del self.field_weights[field_name]

    def set_field_weight(self, field_name: str, weight: float):
        """Set field weight"""
        self.field_weights[field_name] = weight

    def get_field_weight(self, field_name: str, default: float = 1.0) -> float:
        """Get field weight"""
        return self.field_weights.get(field_name, default)

    def set_field_type(self, field_name: str, field_type: str):
        """Set field type"""
        self.field_types[field_name] = field_type

    def get_field_type(self, field_name: str, default: str = "text") -> str:
        """Get field type"""
        return self.field_types.get(field_name, default)

    def add_filter(self, filter_name: str):
        """Add text filter"""
        if filter_name not in self.filters:
            self.filters.append(filter_name)

    def remove_filter(self, filter_name: str):
        """Remove text filter"""
        if filter_name in self.filters:
            self.filters.remove(filter_name)

    def set_setting(self, key: str, value: Any):
        """Set index setting"""
        if not self.settings:
            self.settings = {}
        self.settings[key] = value

    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get index setting"""
        return self.settings.get(key, default) if self.settings else default

    def set_search_config(self, key: str, value: Any):
        """Set search configuration"""
        if not self.search_config:
            self.search_config = {}
        self.search_config[key] = value

    def get_search_config(self, key: str, default: Any = None) -> Any:
        """Get search configuration"""
        return self.search_config.get(key, default) if self.search_config else default

    def set_scoring_config(self, key: str, value: Any):
        """Set scoring configuration"""
        if not self.scoring_config:
            self.scoring_config = {}
        self.scoring_config[key] = value

    def get_scoring_config(self, key: str, default: Any = None) -> Any:
        """Get scoring configuration"""
        return self.scoring_config.get(key, default) if self.scoring_config else default

    def set_ranking_config(self, key: str, value: Any):
        """Set ranking configuration"""
        if not self.ranking_config:
            self.ranking_config = {}
        self.ranking_config[key] = value

    def get_ranking_config(self, key: str, default: Any = None) -> Any:
        """Get ranking configuration"""
        return self.ranking_config.get(key, default) if self.ranking_config else default

    def update_document_count(self, count: int):
        """Update document count"""
        self.document_count = count
        self.last_indexed_at = get_current_utc_datetime()

    def update_index_size(self, size_bytes: int):
        """Update index size"""
        self.index_size_bytes = size_bytes

    def increment_query_count(self):
        """Increment query count"""
        self.query_count += 1

    def increment_hit_count(self, count: int = 1):
        """Increment hit count"""
        self.hit_count += count

    def update_query_time(self, query_time: float):
        """Update average query time"""
        if self.query_time_avg is None:
            self.query_time_avg = query_time
        else:
            # Simple moving average
            self.query_time_avg = (self.query_time_avg + query_time) / 2

    def enable_auto_rebuild(self, interval_hours: int = 24):
        """Enable auto-rebuild"""
        self.auto_rebuild_enabled = True
        self.rebuild_interval_hours = interval_hours
        self.next_rebuild_at = get_current_utc_datetime() + datetime.timedelta(
            hours=interval_hours
        )

    def disable_auto_rebuild(self):
        """Disable auto-rebuild"""
        self.auto_rebuild_enabled = False
        self.next_rebuild_at = None

    def schedule_rebuild(self, rebuild_time: datetime | None = None):
        """Schedule index rebuild"""
        if rebuild_time is None:
            rebuild_time = get_current_utc_datetime()
        self.next_rebuild_at = rebuild_time

    def is_rebuild_due(self) -> bool:
        """Check if rebuild is due"""
        if not self.auto_rebuild_enabled or not self.next_rebuild_at:
            return False
        return get_current_utc_datetime() >= self.next_rebuild_at

    def mark_rebuild_completed(self):
        """Mark rebuild as completed"""
        self.last_rebuild_at = get_current_utc_datetime()
        if self.auto_rebuild_enabled:
            self.next_rebuild_at = get_current_utc_datetime() + datetime.timedelta(
                hours=self.rebuild_interval_hours
            )

    def enable_optimization(self, threshold: float = 0.8):
        """Enable index optimization"""
        self.optimization_enabled = True
        self.optimization_threshold = threshold

    def disable_optimization(self):
        """Disable index optimization"""
        self.optimization_enabled = False

    def mark_optimized(self):
        """Mark index as optimized"""
        self.last_optimized_at = get_current_utc_datetime()

    def is_optimization_needed(self) -> bool:
        """Check if optimization is needed"""
        if not self.optimization_enabled:
            return False

        if not self.last_optimized_at:
            return True

        # Check if enough time has passed or performance has degraded
        time_since_optimization = (
            get_current_utc_datetime() - self.last_optimized_at
        ).total_seconds()
        return (
            time_since_optimization > SECONDS_IN_DAY
            or self.performance_score < self.optimization_threshold
        )

    def update_health_score(self, score: float):
        """Update health score"""
        self.health_score = max(0.0, min(1.0, score))

    def update_performance_score(self, score: float):
        """Update performance score"""
        self.performance_score = max(0.0, min(1.0, score))

    def calculate_hit_rate(self) -> float:
        """Calculate hit rate"""
        if self.query_count == 0:
            return 0.0
        return (self.hit_count / self.query_count) * 100

    def get_index_size_mb(self) -> float:
        """Get index size in MB"""
        return self.index_size_bytes / (1024 * 1024)

    def get_index_size_gb(self) -> float:
        """Get index size in GB"""
        return self.index_size_bytes / (1024 * 1024 * 1024)

    def is_active(self) -> bool:
        """Check if index is active"""
        return self.status == IndexStatus.ACTIVE

    def is_building(self) -> bool:
        """Check if index is building"""
        return self.status == IndexStatus.BUILDING

    def is_rebuilding(self) -> bool:
        """Check if index is rebuilding"""
        return self.status == IndexStatus.REBUILDING

    def is_failed(self) -> bool:
        """Check if index has failed"""
        return self.status == IndexStatus.FAILED

    def is_suspended(self) -> bool:
        """Check if index is suspended"""
        return self.status == IndexStatus.SUSPENDED

    def is_in_maintenance(self) -> bool:
        """Check if index is in maintenance"""
        return self.status == IndexStatus.MAINTENANCE

    def set_statistic(self, key: str, value: Any):
        """Set index statistic"""
        if not self.statistics:
            self.statistics = {}
        self.statistics[key] = value

    def get_statistic(self, key: str, default: Any = None) -> Any:
        """Get index statistic"""
        return self.statistics.get(key, default) if self.statistics else default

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
                'statistics',
                'settings',
                'search_config',
                'scoring_config',
                'ranking_config',
            ]
        )

        # Add computed fields
        data['is_active'] = self.is_active()
        data['is_building'] = self.is_building()
        data['is_rebuilding'] = self.is_rebuilding()
        data['is_failed'] = self.is_failed()
        data['is_suspended'] = self.is_suspended()
        data['is_in_maintenance'] = self.is_in_maintenance()
        data['is_rebuild_due'] = self.is_rebuild_due()
        data['is_optimization_needed'] = self.is_optimization_needed()
        data['hit_rate'] = self.calculate_hit_rate()
        data['index_size_mb'] = self.get_index_size_mb()
        data['index_size_gb'] = self.get_index_size_gb()

        return data
