from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class QueryType(str, Enum):
    """Query types"""

    TEXT = "text"
    FUZZY = "fuzzy"
    PHRASE = "phrase"
    BOOLEAN = "boolean"
    WILDCARD = "wildcard"
    REGEX = "regex"
    GEOGRAPHIC = "geographic"
    NUMERIC_RANGE = "numeric_range"
    DATE_RANGE = "date_range"
    COMPOUND = "compound"


class QueryStatus(str, Enum):
    """Query status"""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class QueryPriority(str, Enum):
    """Query priority"""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class SearchQuery(BaseDocument):
    """
    Search query model for managing search queries and their execution
    """

    # Basic information
    query_id = fields.StrField(
        required=True, unique=True, help_text="Unique query identifier"
    )
    query_type = fields.StrField(
        required=True, choices=QueryType, help_text="Type of query"
    )
    status = fields.StrField(
        choices=QueryStatus, default=QueryStatus.PENDING, help_text="Query status"
    )
    priority = fields.StrField(
        choices=QueryPriority, default=QueryPriority.NORMAL, help_text="Query priority"
    )

    # Query content
    query_text = fields.StrField(required=True, help_text="Query text")
    original_query = fields.StrField(help_text="Original user query")
    processed_query = fields.StrField(help_text="Processed query")
    query_language = fields.StrField(default="en", help_text="Query language")

    # User information
    user_id = fields.ObjectIdField(help_text="User who made the query")
    session_id = fields.StrField(help_text="User session ID")
    ip_address = fields.StrField(help_text="User IP address")
    user_agent = fields.StrField(help_text="User agent string")

    # Query parameters
    parameters = fields.DictField(default=dict, help_text="Query parameters")
    filters = fields.DictField(default=dict, help_text="Query filters")
    sort_options = fields.DictField(default=dict, help_text="Sort options")
    pagination = fields.DictField(default=dict, help_text="Pagination options")

    # Search configuration
    search_config = fields.DictField(default=dict, help_text="Search configuration")
    index_config = fields.DictField(default=dict, help_text="Index configuration")
    scoring_config = fields.DictField(default=dict, help_text="Scoring configuration")

    # Query execution
    start_time = fields.DateTimeField(help_text="Query start time")
    end_time = fields.DateTimeField(help_text="Query end time")
    execution_time_ms = fields.IntField(help_text="Execution time in milliseconds")
    timeout_ms = fields.IntField(
        default=5000, help_text="Query timeout in milliseconds"
    )

    # Results information
    total_results = fields.IntField(default=0, help_text="Total number of results")
    returned_results = fields.IntField(
        default=0, help_text="Number of returned results"
    )
    result_ids = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Result document IDs"
    )
    result_scores = fields.ListField(
        fields.FloatField(), default=list, help_text="Result scores"
    )

    # Query analysis
    query_analysis = fields.DictField(default=dict, help_text="Query analysis results")
    suggestions = fields.ListField(
        fields.StrField(), default=list, help_text="Query suggestions"
    )
    corrections = fields.ListField(
        fields.StrField(), default=list, help_text="Query corrections"
    )
    related_queries = fields.ListField(
        fields.StrField(), default=list, help_text="Related queries"
    )

    # Performance metrics
    cache_hit = fields.BoolField(
        default=False, help_text="Whether query was served from cache"
    )
    cache_key = fields.StrField(help_text="Cache key used")
    index_used = fields.StrField(help_text="Index used for query")
    shard_queries = fields.IntField(default=0, help_text="Number of shard queries")

    # Error handling
    error_message = fields.StrField(help_text="Error message if query failed")
    error_code = fields.StrField(help_text="Error code if query failed")
    error_details = fields.DictField(
        default=dict, help_text="Detailed error information"
    )

    # Query metadata
    metadata = fields.DictField(default=dict, help_text="Query metadata")
    tags = fields.ListField(fields.StrField(), default=list, help_text="Query tags")
    categories = fields.ListField(
        fields.StrField(), default=list, help_text="Query categories"
    )

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "search_queries"
        indexes = [
            "query_id",
            "query_type",
            "status",
            "priority",
            "user_id",
            "session_id",
            "start_time",
            "end_time",
            "cache_hit",
            "index_used",
            ("query_type", "status"),
            ("user_id", "start_time"),
            ("session_id", "start_time"),
            ("status", "start_time"),
            ("cache_hit", "start_time"),
        ]

    def start_execution(self):
        """Start query execution"""
        self.status = QueryStatus.PROCESSING
        self.start_time = get_current_utc_datetime()

    def complete_execution(
        self,
        total_results: int,
        returned_results: int,
        result_ids: list[ObjectId] | None = None,
        result_scores: list[float] | None = None,
    ):
        """Complete query execution"""
        self.status = QueryStatus.COMPLETED
        self.end_time = get_current_utc_datetime()
        self.total_results = total_results
        self.returned_results = returned_results

        if result_ids:
            self.result_ids = result_ids
        if result_scores:
            self.result_scores = result_scores

        # Calculate execution time
        if self.start_time:
            execution_time = self.end_time - self.start_time
            self.execution_time_ms = int(execution_time.total_seconds() * 1000)

    def fail_execution(
        self,
        error_message: str,
        error_code: str | None = None,
        error_details: dict[str, Any] | None = None,
    ):
        """Fail query execution"""
        self.status = QueryStatus.FAILED
        self.end_time = get_current_utc_datetime()
        self.error_message = error_message
        self.error_code = error_code
        if error_details:
            self.error_details = error_details

        # Calculate execution time
        if self.start_time:
            execution_time = self.end_time - self.start_time
            self.execution_time_ms = int(execution_time.total_seconds() * 1000)

    def timeout_execution(self):
        """Timeout query execution"""
        self.status = QueryStatus.TIMEOUT
        self.end_time = get_current_utc_datetime()
        self.error_message = "Query timeout"
        self.error_code = "TIMEOUT"

        # Calculate execution time
        if self.start_time:
            execution_time = self.end_time - self.start_time
            self.execution_time_ms = int(execution_time.total_seconds() * 1000)

    def cancel_execution(self):
        """Cancel query execution"""
        self.status = QueryStatus.CANCELLED
        self.end_time = get_current_utc_datetime()

        # Calculate execution time
        if self.start_time:
            execution_time = self.end_time - self.start_time
            self.execution_time_ms = int(execution_time.total_seconds() * 1000)

    def is_completed(self) -> bool:
        """Check if query is completed"""
        return self.status == QueryStatus.COMPLETED

    def is_failed(self) -> bool:
        """Check if query failed"""
        return self.status == QueryStatus.FAILED

    def is_timeout(self) -> bool:
        """Check if query timed out"""
        return self.status == QueryStatus.TIMEOUT

    def is_cancelled(self) -> bool:
        """Check if query was cancelled"""
        return self.status == QueryStatus.CANCELLED

    def is_processing(self) -> bool:
        """Check if query is processing"""
        return self.status == QueryStatus.PROCESSING

    def is_pending(self) -> bool:
        """Check if query is pending"""
        return self.status == QueryStatus.PENDING

    def set_parameter(self, key: str, value: Any):
        """Set query parameter"""
        if not self.parameters:
            self.parameters = {}
        self.parameters[key] = value

    def get_parameter(self, key: str, default: Any = None) -> Any:
        """Get query parameter"""
        return self.parameters.get(key, default) if self.parameters else default

    def set_filter(self, key: str, value: Any):
        """Set query filter"""
        if not self.filters:
            self.filters = {}
        self.filters[key] = value

    def get_filter(self, key: str, default: Any = None) -> Any:
        """Get query filter"""
        return self.filters.get(key, default) if self.filters else default

    def set_sort_option(self, key: str, value: Any):
        """Set sort option"""
        if not self.sort_options:
            self.sort_options = {}
        self.sort_options[key] = value

    def get_sort_option(self, key: str, default: Any = None) -> Any:
        """Get sort option"""
        return self.sort_options.get(key, default) if self.sort_options else default

    def set_pagination(self, page: int, size: int, offset: int | None = None):
        """Set pagination options"""
        self.pagination = {
            "page": page,
            "size": size,
            "offset": offset or (page - 1) * size,
        }

    def get_pagination(self) -> dict[str, int]:
        """Get pagination options"""
        return (
            self.pagination if self.pagination else {"page": 1, "size": 20, "offset": 0}
        )

    def set_search_config(self, key: str, value: Any):
        """Set search configuration"""
        if not self.search_config:
            self.search_config = {}
        self.search_config[key] = value

    def get_search_config(self, key: str, default: Any = None) -> Any:
        """Get search configuration"""
        return self.search_config.get(key, default) if self.search_config else default

    def set_index_config(self, key: str, value: Any):
        """Set index configuration"""
        if not self.index_config:
            self.index_config = {}
        self.index_config[key] = value

    def get_index_config(self, key: str, default: Any = None) -> Any:
        """Get index configuration"""
        return self.index_config.get(key, default) if self.index_config else default

    def set_scoring_config(self, key: str, value: Any):
        """Set scoring configuration"""
        if not self.scoring_config:
            self.scoring_config = {}
        self.scoring_config[key] = value

    def get_scoring_config(self, key: str, default: Any = None) -> Any:
        """Get scoring configuration"""
        return self.scoring_config.get(key, default) if self.scoring_config else default

    def add_suggestion(self, suggestion: str):
        """Add query suggestion"""
        if suggestion not in self.suggestions:
            self.suggestions.append(suggestion)

    def add_correction(self, correction: str):
        """Add query correction"""
        if correction not in self.corrections:
            self.corrections.append(correction)

    def add_related_query(self, related_query: str):
        """Add related query"""
        if related_query not in self.related_queries:
            self.related_queries.append(related_query)

    def set_query_analysis(self, key: str, value: Any):
        """Set query analysis result"""
        if not self.query_analysis:
            self.query_analysis = {}
        self.query_analysis[key] = value

    def get_query_analysis(self, key: str, default: Any = None) -> Any:
        """Get query analysis result"""
        return self.query_analysis.get(key, default) if self.query_analysis else default

    def add_tag(self, tag: str):
        """Add query tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove query tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_category(self, category: str):
        """Add query category"""
        if category not in self.categories:
            self.categories.append(category)

    def remove_category(self, category: str):
        """Remove query category"""
        if category in self.categories:
            self.categories.remove(category)

    def set_metadata(self, key: str, value: Any):
        """Set query metadata"""
        if not self.metadata:
            self.metadata = {}
        self.metadata[key] = value

    def get_metadata(self, key: str, default: Any = None) -> Any:
        """Get query metadata"""
        return self.metadata.get(key, default) if self.metadata else default

    def mark_cache_hit(self, cache_key: str):
        """Mark query as cache hit"""
        self.cache_hit = True
        self.cache_key = cache_key

    def set_index_used(self, index_name: str):
        """Set index used for query"""
        self.index_used = index_name

    def increment_shard_queries(self):
        """Increment shard query count"""
        self.shard_queries += 1

    def get_execution_time_seconds(self) -> float:
        """Get execution time in seconds"""
        if self.execution_time_ms is not None:
            return self.execution_time_ms / 1000.0
        return 0.0

    def is_timeout_exceeded(self) -> bool:
        """Check if timeout is exceeded"""
        if not self.start_time or not self.timeout_ms:
            return False

        elapsed_ms = (
            get_current_utc_datetime() - self.start_time
        ).total_seconds() * 1000
        return elapsed_ms > self.timeout_ms

    def get_result_coverage(self) -> float:
        """Get result coverage percentage"""
        if self.total_results == 0:
            return 0.0
        return (self.returned_results / self.total_results) * 100

    def get_average_result_score(self) -> float:
        """Get average result score"""
        if not self.result_scores:
            return 0.0
        return sum(self.result_scores) / len(self.result_scores)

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
                'error_details',
                'user_agent',
                'ip_address',
            ]
        )

        # Add computed fields
        data['is_completed'] = self.is_completed()
        data['is_failed'] = self.is_failed()
        data['is_timeout'] = self.is_timeout()
        data['is_cancelled'] = self.is_cancelled()
        data['is_processing'] = self.is_processing()
        data['is_pending'] = self.is_pending()
        data['execution_time_seconds'] = self.get_execution_time_seconds()
        data['is_timeout_exceeded'] = self.is_timeout_exceeded()
        data['result_coverage'] = self.get_result_coverage()
        data['average_result_score'] = self.get_average_result_score()

        return data
