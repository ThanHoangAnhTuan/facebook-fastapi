from datetime import datetime
from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class DashboardType(str, Enum):
    """Dashboard types"""

    EXECUTIVE = "executive"
    OPERATIONAL = "operational"
    TECHNICAL = "technical"
    BUSINESS = "business"
    USER = "user"
    CUSTOM = "custom"


class DashboardStatus(str, Enum):
    """Dashboard status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    DRAFT = "draft"
    ARCHIVED = "archived"
    MAINTENANCE = "maintenance"


class WidgetType(str, Enum):
    """Widget types"""

    CHART = "chart"
    METRIC = "metric"
    TABLE = "table"
    TEXT = "text"
    IMAGE = "image"
    FILTER = "filter"
    CUSTOM = "custom"


class AnalyticsDashboard(BaseDocument):
    """
    Analytics dashboard model for managing analytics dashboards and widgets
    """

    # Basic information
    name = fields.StrField(required=True, help_text="Dashboard name")
    description = fields.StrField(help_text="Dashboard description")
    dashboard_type = fields.StrField(
        required=True, choices=DashboardType, help_text="Type of dashboard"
    )
    status = fields.StrField(
        choices=DashboardStatus,
        default=DashboardStatus.ACTIVE,
        help_text="Dashboard status",
    )

    # Dashboard configuration
    layout_config = fields.DictField(
        default=dict, help_text="Dashboard layout configuration"
    )
    theme_config = fields.DictField(
        default=dict, help_text="Dashboard theme configuration"
    )
    refresh_interval = fields.IntField(
        default=300, help_text="Refresh interval in seconds"
    )
    auto_refresh_enabled = fields.BoolField(
        default=True, help_text="Whether auto-refresh is enabled"
    )

    # Dashboard metadata
    tags = fields.ListField(fields.StrField(), default=list, help_text="Dashboard tags")
    categories = fields.ListField(
        fields.StrField(), default=list, help_text="Dashboard categories"
    )
    keywords = fields.ListField(
        fields.StrField(), default=list, help_text="Dashboard keywords"
    )

    # Access control
    owner_id = fields.ObjectIdField(required=True, help_text="Dashboard owner ID")
    is_public = fields.BoolField(default=False, help_text="Whether dashboard is public")
    is_shared = fields.BoolField(default=False, help_text="Whether dashboard is shared")
    shared_with = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Users dashboard is shared with"
    )
    permissions = fields.DictField(default=dict, help_text="Dashboard permissions")

    # Dashboard widgets
    widgets = fields.ListField(
        fields.DictField(), default=list, help_text="Dashboard widgets"
    )
    widget_count = fields.IntField(default=0, help_text="Number of widgets")

    # Dashboard settings
    settings = fields.DictField(default=dict, help_text="Dashboard settings")
    filters = fields.DictField(default=dict, help_text="Dashboard filters")
    date_range = fields.DictField(default=dict, help_text="Dashboard date range")
    timezone = fields.StrField(default="UTC", help_text="Dashboard timezone")

    # Performance metrics
    view_count = fields.IntField(default=0, help_text="Number of dashboard views")
    unique_viewers = fields.IntField(default=0, help_text="Number of unique viewers")
    last_viewed_at = fields.DateTimeField(help_text="Last view timestamp")
    average_view_duration = fields.FloatField(
        help_text="Average view duration in seconds"
    )

    # Dashboard analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "analytics_dashboards"
        indexes = [
            "name",
            "dashboard_type",
            "status",
            "owner_id",
            "is_public",
            "is_shared",
            "last_viewed_at",
            ("dashboard_type", "status"),
            ("owner_id", "status"),
            ("is_public", "status"),
            ("is_shared", "status"),
            ("status", "last_viewed_at"),
        ]

    def add_widget(self, widget: dict[str, Any]):
        """Add widget to dashboard"""
        self.widgets.append(widget)
        self.widget_count = len(self.widgets)

    def remove_widget(self, widget_index: int):
        """Remove widget from dashboard"""
        if 0 <= widget_index < len(self.widgets):
            del self.widgets[widget_index]
            self.widget_count = len(self.widgets)

    def update_widget(self, widget_index: int, widget: dict[str, Any]):
        """Update widget in dashboard"""
        if 0 <= widget_index < len(self.widgets):
            self.widgets[widget_index] = widget

    def get_widget(self, widget_index: int) -> dict[str, Any] | None:
        """Get widget from dashboard"""
        if 0 <= widget_index < len(self.widgets):
            return self.widgets[widget_index]
        return None

    def add_tag(self, tag: str):
        """Add dashboard tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove dashboard tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_category(self, category: str):
        """Add dashboard category"""
        if category not in self.categories:
            self.categories.append(category)

    def remove_category(self, category: str):
        """Remove dashboard category"""
        if category in self.categories:
            self.categories.remove(category)

    def add_keyword(self, keyword: str):
        """Add dashboard keyword"""
        if keyword not in self.keywords:
            self.keywords.append(keyword)

    def remove_keyword(self, keyword: str):
        """Remove dashboard keyword"""
        if keyword in self.keywords:
            self.keywords.remove(keyword)

    def share_with_user(self, user_id: ObjectId):
        """Share dashboard with user"""
        if user_id not in self.shared_with:
            self.shared_with.append(user_id)
        self.is_shared = True

    def unshare_with_user(self, user_id: ObjectId):
        """Unshare dashboard with user"""
        if user_id in self.shared_with:
            self.shared_with.remove(user_id)
        if not self.shared_with:
            self.is_shared = False

    def set_public(self, is_public: bool):
        """Set dashboard public status"""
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
        """Check if user can view dashboard"""
        if self.is_public:
            return True
        if user_id == self.owner_id:
            return True
        if user_id in self.shared_with:
            return True
        return self.has_permission(user_id, "view")

    def can_edit(self, user_id: ObjectId) -> bool:
        """Check if user can edit dashboard"""
        if user_id == self.owner_id:
            return True
        return self.has_permission(user_id, "edit")

    def can_share(self, user_id: ObjectId) -> bool:
        """Check if user can share dashboard"""
        if user_id == self.owner_id:
            return True
        return self.has_permission(user_id, "share")

    def can_delete(self, user_id: ObjectId) -> bool:
        """Check if user can delete dashboard"""
        return user_id == self.owner_id

    def set_setting(self, key: str, value: Any):
        """Set dashboard setting"""
        if not self.settings:
            self.settings = {}
        self.settings[key] = value

    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get dashboard setting"""
        return self.settings.get(key, default) if self.settings else default

    def set_filter(self, key: str, value: Any):
        """Set dashboard filter"""
        if not self.filters:
            self.filters = {}
        self.filters[key] = value

    def get_filter(self, key: str, default: Any = None) -> Any:
        """Get dashboard filter"""
        return self.filters.get(key, default) if self.filters else default

    def set_date_range(self, start_date: datetime, end_date: datetime):
        """Set dashboard date range"""
        self.date_range = {"start_date": start_date, "end_date": end_date}

    def get_date_range(self) -> dict[str, datetime]:
        """Get dashboard date range"""
        return self.date_range if self.date_range else {}

    def set_layout_config(self, key: str, value: Any):
        """Set layout configuration"""
        if not self.layout_config:
            self.layout_config = {}
        self.layout_config[key] = value

    def get_layout_config(self, key: str, default: Any = None) -> Any:
        """Get layout configuration"""
        return self.layout_config.get(key, default) if self.layout_config else default

    def set_theme_config(self, key: str, value: Any):
        """Set theme configuration"""
        if not self.theme_config:
            self.theme_config = {}
        self.theme_config[key] = value

    def get_theme_config(self, key: str, default: Any = None) -> Any:
        """Get theme configuration"""
        return self.theme_config.get(key, default) if self.theme_config else default

    def enable_auto_refresh(self, interval_seconds: int = 300):
        """Enable auto-refresh"""
        self.auto_refresh_enabled = True
        self.refresh_interval = interval_seconds

    def disable_auto_refresh(self):
        """Disable auto-refresh"""
        self.auto_refresh_enabled = False

    def increment_view_count(self):
        """Increment view count"""
        self.view_count += 1
        self.last_viewed_at = get_current_utc_datetime()

    def update_view_duration(self, duration_seconds: float):
        """Update average view duration"""
        if self.average_view_duration is None:
            self.average_view_duration = duration_seconds
        else:
            # Simple moving average
            self.average_view_duration = (
                self.average_view_duration + duration_seconds
            ) / 2

    def activate(self):
        """Activate dashboard"""
        self.status = DashboardStatus.ACTIVE

    def deactivate(self):
        """Deactivate dashboard"""
        self.status = DashboardStatus.INACTIVE

    def set_draft(self):
        """Set dashboard to draft status"""
        self.status = DashboardStatus.DRAFT

    def archive(self):
        """Archive dashboard"""
        self.status = DashboardStatus.ARCHIVED

    def set_maintenance(self):
        """Set dashboard to maintenance status"""
        self.status = DashboardStatus.MAINTENANCE

    def is_active(self) -> bool:
        """Check if dashboard is active"""
        return self.status == DashboardStatus.ACTIVE

    def is_draft(self) -> bool:
        """Check if dashboard is draft"""
        return self.status == DashboardStatus.DRAFT

    def is_archived(self) -> bool:
        """Check if dashboard is archived"""
        return self.status == DashboardStatus.ARCHIVED

    def is_in_maintenance(self) -> bool:
        """Check if dashboard is in maintenance"""
        return self.status == DashboardStatus.MAINTENANCE

    def is_executive_dashboard(self) -> bool:
        """Check if dashboard is executive type"""
        return self.dashboard_type == DashboardType.EXECUTIVE

    def is_operational_dashboard(self) -> bool:
        """Check if dashboard is operational type"""
        return self.dashboard_type == DashboardType.OPERATIONAL

    def is_technical_dashboard(self) -> bool:
        """Check if dashboard is technical type"""
        return self.dashboard_type == DashboardType.TECHNICAL

    def is_business_dashboard(self) -> bool:
        """Check if dashboard is business type"""
        return self.dashboard_type == DashboardType.BUSINESS

    def is_user_dashboard(self) -> bool:
        """Check if dashboard is user type"""
        return self.dashboard_type == DashboardType.USER

    def is_custom_dashboard(self) -> bool:
        """Check if dashboard is custom type"""
        return self.dashboard_type == DashboardType.CUSTOM

    def get_widgets_by_type(self, widget_type: str) -> list[dict[str, Any]]:
        """Get widgets by type"""
        return [widget for widget in self.widgets if widget.get("type") == widget_type]

    def get_widgets_by_category(self, category: str) -> list[dict[str, Any]]:
        """Get widgets by category"""
        return [widget for widget in self.widgets if widget.get("category") == category]

    def get_chart_widgets(self) -> list[dict[str, Any]]:
        """Get chart widgets"""
        return self.get_widgets_by_type(WidgetType.CHART)

    def get_metric_widgets(self) -> list[dict[str, Any]]:
        """Get metric widgets"""
        return self.get_widgets_by_type(WidgetType.METRIC)

    def get_table_widgets(self) -> list[dict[str, Any]]:
        """Get table widgets"""
        return self.get_widgets_by_type(WidgetType.TABLE)

    def get_filter_widgets(self) -> list[dict[str, Any]]:
        """Get filter widgets"""
        return self.get_widgets_by_type(WidgetType.FILTER)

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
            exclude_fields=['analytics_data', 'permissions', 'shared_with']
        )

        # Add computed fields
        data['is_active'] = self.is_active()
        data['is_draft'] = self.is_draft()
        data['is_archived'] = self.is_archived()
        data['is_in_maintenance'] = self.is_in_maintenance()
        data['is_executive_dashboard'] = self.is_executive_dashboard()
        data['is_operational_dashboard'] = self.is_operational_dashboard()
        data['is_technical_dashboard'] = self.is_technical_dashboard()
        data['is_business_dashboard'] = self.is_business_dashboard()
        data['is_user_dashboard'] = self.is_user_dashboard()
        data['is_custom_dashboard'] = self.is_custom_dashboard()
        data['shared_users_count'] = len(self.shared_with)

        return data
