from datetime import datetime
from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class AlertType(str, Enum):
    """Alert types"""

    THRESHOLD = "threshold"
    ANOMALY = "anomaly"
    TREND = "trend"
    PATTERN = "pattern"
    SYSTEM = "system"
    BUSINESS = "business"
    SECURITY = "security"
    PERFORMANCE = "performance"
    CUSTOM = "custom"


class AlertSeverity(str, Enum):
    """Alert severity levels"""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AlertStatus(str, Enum):
    """Alert status"""

    ACTIVE = "active"
    TRIGGERED = "triggered"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    SUPPRESSED = "suppressed"
    EXPIRED = "expired"


class AlertChannel(str, Enum):
    """Alert notification channels"""

    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    WEBHOOK = "webhook"
    SLACK = "slack"
    TEAMS = "teams"
    IN_APP = "in_app"
    DASHBOARD = "dashboard"


class AnalyticsAlert(BaseDocument):
    """
    Analytics alert model for managing alerts and notifications
    """

    # Basic information
    name = fields.StrField(required=True, help_text="Alert name")
    description = fields.StrField(help_text="Alert description")
    alert_type = fields.StrField(
        required=True, choices=AlertType, help_text="Type of alert"
    )
    severity = fields.StrField(
        required=True, choices=AlertSeverity, help_text="Alert severity"
    )
    status = fields.StrField(
        choices=AlertStatus, default=AlertStatus.ACTIVE, help_text="Alert status"
    )

    # Alert configuration
    alert_config = fields.DictField(default=dict, help_text="Alert configuration")
    condition_config = fields.DictField(
        default=dict, help_text="Condition configuration"
    )
    threshold_config = fields.DictField(
        default=dict, help_text="Threshold configuration"
    )
    evaluation_config = fields.DictField(
        default=dict, help_text="Evaluation configuration"
    )

    # Alert conditions
    conditions = fields.ListField(
        fields.DictField(), default=list, help_text="Alert conditions"
    )
    metric_name = fields.StrField(help_text="Metric name to monitor")
    metric_value = fields.FloatField(help_text="Current metric value")
    threshold_value = fields.FloatField(help_text="Threshold value")
    comparison_operator = fields.StrField(
        default="gt", help_text="Comparison operator (gt, lt, eq, ne)"
    )

    # Alert timing
    evaluation_interval = fields.IntField(
        default=300, help_text="Evaluation interval in seconds"
    )
    evaluation_window = fields.IntField(
        default=3600, help_text="Evaluation window in seconds"
    )
    cooldown_period = fields.IntField(
        default=1800, help_text="Cooldown period in seconds"
    )

    # Alert lifecycle
    created_at = fields.DateTimeField(
        default=get_current_utc_datetime, help_text="Creation timestamp"
    )
    first_triggered_at = fields.DateTimeField(help_text="First trigger timestamp")
    last_triggered_at = fields.DateTimeField(help_text="Last trigger timestamp")
    last_evaluated_at = fields.DateTimeField(help_text="Last evaluation timestamp")
    next_evaluation_at = fields.DateTimeField(help_text="Next evaluation timestamp")
    expires_at = fields.DateTimeField(help_text="Expiration timestamp")

    # Alert tracking
    trigger_count = fields.IntField(default=0, help_text="Number of times triggered")
    acknowledge_count = fields.IntField(
        default=0, help_text="Number of times acknowledged"
    )
    resolve_count = fields.IntField(default=0, help_text="Number of times resolved")
    suppression_count = fields.IntField(
        default=0, help_text="Number of times suppressed"
    )

    # Alert metadata
    tags = fields.ListField(fields.StrField(), default=list, help_text="Alert tags")
    labels = fields.DictField(default=dict, help_text="Alert labels")
    attributes = fields.DictField(default=dict, help_text="Alert attributes")

    # User management
    created_by = fields.ObjectIdField(help_text="User who created the alert")
    assigned_to = fields.ObjectIdField(help_text="User assigned to the alert")
    acknowledged_by = fields.ObjectIdField(help_text="User who acknowledged the alert")
    resolved_by = fields.ObjectIdField(help_text="User who resolved the alert")
    suppressed_by = fields.ObjectIdField(help_text="User who suppressed the alert")

    # Notification configuration
    notification_channels = fields.ListField(
        fields.StrField(), default=list, help_text="Notification channels"
    )
    notification_recipients = fields.ListField(
        fields.StrField(), default=list, help_text="Notification recipients"
    )
    notification_template = fields.StrField(help_text="Notification template")
    notification_config = fields.DictField(
        default=dict, help_text="Notification configuration"
    )

    # Alert actions
    actions = fields.ListField(
        fields.DictField(), default=list, help_text="Alert actions"
    )
    auto_resolve_enabled = fields.BoolField(
        default=False, help_text="Whether auto-resolve is enabled"
    )
    auto_resolve_condition = fields.DictField(
        default=dict, help_text="Auto-resolve condition"
    )
    escalation_enabled = fields.BoolField(
        default=False, help_text="Whether escalation is enabled"
    )
    escalation_config = fields.DictField(
        default=dict, help_text="Escalation configuration"
    )

    # Alert context
    context_data = fields.DictField(default=dict, help_text="Alert context data")
    related_entities = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Related entity IDs"
    )
    related_metrics = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Related metric IDs"
    )
    related_dashboards = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Related dashboard IDs"
    )

    # Alert analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "analytics_alerts"
        indexes = [
            "name",
            "alert_type",
            "severity",
            "status",
            "metric_name",
            "created_by",
            "assigned_to",
            "acknowledged_by",
            "resolved_by",
            "created_at",
            "first_triggered_at",
            "last_triggered_at",
            "last_evaluated_at",
            "next_evaluation_at",
            "expires_at",
            ("alert_type", "severity"),
            ("severity", "status"),
            ("status", "last_triggered_at"),
            ("metric_name", "status"),
            ("created_by", "created_at"),
            ("assigned_to", "status"),
        ]

    def add_condition(self, condition: dict[str, Any]):
        """Add alert condition"""
        self.conditions.append(condition)

    def remove_condition(self, condition_index: int):
        """Remove alert condition"""
        if 0 <= condition_index < len(self.conditions):
            del self.conditions[condition_index]

    def update_condition(self, condition_index: int, condition: dict[str, Any]):
        """Update alert condition"""
        if 0 <= condition_index < len(self.conditions):
            self.conditions[condition_index] = condition

    def set_alert_config(self, key: str, value: Any):
        """Set alert configuration"""
        if not self.alert_config:
            self.alert_config = {}
        self.alert_config[key] = value

    def get_alert_config(self, key: str, default: Any = None) -> Any:
        """Get alert configuration"""
        return self.alert_config.get(key, default) if self.alert_config else default

    def set_condition_config(self, key: str, value: Any):
        """Set condition configuration"""
        if not self.condition_config:
            self.condition_config = {}
        self.condition_config[key] = value

    def get_condition_config(self, key: str, default: Any = None) -> Any:
        """Get condition configuration"""
        return (
            self.condition_config.get(key, default)
            if self.condition_config
            else default
        )

    def set_threshold_config(self, key: str, value: Any):
        """Set threshold configuration"""
        if not self.threshold_config:
            self.threshold_config = {}
        self.threshold_config[key] = value

    def get_threshold_config(self, key: str, default: Any = None) -> Any:
        """Get threshold configuration"""
        return (
            self.threshold_config.get(key, default)
            if self.threshold_config
            else default
        )

    def set_evaluation_config(self, key: str, value: Any):
        """Set evaluation configuration"""
        if not self.evaluation_config:
            self.evaluation_config = {}
        self.evaluation_config[key] = value

    def get_evaluation_config(self, key: str, default: Any = None) -> Any:
        """Get evaluation configuration"""
        return (
            self.evaluation_config.get(key, default)
            if self.evaluation_config
            else default
        )

    def set_notification_config(self, key: str, value: Any):
        """Set notification configuration"""
        if not self.notification_config:
            self.notification_config = {}
        self.notification_config[key] = value

    def get_notification_config(self, key: str, default: Any = None) -> Any:
        """Get notification configuration"""
        return (
            self.notification_config.get(key, default)
            if self.notification_config
            else default
        )

    def add_notification_channel(self, channel: str):
        """Add notification channel"""
        if channel not in self.notification_channels:
            self.notification_channels.append(channel)

    def remove_notification_channel(self, channel: str):
        """Remove notification channel"""
        if channel in self.notification_channels:
            self.notification_channels.remove(channel)

    def add_notification_recipient(self, recipient: str):
        """Add notification recipient"""
        if recipient not in self.notification_recipients:
            self.notification_recipients.append(recipient)

    def remove_notification_recipient(self, recipient: str):
        """Remove notification recipient"""
        if recipient in self.notification_recipients:
            self.notification_recipients.remove(recipient)

    def add_action(self, action: dict[str, Any]):
        """Add alert action"""
        self.actions.append(action)

    def remove_action(self, action_index: int):
        """Remove alert action"""
        if 0 <= action_index < len(self.actions):
            del self.actions[action_index]

    def add_tag(self, tag: str):
        """Add alert tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove alert tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def set_label(self, key: str, value: Any):
        """Set alert label"""
        if not self.labels:
            self.labels = {}
        self.labels[key] = value

    def get_label(self, key: str, default: Any = None) -> Any:
        """Get alert label"""
        return self.labels.get(key, default) if self.labels else default

    def set_attribute(self, key: str, value: Any):
        """Set alert attribute"""
        if not self.attributes:
            self.attributes = {}
        self.attributes[key] = value

    def get_attribute(self, key: str, default: Any = None) -> Any:
        """Get alert attribute"""
        return self.attributes.get(key, default) if self.attributes else default

    def add_related_entity(self, entity_id: ObjectId):
        """Add related entity"""
        if entity_id not in self.related_entities:
            self.related_entities.append(entity_id)

    def remove_related_entity(self, entity_id: ObjectId):
        """Remove related entity"""
        if entity_id in self.related_entities:
            self.related_entities.remove(entity_id)

    def add_related_metric(self, metric_id: ObjectId):
        """Add related metric"""
        if metric_id not in self.related_metrics:
            self.related_metrics.append(metric_id)

    def remove_related_metric(self, metric_id: ObjectId):
        """Remove related metric"""
        if metric_id in self.related_metrics:
            self.related_metrics.remove(metric_id)

    def add_related_dashboard(self, dashboard_id: ObjectId):
        """Add related dashboard"""
        if dashboard_id not in self.related_dashboards:
            self.related_dashboards.append(dashboard_id)

    def remove_related_dashboard(self, dashboard_id: ObjectId):
        """Remove related dashboard"""
        if dashboard_id in self.related_dashboards:
            self.related_dashboards.remove(dashboard_id)

    def set_context_data(self, key: str, value: Any):
        """Set context data"""
        if not self.context_data:
            self.context_data = {}
        self.context_data[key] = value

    def get_context_data(self, key: str, default: Any = None) -> Any:
        """Get context data"""
        return self.context_data.get(key, default) if self.context_data else default

    def assign_to_user(self, user_id: ObjectId):
        """Assign alert to user"""
        self.assigned_to = user_id

    def trigger(self, metric_value: float | None = None):
        """Trigger the alert"""
        self.status = AlertStatus.TRIGGERED
        self.trigger_count += 1
        self.last_triggered_at = get_current_utc_datetime()

        if metric_value is not None:
            self.metric_value = metric_value

        if not self.first_triggered_at:
            self.first_triggered_at = self.last_triggered_at

    def acknowledge(self, user_id: ObjectId):
        """Acknowledge the alert"""
        self.status = AlertStatus.ACKNOWLEDGED
        self.acknowledge_count += 1
        self.acknowledged_by = user_id

    def resolve(self, user_id: ObjectId):
        """Resolve the alert"""
        self.status = AlertStatus.RESOLVED
        self.resolve_count += 1
        self.resolved_by = user_id

    def suppress(self, user_id: ObjectId):
        """Suppress the alert"""
        self.status = AlertStatus.SUPPRESSED
        self.suppression_count += 1
        self.suppressed_by = user_id

    def expire(self):
        """Expire the alert"""
        self.status = AlertStatus.EXPIRED

    def activate(self):
        """Activate the alert"""
        self.status = AlertStatus.ACTIVE

    def evaluate_condition(self, current_value: float) -> bool:
        """Evaluate alert condition"""
        comparisons = {
            "gt": lambda: current_value > self.threshold_value,
            "lt": lambda: current_value < self.threshold_value,
            "eq": lambda: current_value == self.threshold_value,
            "ne": lambda: current_value != self.threshold_value,
            "gte": lambda: current_value >= self.threshold_value,
            "lte": lambda: current_value <= self.threshold_value,
        }
        return comparisons.get(self.comparison_operator, lambda: False)()

    def is_due_for_evaluation(self) -> bool:
        """Check if alert is due for evaluation"""
        if not self.next_evaluation_at:
            return True
        return get_current_utc_datetime() >= self.next_evaluation_at

    def schedule_next_evaluation(self):
        """Schedule next evaluation"""
        self.next_evaluation_at = get_current_utc_datetime() + datetime.timedelta(
            seconds=self.evaluation_interval
        )
        self.last_evaluated_at = get_current_utc_datetime()

    def is_in_cooldown(self) -> bool:
        """Check if alert is in cooldown period"""
        if not self.last_triggered_at:
            return False

        cooldown_end = self.last_triggered_at + datetime.timedelta(
            seconds=self.cooldown_period
        )
        return get_current_utc_datetime() < cooldown_end

    def is_expired(self) -> bool:
        """Check if alert has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def is_active(self) -> bool:
        """Check if alert is active"""
        return self.status == AlertStatus.ACTIVE

    def is_triggered(self) -> bool:
        """Check if alert is triggered"""
        return self.status == AlertStatus.TRIGGERED

    def is_acknowledged(self) -> bool:
        """Check if alert is acknowledged"""
        return self.status == AlertStatus.ACKNOWLEDGED

    def is_resolved(self) -> bool:
        """Check if alert is resolved"""
        return self.status == AlertStatus.RESOLVED

    def is_suppressed(self) -> bool:
        """Check if alert is suppressed"""
        return self.status == AlertStatus.SUPPRESSED

    def is_high_severity(self) -> bool:
        """Check if alert is high severity"""
        return self.severity in [AlertSeverity.HIGH, AlertSeverity.CRITICAL]

    def is_critical(self) -> bool:
        """Check if alert is critical"""
        return self.severity == AlertSeverity.CRITICAL

    def is_threshold_alert(self) -> bool:
        """Check if alert is threshold type"""
        return self.alert_type == AlertType.THRESHOLD

    def is_anomaly_alert(self) -> bool:
        """Check if alert is anomaly type"""
        return self.alert_type == AlertType.ANOMALY

    def is_trend_alert(self) -> bool:
        """Check if alert is trend type"""
        return self.alert_type == AlertType.TREND

    def is_pattern_alert(self) -> bool:
        """Check if alert is pattern type"""
        return self.alert_type == AlertType.PATTERN

    def is_system_alert(self) -> bool:
        """Check if alert is system type"""
        return self.alert_type == AlertType.SYSTEM

    def is_business_alert(self) -> bool:
        """Check if alert is business type"""
        return self.alert_type == AlertType.BUSINESS

    def is_security_alert(self) -> bool:
        """Check if alert is security type"""
        return self.alert_type == AlertType.SECURITY

    def is_performance_alert(self) -> bool:
        """Check if alert is performance type"""
        return self.alert_type == AlertType.PERFORMANCE

    def is_custom_alert(self) -> bool:
        """Check if alert is custom type"""
        return self.alert_type == AlertType.CUSTOM

    def get_age_days(self) -> int:
        """Get alert age in days"""
        return int(
            (get_current_utc_datetime() - self.created_at).total_seconds() / 86400
        )

    def get_age_hours(self) -> int:
        """Get alert age in hours"""
        return int(
            (get_current_utc_datetime() - self.created_at).total_seconds() / 3600
        )

    def get_time_since_last_trigger(self) -> int | None:
        """Get time since last trigger in seconds"""
        if not self.last_triggered_at:
            return None
        return int(
            (get_current_utc_datetime() - self.last_triggered_at).total_seconds()
        )

    def enable_auto_resolve(self, condition: dict[str, Any]):
        """Enable auto-resolve"""
        self.auto_resolve_enabled = True
        self.auto_resolve_condition = condition

    def disable_auto_resolve(self):
        """Disable auto-resolve"""
        self.auto_resolve_enabled = False
        self.auto_resolve_condition = {}

    def enable_escalation(self, config: dict[str, Any]):
        """Enable escalation"""
        self.escalation_enabled = True
        self.escalation_config = config

    def disable_escalation(self):
        """Disable escalation"""
        self.escalation_enabled = False
        self.escalation_config = {}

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
                'notification_recipients',
                'escalation_config',
                'auto_resolve_condition',
            ]
        )

        # Add computed fields
        data['is_active'] = self.is_active()
        data['is_triggered'] = self.is_triggered()
        data['is_acknowledged'] = self.is_acknowledged()
        data['is_resolved'] = self.is_resolved()
        data['is_suppressed'] = self.is_suppressed()
        data['is_high_severity'] = self.is_high_severity()
        data['is_critical'] = self.is_critical()
        data['is_threshold_alert'] = self.is_threshold_alert()
        data['is_anomaly_alert'] = self.is_anomaly_alert()
        data['is_trend_alert'] = self.is_trend_alert()
        data['is_pattern_alert'] = self.is_pattern_alert()
        data['is_system_alert'] = self.is_system_alert()
        data['is_business_alert'] = self.is_business_alert()
        data['is_security_alert'] = self.is_security_alert()
        data['is_performance_alert'] = self.is_performance_alert()
        data['is_custom_alert'] = self.is_custom_alert()
        data['is_expired'] = self.is_expired()
        data['is_due_for_evaluation'] = self.is_due_for_evaluation()
        data['is_in_cooldown'] = self.is_in_cooldown()
        data['age_days'] = self.get_age_days()
        data['age_hours'] = self.get_age_hours()
        data['time_since_last_trigger'] = self.get_time_since_last_trigger()

        return data
