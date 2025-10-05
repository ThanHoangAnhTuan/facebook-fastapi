from datetime import datetime
from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class ReportType(str, Enum):
    """Report types"""

    SUMMARY = "summary"
    DETAILED = "detailed"
    TREND = "trend"
    COMPARATIVE = "comparative"
    FORECAST = "forecast"
    CUSTOM = "custom"


class ReportStatus(str, Enum):
    """Report status"""

    DRAFT = "draft"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"
    SCHEDULED = "scheduled"
    ARCHIVED = "archived"


class ReportFormat(str, Enum):
    """Report formats"""

    PDF = "pdf"
    EXCEL = "excel"
    CSV = "csv"
    JSON = "json"
    HTML = "html"
    XML = "xml"


class ReportFrequency(str, Enum):
    """Report frequency"""

    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"
    ON_DEMAND = "on_demand"


class AnalyticsReport(BaseDocument):
    """
    Analytics report model for managing analytics reports and scheduled reports
    """

    # Basic information
    name = fields.StrField(required=True, help_text="Report name")
    description = fields.StrField(help_text="Report description")
    report_type = fields.StrField(
        required=True, choices=ReportType, help_text="Type of report"
    )
    status = fields.StrField(
        choices=ReportStatus, default=ReportStatus.DRAFT, help_text="Report status"
    )

    # Report configuration
    report_config = fields.DictField(default=dict, help_text="Report configuration")
    data_sources = fields.ListField(
        fields.StrField(), default=list, help_text="Data sources"
    )
    metrics = fields.ListField(
        fields.StrField(), default=list, help_text="Report metrics"
    )
    dimensions = fields.ListField(
        fields.StrField(), default=list, help_text="Report dimensions"
    )
    filters = fields.DictField(default=dict, help_text="Report filters")

    # Report content
    content = fields.DictField(default=dict, help_text="Report content")
    sections = fields.ListField(
        fields.DictField(), default=list, help_text="Report sections"
    )
    charts = fields.ListField(
        fields.DictField(), default=list, help_text="Report charts"
    )
    tables = fields.ListField(
        fields.DictField(), default=list, help_text="Report tables"
    )

    # Report metadata
    tags = fields.ListField(fields.StrField(), default=list, help_text="Report tags")
    categories = fields.ListField(
        fields.StrField(), default=list, help_text="Report categories"
    )
    keywords = fields.ListField(
        fields.StrField(), default=list, help_text="Report keywords"
    )

    # Access control
    owner_id = fields.ObjectIdField(required=True, help_text="Report owner ID")
    is_public = fields.BoolField(default=False, help_text="Whether report is public")
    is_shared = fields.BoolField(default=False, help_text="Whether report is shared")
    shared_with = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Users report is shared with"
    )
    permissions = fields.DictField(default=dict, help_text="Report permissions")

    # Report generation
    generation_config = fields.DictField(
        default=dict, help_text="Report generation configuration"
    )
    template_id = fields.ObjectIdField(help_text="Report template ID")
    format = fields.StrField(
        choices=ReportFormat, default=ReportFormat.PDF, help_text="Report format"
    )

    # Scheduling
    is_scheduled = fields.BoolField(
        default=False, help_text="Whether report is scheduled"
    )
    frequency = fields.StrField(choices=ReportFrequency, help_text="Report frequency")
    schedule_config = fields.DictField(default=dict, help_text="Schedule configuration")
    next_run_at = fields.DateTimeField(help_text="Next scheduled run timestamp")
    last_run_at = fields.DateTimeField(help_text="Last run timestamp")

    # Report execution
    execution_config = fields.DictField(
        default=dict, help_text="Execution configuration"
    )
    start_time = fields.DateTimeField(help_text="Report generation start time")
    end_time = fields.DateTimeField(help_text="Report generation end time")
    execution_time_ms = fields.IntField(help_text="Execution time in milliseconds")

    # Report output
    output_config = fields.DictField(default=dict, help_text="Output configuration")
    file_path = fields.StrField(help_text="Generated file path")
    file_size_bytes = fields.IntField(help_text="File size in bytes")
    download_count = fields.IntField(default=0, help_text="Download count")
    last_downloaded_at = fields.DateTimeField(help_text="Last download timestamp")

    # Report analytics
    view_count = fields.IntField(default=0, help_text="Report view count")
    unique_viewers = fields.IntField(default=0, help_text="Unique viewers count")
    last_viewed_at = fields.DateTimeField(help_text="Last view timestamp")

    # Error handling
    error_message = fields.StrField(help_text="Error message if generation failed")
    error_details = fields.DictField(
        default=dict, help_text="Detailed error information"
    )
    retry_count = fields.IntField(default=0, help_text="Number of retries")
    max_retries = fields.IntField(default=3, help_text="Maximum number of retries")

    # Report analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "analytics_reports"
        indexes = [
            "name",
            "report_type",
            "status",
            "owner_id",
            "is_public",
            "is_shared",
            "is_scheduled",
            "frequency",
            "next_run_at",
            "last_run_at",
            "start_time",
            "end_time",
            "last_viewed_at",
            ("report_type", "status"),
            ("owner_id", "status"),
            ("is_scheduled", "next_run_at"),
            ("status", "last_run_at"),
            ("frequency", "next_run_at"),
        ]

    def add_data_source(self, source: str):
        """Add data source"""
        if source not in self.data_sources:
            self.data_sources.append(source)

    def remove_data_source(self, source: str):
        """Remove data source"""
        if source in self.data_sources:
            self.data_sources.remove(source)

    def add_metric(self, metric: str):
        """Add metric"""
        if metric not in self.metrics:
            self.metrics.append(metric)

    def remove_metric(self, metric: str):
        """Remove metric"""
        if metric in self.metrics:
            self.metrics.remove(metric)

    def add_dimension(self, dimension: str):
        """Add dimension"""
        if dimension not in self.dimensions:
            self.dimensions.append(dimension)

    def remove_dimension(self, dimension: str):
        """Remove dimension"""
        if dimension in self.dimensions:
            self.dimensions.remove(dimension)

    def set_filter(self, key: str, value: Any):
        """Set report filter"""
        if not self.filters:
            self.filters = {}
        self.filters[key] = value

    def get_filter(self, key: str, default: Any = None) -> Any:
        """Get report filter"""
        return self.filters.get(key, default) if self.filters else default

    def add_section(self, section: dict[str, Any]):
        """Add report section"""
        self.sections.append(section)

    def remove_section(self, section_index: int):
        """Remove report section"""
        if 0 <= section_index < len(self.sections):
            del self.sections[section_index]

    def add_chart(self, chart: dict[str, Any]):
        """Add report chart"""
        self.charts.append(chart)

    def remove_chart(self, chart_index: int):
        """Remove report chart"""
        if 0 <= chart_index < len(self.charts):
            del self.charts[chart_index]

    def add_table(self, table: dict[str, Any]):
        """Add report table"""
        self.tables.append(table)

    def remove_table(self, table_index: int):
        """Remove report table"""
        if 0 <= table_index < len(self.tables):
            del self.tables[table_index]

    def add_tag(self, tag: str):
        """Add report tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove report tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_category(self, category: str):
        """Add report category"""
        if category not in self.categories:
            self.categories.append(category)

    def remove_category(self, category: str):
        """Remove category"""
        if category in self.categories:
            self.categories.remove(category)

    def add_keyword(self, keyword: str):
        """Add report keyword"""
        if keyword not in self.keywords:
            self.keywords.append(keyword)

    def remove_keyword(self, keyword: str):
        """Remove report keyword"""
        if keyword in self.keywords:
            self.keywords.remove(keyword)

    def share_with_user(self, user_id: ObjectId):
        """Share report with user"""
        if user_id not in self.shared_with:
            self.shared_with.append(user_id)
        self.is_shared = True

    def unshare_with_user(self, user_id: ObjectId):
        """Unshare report with user"""
        if user_id in self.shared_with:
            self.shared_with.remove(user_id)
        if not self.shared_with:
            self.is_shared = False

    def set_public(self, is_public: bool):
        """Set report public status"""
        self.is_public = is_public

    def set_permission(self, user_id: ObjectId, permission: str, value: bool):
        """Set user permission"""
        user_key = str(user_id)
        if user_key not in self.permissions:
            self.permissions[user_key] = {}
        self.permissions[user_key][permission] = value

    def get_permission(
        self, user_id: ObjectId, permission: str, default: bool = False
    ) -> bool:
        """Get user permission"""
        user_key = str(user_id)
        if user_key in self.permissions:
            return self.permissions[user_key].get(permission, default)
        return default

    def has_permission(self, user_id: ObjectId, permission: str) -> bool:
        """Check if user has permission"""
        # Owner has all permissions
        if user_id == self.owner_id:
            return True

        # Check specific permission
        return self.get_permission(user_id, permission)

    def can_view(self, user_id: ObjectId) -> bool:
        """Check if user can view report"""
        if self.is_public:
            return True
        if user_id == self.owner_id:
            return True
        if user_id in self.shared_with:
            return True
        return self.has_permission(user_id, "view")

    def can_edit(self, user_id: ObjectId) -> bool:
        """Check if user can edit report"""
        if user_id == self.owner_id:
            return True
        return self.has_permission(user_id, "edit")

    def can_share(self, user_id: ObjectId) -> bool:
        """Check if user can share report"""
        if user_id == self.owner_id:
            return True
        return self.has_permission(user_id, "share")

    def can_delete(self, user_id: ObjectId) -> bool:
        """Check if user can delete report"""
        return user_id == self.owner_id

    def set_report_config(self, key: str, value: Any):
        """Set report configuration"""
        if not self.report_config:
            self.report_config = {}
        self.report_config[key] = value

    def get_report_config(self, key: str, default: Any = None) -> Any:
        """Get report configuration"""
        return self.report_config.get(key, default) if self.report_config else default

    def set_generation_config(self, key: str, value: Any):
        """Set generation configuration"""
        if not self.generation_config:
            self.generation_config = {}
        self.generation_config[key] = value

    def get_generation_config(self, key: str, default: Any = None) -> Any:
        """Get generation configuration"""
        return (
            self.generation_config.get(key, default)
            if self.generation_config
            else default
        )

    def set_schedule_config(self, key: str, value: Any):
        """Set schedule configuration"""
        if not self.schedule_config:
            self.schedule_config = {}
        self.schedule_config[key] = value

    def get_schedule_config(self, key: str, default: Any = None) -> Any:
        """Get schedule configuration"""
        return (
            self.schedule_config.get(key, default) if self.schedule_config else default
        )

    def set_execution_config(self, key: str, value: Any):
        """Set execution configuration"""
        if not self.execution_config:
            self.execution_config = {}
        self.execution_config[key] = value

    def get_execution_config(self, key: str, default: Any = None) -> Any:
        """Get execution configuration"""
        return (
            self.execution_config.get(key, default)
            if self.execution_config
            else default
        )

    def set_output_config(self, key: str, value: Any):
        """Set output configuration"""
        if not self.output_config:
            self.output_config = {}
        self.output_config[key] = value

    def get_output_config(self, key: str, default: Any = None) -> Any:
        """Get output configuration"""
        return self.output_config.get(key, default) if self.output_config else default

    def enable_scheduling(self, frequency: str, schedule_config: dict[str, Any]):
        """Enable report scheduling"""
        self.is_scheduled = True
        self.frequency = frequency
        self.schedule_config = schedule_config
        self.calculate_next_run()

    def disable_scheduling(self):
        """Disable report scheduling"""
        self.is_scheduled = False
        self.frequency = None
        self.schedule_config = {}
        self.next_run_at = None

    def calculate_next_run(self):
        """Calculate next scheduled run time"""
        if not self.is_scheduled or not self.frequency:
            return

        now = get_current_utc_datetime()

        if self.frequency == ReportFrequency.DAILY:
            self.next_run_at = now + datetime.timedelta(days=1)
        elif self.frequency == ReportFrequency.WEEKLY:
            self.next_run_at = now + datetime.timedelta(weeks=1)
        elif self.frequency == ReportFrequency.MONTHLY:
            self.next_run_at = now + datetime.timedelta(days=30)
        elif self.frequency == ReportFrequency.QUARTERLY:
            self.next_run_at = now + datetime.timedelta(days=90)
        elif self.frequency == ReportFrequency.YEARLY:
            self.next_run_at = now + datetime.timedelta(days=365)

    def is_due_for_execution(self) -> bool:
        """Check if report is due for execution"""
        if not self.is_scheduled or not self.next_run_at:
            return False
        return get_current_utc_datetime() >= self.next_run_at

    def start_generation(self):
        """Start report generation"""
        self.status = ReportStatus.GENERATING
        self.start_time = get_current_utc_datetime()

    def complete_generation(self, file_path: str, file_size_bytes: int):
        """Complete report generation"""
        self.status = ReportStatus.COMPLETED
        self.end_time = get_current_utc_datetime()
        self.file_path = file_path
        self.file_size_bytes = file_size_bytes
        self.last_run_at = get_current_utc_datetime()

        # Calculate execution time
        if self.start_time:
            execution_time = self.end_time - self.start_time
            self.execution_time_ms = int(execution_time.total_seconds() * 1000)

        # Calculate next run if scheduled
        if self.is_scheduled:
            self.calculate_next_run()

    def fail_generation(
        self, error_message: str, error_details: dict[str, Any] | None = None
    ):
        """Fail report generation"""
        self.status = ReportStatus.FAILED
        self.end_time = get_current_utc_datetime()
        self.error_message = error_message
        if error_details:
            self.error_details = error_details
        self.retry_count += 1

        # Calculate execution time
        if self.start_time:
            execution_time = self.end_time - self.start_time
            self.execution_time_ms = int(execution_time.total_seconds() * 1000)

    def can_retry(self) -> bool:
        """Check if report can be retried"""
        return self.retry_count < self.max_retries

    def increment_download_count(self):
        """Increment download count"""
        self.download_count += 1
        self.last_downloaded_at = get_current_utc_datetime()

    def increment_view_count(self):
        """Increment view count"""
        self.view_count += 1
        self.last_viewed_at = get_current_utc_datetime()

    def set_draft(self):
        """Set report to draft status"""
        self.status = ReportStatus.DRAFT

    def set_scheduled(self):
        """Set report to scheduled status"""
        self.status = ReportStatus.SCHEDULED

    def archive(self):
        """Archive report"""
        self.status = ReportStatus.ARCHIVED

    def is_draft(self) -> bool:
        """Check if report is draft"""
        return self.status == ReportStatus.DRAFT

    def is_generating(self) -> bool:
        """Check if report is generating"""
        return self.status == ReportStatus.GENERATING

    def is_completed(self) -> bool:
        """Check if report is completed"""
        return self.status == ReportStatus.COMPLETED

    def is_failed(self) -> bool:
        """Check if report failed"""
        return self.status == ReportStatus.FAILED

    def is_scheduled_status(self) -> bool:
        """Check if report is scheduled"""
        return self.status == ReportStatus.SCHEDULED

    def is_archived(self) -> bool:
        """Check if report is archived"""
        return self.status == ReportStatus.ARCHIVED

    def is_summary_report(self) -> bool:
        """Check if report is summary type"""
        return self.report_type == ReportType.SUMMARY

    def is_detailed_report(self) -> bool:
        """Check if report is detailed type"""
        return self.report_type == ReportType.DETAILED

    def is_trend_report(self) -> bool:
        """Check if report is trend type"""
        return self.report_type == ReportType.TREND

    def is_comparative_report(self) -> bool:
        """Check if report is comparative type"""
        return self.report_type == ReportType.COMPARATIVE

    def is_forecast_report(self) -> bool:
        """Check if report is forecast type"""
        return self.report_type == ReportType.FORECAST

    def is_custom_report(self) -> bool:
        """Check if report is custom type"""
        return self.report_type == ReportType.CUSTOM

    def get_execution_time_seconds(self) -> float:
        """Get execution time in seconds"""
        if self.execution_time_ms is not None:
            return self.execution_time_ms / 1000.0
        return 0.0

    def get_file_size_mb(self) -> float:
        """Get file size in MB"""
        if self.file_size_bytes:
            return self.file_size_bytes / (1024 * 1024)
        return 0.0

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
                'permissions',
                'shared_with',
                'error_details',
                'file_path',
                'execution_config',
                'generation_config',
            ]
        )

        # Add computed fields
        data['is_draft'] = self.is_draft()
        data['is_generating'] = self.is_generating()
        data['is_completed'] = self.is_completed()
        data['is_failed'] = self.is_failed()
        data['is_scheduled_status'] = self.is_scheduled_status()
        data['is_archived'] = self.is_archived()
        data['is_summary_report'] = self.is_summary_report()
        data['is_detailed_report'] = self.is_detailed_report()
        data['is_trend_report'] = self.is_trend_report()
        data['is_comparative_report'] = self.is_comparative_report()
        data['is_forecast_report'] = self.is_forecast_report()
        data['is_custom_report'] = self.is_custom_report()
        data['is_due_for_execution'] = self.is_due_for_execution()
        data['can_retry'] = self.can_retry()
        data['execution_time_seconds'] = self.get_execution_time_seconds()
        data['file_size_mb'] = self.get_file_size_mb()
        data['shared_users_count'] = len(self.shared_with)

        return data
