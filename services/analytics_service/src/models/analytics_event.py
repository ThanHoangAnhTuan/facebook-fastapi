from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class EventType(str, Enum):
    """Event types"""

    USER_ACTION = "user_action"
    SYSTEM_EVENT = "system_event"
    BUSINESS_EVENT = "business_event"
    PERFORMANCE_EVENT = "performance_event"
    SECURITY_EVENT = "security_event"
    ERROR_EVENT = "error_event"
    CUSTOM_EVENT = "custom_event"


class EventCategory(str, Enum):
    """Event categories"""

    AUTHENTICATION = "authentication"
    NAVIGATION = "navigation"
    CONTENT = "content"
    SOCIAL = "social"
    COMMERCE = "commerce"
    COMMUNICATION = "communication"
    MEDIA = "media"
    SEARCH = "search"
    NOTIFICATION = "notification"
    SYSTEM = "system"
    PERFORMANCE = "performance"
    SECURITY = "security"
    ERROR = "error"


class EventPriority(str, Enum):
    """Event priority"""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class AnalyticsEvent(BaseDocument):
    """
    Analytics event model for tracking user actions and system events
    """

    # Basic information
    event_id = fields.StrField(
        required=True, unique=True, help_text="Unique event identifier"
    )
    event_type = fields.StrField(
        required=True, choices=EventType, help_text="Type of event"
    )
    event_category = fields.StrField(
        required=True, choices=EventCategory, help_text="Event category"
    )
    event_name = fields.StrField(required=True, help_text="Event name")
    priority = fields.StrField(
        choices=EventPriority, default=EventPriority.NORMAL, help_text="Event priority"
    )

    # Event data
    event_data = fields.DictField(default=dict, help_text="Event data payload")
    event_metadata = fields.DictField(default=dict, help_text="Event metadata")
    event_context = fields.DictField(
        default=dict, help_text="Event context information"
    )

    # User information
    user_id = fields.ObjectIdField(help_text="User who triggered the event")
    session_id = fields.StrField(help_text="User session ID")
    user_agent = fields.StrField(help_text="User agent string")
    ip_address = fields.StrField(help_text="User IP address")

    # Device and platform information
    device_type = fields.StrField(help_text="Device type (mobile, desktop, tablet)")
    device_model = fields.StrField(help_text="Device model")
    platform = fields.StrField(help_text="Platform (web, ios, android)")
    browser = fields.StrField(help_text="Browser name and version")
    os = fields.StrField(help_text="Operating system")
    screen_resolution = fields.StrField(help_text="Screen resolution")

    # Geographic information
    country = fields.StrField(help_text="Country code")
    region = fields.StrField(help_text="Region/state")
    city = fields.StrField(help_text="City")
    timezone = fields.StrField(help_text="Timezone")
    latitude = fields.FloatField(help_text="Latitude")
    longitude = fields.FloatField(help_text="Longitude")

    # Application context
    app_version = fields.StrField(help_text="Application version")
    service_name = fields.StrField(help_text="Service name")
    service_version = fields.StrField(help_text="Service version")
    environment = fields.StrField(help_text="Environment (dev, staging, prod)")

    # Event timing
    timestamp = fields.DateTimeField(
        default=get_current_utc_datetime(), help_text="Event timestamp"
    )
    duration_ms = fields.IntField(help_text="Event duration in milliseconds")
    processing_time_ms = fields.IntField(help_text="Processing time in milliseconds")

    # Related entities
    related_entity_type = fields.StrField(help_text="Related entity type")
    related_entity_id = fields.ObjectIdField(help_text="Related entity ID")
    parent_event_id = fields.StrField(help_text="Parent event ID")
    child_events = fields.ListField(
        fields.StrField(), default=list, help_text="Child event IDs"
    )

    # Event properties
    properties = fields.DictField(default=dict, help_text="Event properties")
    tags = fields.ListField(fields.StrField(), default=list, help_text="Event tags")
    labels = fields.DictField(default=dict, help_text="Event labels")

    # Event status
    is_processed = fields.BoolField(
        default=False, help_text="Whether event has been processed"
    )
    is_archived = fields.BoolField(
        default=False, help_text="Whether event has been archived"
    )
    is_anomaly = fields.BoolField(
        default=False, help_text="Whether event is an anomaly"
    )
    confidence_score = fields.FloatField(help_text="Event confidence score")

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "analytics_events"
        indexes = [
            "event_id",
            "event_type",
            "event_category",
            "event_name",
            "priority",
            "user_id",
            "session_id",
            "timestamp",
            "device_type",
            "platform",
            "country",
            "service_name",
            "environment",
            "related_entity_type",
            "related_entity_id",
            "parent_event_id",
            "is_processed",
            "is_archived",
            "is_anomaly",
            ("event_type", "event_category"),
            ("user_id", "timestamp"),
            ("session_id", "timestamp"),
            ("service_name", "timestamp"),
            ("environment", "timestamp"),
            ("timestamp", "event_type"),
            ("is_processed", "timestamp"),
        ]

    def set_event_data(self, key: str, value: Any):
        """Set event data"""
        if not self.event_data:
            self.event_data = {}
        self.event_data[key] = value

    def get_event_data(self, key: str, default: Any = None) -> Any:
        """Get event data"""
        return self.event_data.get(key, default) if self.event_data else default

    def set_event_metadata(self, key: str, value: Any):
        """Set event metadata"""
        if not self.event_metadata:
            self.event_metadata = {}
        self.event_metadata[key] = value

    def get_event_metadata(self, key: str, default: Any = None) -> Any:
        """Get event metadata"""
        return self.event_metadata.get(key, default) if self.event_metadata else default

    def set_event_context(self, key: str, value: Any):
        """Set event context"""
        if not self.event_context:
            self.event_context = {}
        self.event_context[key] = value

    def get_event_context(self, key: str, default: Any = None) -> Any:
        """Get event context"""
        return self.event_context.get(key, default) if self.event_context else default

    def set_property(self, key: str, value: Any):
        """Set event property"""
        if not self.properties:
            self.properties = {}
        self.properties[key] = value

    def get_property(self, key: str, default: Any = None) -> Any:
        """Get event property"""
        return self.properties.get(key, default) if self.properties else default

    def set_label(self, key: str, value: Any):
        """Set event label"""
        if not self.labels:
            self.labels = {}
        self.labels[key] = value

    def get_label(self, key: str, default: Any = None) -> Any:
        """Get event label"""
        return self.labels.get(key, default) if self.labels else default

    def add_tag(self, tag: str):
        """Add event tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove event tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_child_event(self, child_event_id: str):
        """Add child event"""
        if child_event_id not in self.child_events:
            self.child_events.append(child_event_id)

    def remove_child_event(self, child_event_id: str):
        """Remove child event"""
        if child_event_id in self.child_events:
            self.child_events.remove(child_event_id)

    def set_geographic_location(
        self,
        latitude: float,
        longitude: float,
        country: str | None = None,
        region: str | None = None,
        city: str | None = None,
        timezone: str | None = None,
    ):
        """Set geographic location"""
        self.latitude = latitude
        self.longitude = longitude
        self.country = country
        self.region = region
        self.city = city
        self.timezone = timezone

    def set_device_info(
        self,
        device_type: str,
        device_model: str | None = None,
        platform: str | None = None,
        browser: str | None = None,
        os: str | None = None,
        screen_resolution: str | None = None,
    ):
        """Set device information"""
        self.device_type = device_type
        self.device_model = device_model
        self.platform = platform
        self.browser = browser
        self.os = os
        self.screen_resolution = screen_resolution

    def set_application_context(
        self,
        app_version: str,
        service_name: str,
        service_version: str | None = None,
        environment: str | None = None,
    ):
        """Set application context"""
        self.app_version = app_version
        self.service_name = service_name
        self.service_version = service_version
        self.environment = environment

    def set_related_entity(self, entity_type: str, entity_id: ObjectId):
        """Set related entity"""
        self.related_entity_type = entity_type
        self.related_entity_id = entity_id

    def set_parent_event(self, parent_event_id: str):
        """Set parent event"""
        self.parent_event_id = parent_event_id

    def mark_as_processed(self):
        """Mark event as processed"""
        self.is_processed = True

    def mark_as_archived(self):
        """Mark event as archived"""
        self.is_archived = True

    def mark_as_anomaly(self, confidence_score: float | None = None):
        """Mark event as anomaly"""
        self.is_anomaly = True
        if confidence_score is not None:
            self.confidence_score = confidence_score

    def set_duration(self, duration_ms: int):
        """Set event duration"""
        self.duration_ms = duration_ms

    def set_processing_time(self, processing_time_ms: int):
        """Set processing time"""
        self.processing_time_ms = processing_time_ms

    def is_user_action(self) -> bool:
        """Check if event is user action"""
        return self.event_type == EventType.USER_ACTION

    def is_system_event(self) -> bool:
        """Check if event is system event"""
        return self.event_type == EventType.SYSTEM_EVENT

    def is_business_event(self) -> bool:
        """Check if event is business event"""
        return self.event_type == EventType.BUSINESS_EVENT

    def is_performance_event(self) -> bool:
        """Check if event is performance event"""
        return self.event_type == EventType.PERFORMANCE_EVENT

    def is_security_event(self) -> bool:
        """Check if event is security event"""
        return self.event_type == EventType.SECURITY_EVENT

    def is_error_event(self) -> bool:
        """Check if event is error event"""
        return self.event_type == EventType.ERROR_EVENT

    def is_custom_event(self) -> bool:
        """Check if event is custom event"""
        return self.event_type == EventType.CUSTOM_EVENT

    def is_high_priority(self) -> bool:
        """Check if event is high priority"""
        return self.priority in [EventPriority.HIGH, EventPriority.CRITICAL]

    def is_critical(self) -> bool:
        """Check if event is critical"""
        return self.priority == EventPriority.CRITICAL

    def get_age_seconds(self) -> int:
        """Get event age in seconds"""
        return int((get_current_utc_datetime() - self.timestamp).total_seconds())

    def get_age_minutes(self) -> int:
        """Get event age in minutes"""
        return int((get_current_utc_datetime() - self.timestamp).total_seconds() / 60)

    def get_age_hours(self) -> int:
        """Get event age in hours"""
        return int((get_current_utc_datetime() - self.timestamp).total_seconds() / 3600)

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
            exclude_fields=['analytics_data', 'ip_address', 'user_agent']
        )

        # Add computed fields
        data['is_user_action'] = self.is_user_action()
        data['is_system_event'] = self.is_system_event()
        data['is_business_event'] = self.is_business_event()
        data['is_performance_event'] = self.is_performance_event()
        data['is_security_event'] = self.is_security_event()
        data['is_error_event'] = self.is_error_event()
        data['is_custom_event'] = self.is_custom_event()
        data['is_high_priority'] = self.is_high_priority()
        data['is_critical'] = self.is_critical()
        data['age_seconds'] = self.get_age_seconds()
        data['age_minutes'] = self.get_age_minutes()
        data['age_hours'] = self.get_age_hours()

        return data
