from datetime import datetime
from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class OperationType(str, Enum):
    """Operation types"""

    USER_MANAGEMENT = "user_management"
    ROLE_MANAGEMENT = "role_management"
    PERMISSION_MANAGEMENT = "permission_management"
    SYSTEM_CONFIG = "system_config"
    DATA_MANAGEMENT = "data_management"
    BACKUP_RESTORE = "backup_restore"
    SECURITY = "security"
    MONITORING = "monitoring"
    MAINTENANCE = "maintenance"
    CUSTOM = "custom"


class OperationStatus(str, Enum):
    """Operation status"""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


class OperationPriority(str, Enum):
    """Operation priority"""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class AdminOperation(BaseDocument):
    """
    Admin operation model for managing administrative operations and tasks
    """

    # Basic information
    name = fields.StrField(required=True, help_text="Operation name")
    description = fields.StrField(help_text="Operation description")
    operation_type = fields.StrField(
        required=True, choices=OperationType, help_text="Type of operation"
    )
    status = fields.StrField(
        choices=OperationStatus,
        default=OperationStatus.PENDING,
        help_text="Operation status",
    )
    priority = fields.StrField(
        choices=OperationPriority,
        default=OperationPriority.NORMAL,
        help_text="Operation priority",
    )

    # Operation configuration
    operation_config = fields.DictField(
        default=dict, help_text="Operation configuration"
    )
    parameters = fields.DictField(default=dict, help_text="Operation parameters")
    input_data = fields.DictField(default=dict, help_text="Input data")
    output_data = fields.DictField(default=dict, help_text="Output data")

    # Operation execution
    started_at = fields.DateTimeField(help_text="Start timestamp")
    completed_at = fields.DateTimeField(help_text="Completion timestamp")
    duration_ms = fields.IntField(help_text="Operation duration in milliseconds")
    progress_percentage = fields.FloatField(
        default=0.0, help_text="Progress percentage (0-100)"
    )

    # Operation management
    created_by = fields.ObjectIdField(
        required=True, help_text="User who created the operation"
    )
    assigned_to = fields.ObjectIdField(help_text="User assigned to the operation")
    executed_by = fields.ObjectIdField(help_text="User who executed the operation")
    approved_by = fields.ObjectIdField(help_text="User who approved the operation")

    # Operation scheduling
    scheduled_at = fields.DateTimeField(help_text="Scheduled execution timestamp")
    is_scheduled = fields.BoolField(
        default=False, help_text="Whether operation is scheduled"
    )
    is_recurring = fields.BoolField(
        default=False, help_text="Whether operation is recurring"
    )
    recurrence_config = fields.DictField(
        default=dict, help_text="Recurrence configuration"
    )

    # Operation constraints
    timeout_seconds = fields.IntField(
        default=3600, help_text="Operation timeout in seconds"
    )
    max_retries = fields.IntField(default=3, help_text="Maximum number of retries")
    retry_count = fields.IntField(default=0, help_text="Current retry count")
    retry_delay_seconds = fields.IntField(
        default=60, help_text="Delay between retries in seconds"
    )

    # Operation dependencies
    dependencies = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Dependent operation IDs"
    )
    dependent_operations = fields.ListField(
        fields.ObjectIdField(),
        default=list,
        help_text="Operations that depend on this one",
    )
    prerequisite_operations = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Prerequisite operation IDs"
    )

    # Operation results
    result_code = fields.StrField(help_text="Result code")
    result_message = fields.StrField(help_text="Result message")
    error_message = fields.StrField(help_text="Error message if failed")
    error_code = fields.StrField(help_text="Error code if failed")
    error_details = fields.DictField(default=dict, help_text="Error details")

    # Operation metadata
    tags = fields.ListField(fields.StrField(), default=list, help_text="Operation tags")
    categories = fields.ListField(
        fields.StrField(), default=list, help_text="Operation categories"
    )
    attributes = fields.DictField(default=dict, help_text="Operation attributes")

    # Operation context
    context = fields.DictField(default=dict, help_text="Operation context")
    environment = fields.StrField(help_text="Environment")
    service_name = fields.StrField(help_text="Service name")
    resource_type = fields.StrField(help_text="Resource type")
    resource_id = fields.ObjectIdField(help_text="Resource ID")

    # Operation security
    requires_approval = fields.BoolField(
        default=False, help_text="Whether operation requires approval"
    )
    approval_required_by = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Users who can approve"
    )
    is_sensitive = fields.BoolField(
        default=False, help_text="Whether operation is sensitive"
    )
    security_level = fields.IntField(default=1, help_text="Security level (1-10)")

    # Operation monitoring
    is_monitored = fields.BoolField(
        default=False, help_text="Whether operation is monitored"
    )
    monitoring_config = fields.DictField(
        default=dict, help_text="Monitoring configuration"
    )
    alert_thresholds = fields.DictField(default=dict, help_text="Alert thresholds")

    # Operation analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "admin_operations"
        indexes = [
            "name",
            "operation_type",
            "status",
            "priority",
            "created_by",
            "assigned_to",
            "executed_by",
            "approved_by",
            "started_at",
            "completed_at",
            "scheduled_at",
            "is_scheduled",
            "is_recurring",
            "requires_approval",
            "is_sensitive",
            "security_level",
            "environment",
            "service_name",
            "resource_type",
            "resource_id",
            ("operation_type", "status"),
            ("status", "priority"),
            ("created_by", "status"),
            ("assigned_to", "status"),
            ("is_scheduled", "scheduled_at"),
            ("requires_approval", "status"),
            ("is_sensitive", "security_level"),
        ]

    def set_operation_config(self, key: str, value: Any):
        """Set operation configuration"""
        if not self.operation_config:
            self.operation_config = {}
        self.operation_config[key] = value

    def get_operation_config(self, key: str, default: Any = None) -> Any:
        """Get operation configuration"""
        return (
            self.operation_config.get(key, default)
            if self.operation_config
            else default
        )

    def set_parameter(self, key: str, value: Any):
        """Set operation parameter"""
        if not self.parameters:
            self.parameters = {}
        self.parameters[key] = value

    def get_parameter(self, key: str, default: Any = None) -> Any:
        """Get operation parameter"""
        return self.parameters.get(key, default) if self.parameters else default

    def set_input_data(self, key: str, value: Any):
        """Set input data"""
        if not self.input_data:
            self.input_data = {}
        self.input_data[key] = value

    def get_input_data(self, key: str, default: Any = None) -> Any:
        """Get input data"""
        return self.input_data.get(key, default) if self.input_data else default

    def set_output_data(self, key: str, value: Any):
        """Set output data"""
        if not self.output_data:
            self.output_data = {}
        self.output_data[key] = value

    def get_output_data(self, key: str, default: Any = None) -> Any:
        """Get output data"""
        return self.output_data.get(key, default) if self.output_data else default

    def start_operation(self, executed_by: ObjectId = None):
        """Start operation"""
        self.status = OperationStatus.RUNNING
        self.started_at = get_current_utc_datetime()
        if executed_by:
            self.executed_by = executed_by

    def complete_operation(
        self, result_code: str | None = None, result_message: str | None = None
    ):
        """Complete operation"""
        self.status = OperationStatus.COMPLETED
        self.completed_at = get_current_utc_datetime()
        self.result_code = result_code
        self.result_message = result_message

        # Calculate duration
        if self.started_at:
            duration = self.completed_at - self.started_at
            self.duration_ms = int(duration.total_seconds() * 1000)

        self.progress_percentage = 100.0

    def fail_operation(
        self,
        error_message: str,
        error_code: str | None = None,
        error_details: dict[str, Any] | None = None,
    ):
        """Fail operation"""
        self.status = OperationStatus.FAILED
        self.completed_at = get_current_utc_datetime()
        self.error_message = error_message
        self.error_code = error_code
        if error_details:
            self.error_details = error_details

        # Calculate duration
        if self.started_at:
            duration = self.completed_at - self.started_at
            self.duration_ms = int(duration.total_seconds() * 1000)

    def cancel_operation(self):
        """Cancel operation"""
        self.status = OperationStatus.CANCELLED
        self.completed_at = get_current_utc_datetime()

        # Calculate duration
        if self.started_at:
            duration = self.completed_at - self.started_at
            self.duration_ms = int(duration.total_seconds() * 1000)

    def timeout_operation(self):
        """Timeout operation"""
        self.status = OperationStatus.TIMEOUT
        self.completed_at = get_current_utc_datetime()

        # Calculate duration
        if self.started_at:
            duration = self.completed_at - self.started_at
            self.duration_ms = int(duration.total_seconds() * 1000)

    def update_progress(self, percentage: float):
        """Update operation progress"""
        self.progress_percentage = max(0.0, min(100.0, percentage))

    def increment_retry_count(self):
        """Increment retry count"""
        self.retry_count += 1

    def can_retry(self) -> bool:
        """Check if operation can be retried"""
        return self.retry_count < self.max_retries

    def reset_retry_count(self):
        """Reset retry count"""
        self.retry_count = 0

    def add_dependency(self, operation_id: ObjectId):
        """Add operation dependency"""
        if operation_id not in self.dependencies:
            self.dependencies.append(operation_id)

    def remove_dependency(self, operation_id: ObjectId):
        """Remove operation dependency"""
        if operation_id in self.dependencies:
            self.dependencies.remove(operation_id)

    def has_dependency(self, operation_id: ObjectId) -> bool:
        """Check if operation has dependency"""
        return operation_id in self.dependencies

    def add_dependent_operation(self, operation_id: ObjectId):
        """Add dependent operation"""
        if operation_id not in self.dependent_operations:
            self.dependent_operations.append(operation_id)

    def remove_dependent_operation(self, operation_id: ObjectId):
        """Remove dependent operation"""
        if operation_id in self.dependent_operations:
            self.dependent_operations.remove(operation_id)

    def add_prerequisite_operation(self, operation_id: ObjectId):
        """Add prerequisite operation"""
        if operation_id not in self.prerequisite_operations:
            self.prerequisite_operations.append(operation_id)

    def remove_prerequisite_operation(self, operation_id: ObjectId):
        """Remove prerequisite operation"""
        if operation_id in self.prerequisite_operations:
            self.prerequisite_operations.remove(operation_id)

    def schedule_operation(self, scheduled_at: datetime):
        """Schedule operation"""
        self.is_scheduled = True
        self.scheduled_at = scheduled_at

    def unschedule_operation(self):
        """Unschedule operation"""
        self.is_scheduled = False
        self.scheduled_at = None

    def is_due_for_execution(self) -> bool:
        """Check if operation is due for execution"""
        if not self.is_scheduled or not self.scheduled_at:
            return False
        return get_current_utc_datetime() >= self.scheduled_at

    def set_recurrence(self, config: dict[str, Any]):
        """Set recurrence configuration"""
        self.is_recurring = True
        self.recurrence_config = config

    def remove_recurrence(self):
        """Remove recurrence"""
        self.is_recurring = False
        self.recurrence_config = {}

    def assign_to_user(self, user_id: ObjectId):
        """Assign operation to user"""
        self.assigned_to = user_id

    def approve_operation(self, approver_id: ObjectId):
        """Approve operation"""
        self.approved_by = approver_id

    def add_approver(self, user_id: ObjectId):
        """Add approval user"""
        if user_id not in self.approval_required_by:
            self.approval_required_by.append(user_id)

    def remove_approver(self, user_id: ObjectId):
        """Remove approval user"""
        if user_id in self.approval_required_by:
            self.approval_required_by.remove(user_id)

    def can_be_approved_by(self, user_id: ObjectId) -> bool:
        """Check if operation can be approved by user"""
        return user_id in self.approval_required_by

    def add_tag(self, tag: str):
        """Add operation tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove operation tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_category(self, category: str):
        """Add operation category"""
        if category not in self.categories:
            self.categories.append(category)

    def remove_category(self, category: str):
        """Remove operation category"""
        if category in self.categories:
            self.categories.remove(category)

    def set_attribute(self, key: str, value: Any):
        """Set operation attribute"""
        if not self.attributes:
            self.attributes = {}
        self.attributes[key] = value

    def get_attribute(self, key: str, default: Any = None) -> Any:
        """Get operation attribute"""
        return self.attributes.get(key, default) if self.attributes else default

    def set_context(self, key: str, value: Any):
        """Set operation context"""
        if not self.context:
            self.context = {}
        self.context[key] = value

    def get_context(self, key: str, default: Any = None) -> Any:
        """Get operation context"""
        return self.context.get(key, default) if self.context else default

    def set_security_level(self, level: int):
        """Set security level"""
        self.security_level = max(1, min(10, level))

    def enable_monitoring(self, config: dict[str, Any]):
        """Enable monitoring"""
        self.is_monitored = True
        self.monitoring_config = config

    def disable_monitoring(self):
        """Disable monitoring"""
        self.is_monitored = False
        self.monitoring_config = {}

    def set_alert_threshold(self, key: str, value: Any):
        """Set alert threshold"""
        if not self.alert_thresholds:
            self.alert_thresholds = {}
        self.alert_thresholds[key] = value

    def get_alert_threshold(self, key: str, default: Any = None) -> Any:
        """Get alert threshold"""
        return (
            self.alert_thresholds.get(key, default)
            if self.alert_thresholds
            else default
        )

    def is_pending(self) -> bool:
        """Check if operation is pending"""
        return self.status == OperationStatus.PENDING

    def is_running(self) -> bool:
        """Check if operation is running"""
        return self.status == OperationStatus.RUNNING

    def is_completed(self) -> bool:
        """Check if operation is completed"""
        return self.status == OperationStatus.COMPLETED

    def is_failed(self) -> bool:
        """Check if operation failed"""
        return self.status == OperationStatus.FAILED

    def is_cancelled(self) -> bool:
        """Check if operation is cancelled"""
        return self.status == OperationStatus.CANCELLED

    def is_timeout(self) -> bool:
        """Check if operation timed out"""
        return self.status == OperationStatus.TIMEOUT

    def is_high_priority(self) -> bool:
        """Check if operation is high priority"""
        return self.priority in [OperationPriority.HIGH, OperationPriority.CRITICAL]

    def is_critical(self) -> bool:
        """Check if operation is critical"""
        return self.priority == OperationPriority.CRITICAL

    def is_user_management_operation(self) -> bool:
        """Check if operation is user management type"""
        return self.operation_type == OperationType.USER_MANAGEMENT

    def is_role_management_operation(self) -> bool:
        """Check if operation is role management type"""
        return self.operation_type == OperationType.ROLE_MANAGEMENT

    def is_permission_management_operation(self) -> bool:
        """Check if operation is permission management type"""
        return self.operation_type == OperationType.PERMISSION_MANAGEMENT

    def is_system_config_operation(self) -> bool:
        """Check if operation is system config type"""
        return self.operation_type == OperationType.SYSTEM_CONFIG

    def is_data_management_operation(self) -> bool:
        """Check if operation is data management type"""
        return self.operation_type == OperationType.DATA_MANAGEMENT

    def is_backup_restore_operation(self) -> bool:
        """Check if operation is backup restore type"""
        return self.operation_type == OperationType.BACKUP_RESTORE

    def is_security_operation(self) -> bool:
        """Check if operation is security type"""
        return self.operation_type == OperationType.SECURITY

    def is_monitoring_operation(self) -> bool:
        """Check if operation is monitoring type"""
        return self.operation_type == OperationType.MONITORING

    def is_maintenance_operation(self) -> bool:
        """Check if operation is maintenance type"""
        return self.operation_type == OperationType.MAINTENANCE

    def is_custom_operation(self) -> bool:
        """Check if operation is custom type"""
        return self.operation_type == OperationType.CUSTOM

    def get_duration_seconds(self) -> float:
        """Get operation duration in seconds"""
        if self.duration_ms:
            return self.duration_ms / 1000.0
        return 0.0

    def get_age_seconds(self) -> int:
        """Get operation age in seconds"""
        return int((get_current_utc_datetime() - self.created_at).total_seconds())

    def get_age_minutes(self) -> int:
        """Get operation age in minutes"""
        return int((get_current_utc_datetime() - self.created_at).total_seconds() / 60)

    def get_age_hours(self) -> int:
        """Get operation age in hours"""
        return int(
            (get_current_utc_datetime() - self.created_at).total_seconds() / 3600
        )

    def get_age_days(self) -> int:
        """Get operation age in days"""
        return int(
            (get_current_utc_datetime() - self.created_at).total_seconds() / 86400
        )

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
                'monitoring_config',
                'alert_thresholds',
                'approval_required_by',
                'error_details',
            ]
        )

        # Add computed fields
        data['is_pending'] = self.is_pending()
        data['is_running'] = self.is_running()
        data['is_completed'] = self.is_completed()
        data['is_failed'] = self.is_failed()
        data['is_cancelled'] = self.is_cancelled()
        data['is_timeout'] = self.is_timeout()
        data['is_high_priority'] = self.is_high_priority()
        data['is_critical'] = self.is_critical()
        data['is_user_management_operation'] = self.is_user_management_operation()
        data['is_role_management_operation'] = self.is_role_management_operation()
        data['is_permission_management_operation'] = (
            self.is_permission_management_operation()
        )
        data['is_system_config_operation'] = self.is_system_config_operation()
        data['is_data_management_operation'] = self.is_data_management_operation()
        data['is_backup_restore_operation'] = self.is_backup_restore_operation()
        data['is_security_operation'] = self.is_security_operation()
        data['is_monitoring_operation'] = self.is_monitoring_operation()
        data['is_maintenance_operation'] = self.is_maintenance_operation()
        data['is_custom_operation'] = self.is_custom_operation()
        data['is_due_for_execution'] = self.is_due_for_execution()
        data['can_retry'] = self.can_retry()
        data['duration_seconds'] = self.get_duration_seconds()
        data['age_seconds'] = self.get_age_seconds()
        data['age_minutes'] = self.get_age_minutes()
        data['age_hours'] = self.get_age_hours()
        data['age_days'] = self.get_age_days()
        data['dependencies_count'] = len(self.dependencies)
        data['dependent_operations_count'] = len(self.dependent_operations)
        data['prerequisite_operations_count'] = len(self.prerequisite_operations)
        data['approvers_count'] = len(self.approval_required_by)

        return data
