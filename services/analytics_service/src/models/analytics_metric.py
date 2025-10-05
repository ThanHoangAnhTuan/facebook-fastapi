from datetime import datetime
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime

# Constants
MIN_HISTORICAL_VALUES = 2
TREND_THRESHOLD_PERCENT = 5
TREND_THRESHOLD_NEGATIVE = -5


class MetricType(str, Enum):
    """Metric types"""

    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"
    CUSTOM = "custom"


class MetricCategory(str, Enum):
    """Metric categories"""

    PERFORMANCE = "performance"
    BUSINESS = "business"
    USER = "user"
    SYSTEM = "system"
    SECURITY = "security"
    QUALITY = "quality"
    REVENUE = "revenue"
    ENGAGEMENT = "engagement"
    CONVERSION = "conversion"
    RETENTION = "retention"


class MetricStatus(str, Enum):
    """Metric status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    DEPRECATED = "deprecated"
    MAINTENANCE = "maintenance"


class AnalyticsMetric(BaseDocument):
    """
    Analytics metric model for tracking and aggregating metrics
    """

    # Basic information
    metric_name = fields.StrField(required=True, help_text="Metric name")
    metric_type = fields.StrField(
        required=True, choices=MetricType, help_text="Type of metric"
    )
    metric_category = fields.StrField(
        required=True, choices=MetricCategory, help_text="Metric category"
    )
    description = fields.StrField(help_text="Metric description")
    status = fields.StrField(
        choices=MetricStatus, default=MetricStatus.ACTIVE, help_text="Metric status"
    )

    # Metric configuration
    unit = fields.StrField(help_text="Metric unit (e.g., seconds, bytes, count)")
    aggregation_type = fields.StrField(
        default="sum", help_text="Aggregation type (sum, avg, min, max, count)"
    )
    calculation_method = fields.StrField(help_text="Calculation method")
    formula = fields.StrField(help_text="Metric calculation formula")

    # Metric data
    current_value = fields.FloatField(default=0.0, help_text="Current metric value")
    previous_value = fields.FloatField(help_text="Previous metric value")
    baseline_value = fields.FloatField(help_text="Baseline metric value")
    target_value = fields.FloatField(help_text="Target metric value")
    threshold_value = fields.FloatField(help_text="Threshold value")

    # Time-based data
    period_start = fields.DateTimeField(help_text="Period start timestamp")
    period_end = fields.DateTimeField(help_text="Period end timestamp")
    period_type = fields.StrField(
        default="daily", help_text="Period type (hourly, daily, weekly, monthly)"
    )

    # Aggregated values
    total_value = fields.FloatField(default=0.0, help_text="Total aggregated value")
    average_value = fields.FloatField(default=0.0, help_text="Average value")
    minimum_value = fields.FloatField(help_text="Minimum value")
    maximum_value = fields.FloatField(help_text="Maximum value")
    median_value = fields.FloatField(help_text="Median value")
    percentile_95 = fields.FloatField(help_text="95th percentile value")
    percentile_99 = fields.FloatField(help_text="99th percentile value")

    # Trend analysis
    trend_direction = fields.StrField(help_text="Trend direction (up, down, stable)")
    trend_percentage = fields.FloatField(help_text="Trend percentage change")
    trend_periods = fields.IntField(
        default=7, help_text="Number of periods for trend calculation"
    )
    volatility = fields.FloatField(help_text="Metric volatility")

    # Comparison data
    previous_period_value = fields.FloatField(help_text="Previous period value")
    year_over_year_value = fields.FloatField(help_text="Year over year value")
    month_over_month_value = fields.FloatField(help_text="Month over month value")
    week_over_week_value = fields.FloatField(help_text="Week over week value")

    # Metric metadata
    tags = fields.ListField(fields.StrField(), default=list, help_text="Metric tags")
    labels = fields.DictField(default=dict, help_text="Metric labels")
    dimensions = fields.DictField(default=dict, help_text="Metric dimensions")
    filters = fields.DictField(default=dict, help_text="Metric filters")

    # Data source information
    source_type = fields.StrField(help_text="Data source type")
    source_name = fields.StrField(help_text="Data source name")
    source_config = fields.DictField(default=dict, help_text="Source configuration")
    collection_interval = fields.IntField(
        default=3600, help_text="Collection interval in seconds"
    )

    # Alerting configuration
    alert_enabled = fields.BoolField(
        default=False, help_text="Whether alerting is enabled"
    )
    alert_threshold = fields.FloatField(help_text="Alert threshold")
    alert_condition = fields.StrField(help_text="Alert condition (gt, lt, eq, ne)")
    alert_severity = fields.StrField(default="medium", help_text="Alert severity")
    alert_recipients = fields.ListField(
        fields.StrField(), default=list, help_text="Alert recipients"
    )

    # Performance metrics
    data_points_count = fields.IntField(default=0, help_text="Number of data points")
    last_updated_at = fields.DateTimeField(help_text="Last update timestamp")
    last_calculated_at = fields.DateTimeField(help_text="Last calculation timestamp")
    calculation_time_ms = fields.IntField(help_text="Calculation time in milliseconds")

    # Quality metrics
    data_quality_score = fields.FloatField(help_text="Data quality score")
    completeness_score = fields.FloatField(help_text="Data completeness score")
    accuracy_score = fields.FloatField(help_text="Data accuracy score")
    consistency_score = fields.FloatField(help_text="Data consistency score")

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "analytics_metrics"
        indexes = [
            "metric_name",
            "metric_type",
            "metric_category",
            "status",
            "period_start",
            "period_end",
            "period_type",
            "source_type",
            "source_name",
            "last_updated_at",
            "last_calculated_at",
            ("metric_type", "metric_category"),
            ("metric_category", "status"),
            ("period_start", "period_end"),
            ("source_type", "source_name"),
            ("status", "last_updated_at"),
        ]

    def set_current_value(self, value: float):
        """Set current metric value"""
        self.previous_value = self.current_value
        self.current_value = value
        self.last_updated_at = get_current_utc_datetime()

    def get_current_value(self) -> float:
        """Get current metric value"""
        return self.current_value

    def increment_value(self, increment: float = 1.0):
        """Increment metric value"""
        self.set_current_value(self.current_value + increment)

    def decrement_value(self, decrement: float = 1.0):
        """Decrement metric value"""
        self.set_current_value(self.current_value - decrement)

    def set_baseline_value(self, value: float):
        """Set baseline value"""
        self.baseline_value = value

    def set_target_value(self, value: float):
        """Set target value"""
        self.target_value = value

    def set_threshold_value(self, value: float):
        """Set threshold value"""
        self.threshold_value = value

    def calculate_trend(self, historical_values: list[float]):
        """Calculate trend from historical values"""
        if len(historical_values) < MIN_HISTORICAL_VALUES:
            self.trend_direction = "stable"
            self.trend_percentage = 0.0
            return

        # Simple trend calculation
        recent_avg = sum(historical_values[-self.trend_periods :]) / min(
            len(historical_values), self.trend_periods
        )
        older_avg = sum(historical_values[: -self.trend_periods]) / max(
            1, len(historical_values) - self.trend_periods
        )

        if older_avg == 0:
            self.trend_percentage = 100.0 if recent_avg > 0 else 0.0
        else:
            self.trend_percentage = ((recent_avg - older_avg) / older_avg) * 100

        if self.trend_percentage > TREND_THRESHOLD_PERCENT:
            self.trend_direction = "up"
        elif self.trend_percentage < TREND_THRESHOLD_NEGATIVE:
            self.trend_direction = "down"
        else:
            self.trend_direction = "stable"

    def calculate_volatility(self, historical_values: list[float]):
        """Calculate volatility from historical values"""
        if len(historical_values) < MIN_HISTORICAL_VALUES:
            self.volatility = 0.0
            return

        mean = sum(historical_values) / len(historical_values)
        variance = sum((x - mean) ** 2 for x in historical_values) / len(
            historical_values
        )
        self.volatility = variance**0.5

    def update_aggregated_values(self, values: list[float]):
        """Update aggregated values from data points"""
        if not values:
            return

        self.data_points_count = len(values)
        self.total_value = sum(values)
        self.average_value = self.total_value / len(values)
        self.minimum_value = min(values)
        self.maximum_value = max(values)

        # Calculate median
        sorted_values = sorted(values)
        n = len(sorted_values)
        if n % 2 == 0:
            self.median_value = (sorted_values[n // 2 - 1] + sorted_values[n // 2]) / 2
        else:
            self.median_value = sorted_values[n // 2]

        # Calculate percentiles
        if n > 0:
            self.percentile_95 = sorted_values[int(0.95 * n)]
            self.percentile_99 = sorted_values[int(0.99 * n)]

    def set_period(
        self, start_time: datetime, end_time: datetime, period_type: str = "daily"
    ):
        """Set metric period"""
        self.period_start = start_time
        self.period_end = end_time
        self.period_type = period_type

    def add_tag(self, tag: str):
        """Add metric tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove metric tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def set_label(self, key: str, value: Any):
        """Set metric label"""
        if not self.labels:
            self.labels = {}
        self.labels[key] = value

    def get_label(self, key: str, default: Any = None) -> Any:
        """Get metric label"""
        return self.labels.get(key, default) if self.labels else default

    def set_dimension(self, key: str, value: Any):
        """Set metric dimension"""
        if not self.dimensions:
            self.dimensions = {}
        self.dimensions[key] = value

    def get_dimension(self, key: str, default: Any = None) -> Any:
        """Get metric dimension"""
        return self.dimensions.get(key, default) if self.dimensions else default

    def set_filter(self, key: str, value: Any):
        """Set metric filter"""
        if not self.filters:
            self.filters = {}
        self.filters[key] = value

    def get_filter(self, key: str, default: Any = None) -> Any:
        """Get metric filter"""
        return self.filters.get(key, default) if self.filters else default

    def set_source_config(self, key: str, value: Any):
        """Set source configuration"""
        if not self.source_config:
            self.source_config = {}
        self.source_config[key] = value

    def get_source_config(self, key: str, default: Any = None) -> Any:
        """Get source configuration"""
        return self.source_config.get(key, default) if self.source_config else default

    def enable_alerting(
        self, threshold: float, condition: str = "gt", severity: str = "medium"
    ):
        """Enable alerting"""
        self.alert_enabled = True
        self.alert_threshold = threshold
        self.alert_condition = condition
        self.alert_severity = severity

    def disable_alerting(self):
        """Disable alerting"""
        self.alert_enabled = False

    def add_alert_recipient(self, recipient: str):
        """Add alert recipient"""
        if recipient not in self.alert_recipients:
            self.alert_recipients.append(recipient)

    def remove_alert_recipient(self, recipient: str):
        """Remove alert recipient"""
        if recipient in self.alert_recipients:
            self.alert_recipients.remove(recipient)

    def check_alert_condition(self) -> bool:
        """Check if alert condition is met"""
        if not self.alert_enabled or self.alert_threshold is None:
            return False

        if self.alert_condition == "gt":
            return self.current_value > self.alert_threshold
        elif self.alert_condition == "lt":
            return self.current_value < self.alert_threshold
        elif self.alert_condition == "eq":
            return self.current_value == self.alert_threshold
        elif self.alert_condition == "ne":
            return self.current_value != self.alert_threshold

        return False

    def calculate_performance_vs_target(self) -> float:
        """Calculate performance vs target"""
        if self.target_value is None or self.target_value == 0:
            return 0.0
        return (self.current_value / self.target_value) * 100

    def calculate_performance_vs_baseline(self) -> float:
        """Calculate performance vs baseline"""
        if self.baseline_value is None or self.baseline_value == 0:
            return 0.0
        return ((self.current_value - self.baseline_value) / self.baseline_value) * 100

    def calculate_performance_vs_previous(self) -> float:
        """Calculate performance vs previous value"""
        if self.previous_value is None or self.previous_value == 0:
            return 0.0
        return ((self.current_value - self.previous_value) / self.previous_value) * 100

    def is_counter_metric(self) -> bool:
        """Check if metric is counter type"""
        return self.metric_type == MetricType.COUNTER

    def is_gauge_metric(self) -> bool:
        """Check if metric is gauge type"""
        return self.metric_type == MetricType.GAUGE

    def is_histogram_metric(self) -> bool:
        """Check if metric is histogram type"""
        return self.metric_type == MetricType.HISTOGRAM

    def is_summary_metric(self) -> bool:
        """Check if metric is summary type"""
        return self.metric_type == MetricType.SUMMARY

    def is_custom_metric(self) -> bool:
        """Check if metric is custom type"""
        return self.metric_type == MetricType.CUSTOM

    def is_active(self) -> bool:
        """Check if metric is active"""
        return self.status == MetricStatus.ACTIVE

    def is_deprecated(self) -> bool:
        """Check if metric is deprecated"""
        return self.status == MetricStatus.DEPRECATED

    def is_in_maintenance(self) -> bool:
        """Check if metric is in maintenance"""
        return self.status == MetricStatus.MAINTENANCE

    def mark_as_calculated(self, calculation_time_ms: int | None = None):
        """Mark metric as calculated"""
        self.last_calculated_at = get_current_utc_datetime()
        if calculation_time_ms is not None:
            self.calculation_time_ms = calculation_time_ms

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
            exclude_fields=['analytics_data', 'source_config', 'alert_recipients']
        )

        # Add computed fields
        data['is_counter_metric'] = self.is_counter_metric()
        data['is_gauge_metric'] = self.is_gauge_metric()
        data['is_histogram_metric'] = self.is_histogram_metric()
        data['is_summary_metric'] = self.is_summary_metric()
        data['is_custom_metric'] = self.is_custom_metric()
        data['is_active'] = self.is_active()
        data['is_deprecated'] = self.is_deprecated()
        data['is_in_maintenance'] = self.is_in_maintenance()
        data['performance_vs_target'] = self.calculate_performance_vs_target()
        data['performance_vs_baseline'] = self.calculate_performance_vs_baseline()
        data['performance_vs_previous'] = self.calculate_performance_vs_previous()
        data['alert_condition_met'] = self.check_alert_condition()

        return data
