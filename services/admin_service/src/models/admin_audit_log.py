from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class AuditAction(str, Enum):
    """Audit action types"""

    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    LOGOUT = "logout"
    LOGIN_FAILED = "login_failed"
    PASSWORD_CHANGE = "password_change"
    PERMISSION_GRANT = "permission_grant"
    PERMISSION_REVOKE = "permission_revoke"
    ROLE_ASSIGN = "role_assign"
    ROLE_REMOVE = "role_remove"
    SYSTEM_CONFIG = "system_config"
    DATA_EXPORT = "data_export"
    DATA_IMPORT = "data_import"
    BACKUP = "backup"
    RESTORE = "restore"
    CUSTOM = "custom"


class AuditStatus(str, Enum):
    """Audit status"""

    SUCCESS = "success"
    FAILURE = "failure"
    WARNING = "warning"
    PENDING = "pending"


class AuditSeverity(str, Enum):
    """Audit severity levels"""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AdminAuditLog(BaseDocument):
    """
    Admin audit log model for tracking administrative actions and system events
    """

    # Basic information
    action = fields.StrField(
        required=True, choices=AuditAction, help_text="Audit action"
    )
    status = fields.StrField(
        required=True, choices=AuditStatus, help_text="Audit status"
    )
    severity = fields.StrField(
        choices=AuditSeverity, default=AuditSeverity.LOW, help_text="Audit severity"
    )

    # User information
    user_id = fields.ObjectIdField(help_text="User who performed the action")
    username = fields.StrField(help_text="Username")
    user_type = fields.StrField(help_text="User type")
    session_id = fields.StrField(help_text="Session ID")

    # Action details
    resource_type = fields.StrField(help_text="Resource type")
    resource_id = fields.ObjectIdField(help_text="Resource ID")
    resource_name = fields.StrField(help_text="Resource name")
    operation = fields.StrField(help_text="Operation performed")

    # Request information
    request_id = fields.StrField(help_text="Request ID")
    ip_address = fields.StrField(help_text="IP address")
    user_agent = fields.StrField(help_text="User agent")
    endpoint = fields.StrField(help_text="API endpoint")
    method = fields.StrField(help_text="HTTP method")

    # Action data
    old_values = fields.DictField(default=dict, help_text="Old values before change")
    new_values = fields.DictField(default=dict, help_text="New values after change")
    changed_fields = fields.ListField(
        fields.StrField(), default=list, help_text="Changed fields"
    )

    # Context information
    context = fields.DictField(default=dict, help_text="Action context")
    metadata = fields.DictField(default=dict, help_text="Additional metadata")
    tags = fields.ListField(fields.StrField(), default=list, help_text="Audit tags")

    # Result information
    result_code = fields.StrField(help_text="Result code")
    result_message = fields.StrField(help_text="Result message")
    error_message = fields.StrField(help_text="Error message if failed")
    error_code = fields.StrField(help_text="Error code if failed")
    error_details = fields.DictField(default=dict, help_text="Error details")

    # Timing information
    timestamp = fields.DateTimeField(
        default=get_current_utc_datetime, help_text="Action timestamp"
    )
    duration_ms = fields.IntField(help_text="Action duration in milliseconds")
    processing_time_ms = fields.IntField(help_text="Processing time in milliseconds")

    # Geographic information
    country = fields.StrField(help_text="Country")
    region = fields.StrField(help_text="Region")
    city = fields.StrField(help_text="City")
    timezone = fields.StrField(help_text="Timezone")

    # Device information
    device_type = fields.StrField(help_text="Device type")
    device_model = fields.StrField(help_text="Device model")
    platform = fields.StrField(help_text="Platform")
    browser = fields.StrField(help_text="Browser")
    os = fields.StrField(help_text="Operating system")

    # Compliance and security
    compliance_category = fields.StrField(help_text="Compliance category")
    security_level = fields.StrField(help_text="Security level")
    is_sensitive = fields.BoolField(
        default=False, help_text="Whether action is sensitive"
    )
    is_privileged = fields.BoolField(
        default=False, help_text="Whether action is privileged"
    )
    requires_review = fields.BoolField(
        default=False, help_text="Whether action requires review"
    )

    # Related entities
    related_entities = fields.ListField(
        fields.DictField(), default=list, help_text="Related entities"
    )
    affected_users = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Affected user IDs"
    )
    affected_resources = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Affected resource IDs"
    )

    # Audit trail
    audit_chain = fields.ListField(
        fields.StrField(), default=list, help_text="Audit chain IDs"
    )
    parent_audit_id = fields.StrField(help_text="Parent audit ID")
    child_audit_ids = fields.ListField(
        fields.StrField(), default=list, help_text="Child audit IDs"
    )

    # Review and approval
    reviewed_by = fields.ObjectIdField(help_text="User who reviewed the action")
    reviewed_at = fields.DateTimeField(help_text="Review timestamp")
    review_notes = fields.StrField(help_text="Review notes")
    approved_by = fields.ObjectIdField(help_text="User who approved the action")
    approved_at = fields.DateTimeField(help_text="Approval timestamp")
    approval_notes = fields.StrField(help_text="Approval notes")

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "admin_audit_logs"
        indexes = [
            "action",
            "status",
            "severity",
            "user_id",
            "username",
            "user_type",
            "session_id",
            "resource_type",
            "resource_id",
            "resource_name",
            "operation",
            "request_id",
            "ip_address",
            "endpoint",
            "method",
            "timestamp",
            "country",
            "region",
            "city",
            "device_type",
            "platform",
            "compliance_category",
            "security_level",
            "is_sensitive",
            "is_privileged",
            "requires_review",
            "reviewed_by",
            "reviewed_at",
            "approved_by",
            "approved_at",
            ("action", "status"),
            ("user_id", "timestamp"),
            ("resource_type", "resource_id"),
            ("status", "severity"),
            ("timestamp", "action"),
            ("is_sensitive", "timestamp"),
            ("is_privileged", "timestamp"),
            ("requires_review", "timestamp"),
        ]

    def set_old_values(self, old_values: dict[str, Any]):
        """Set old values"""
        self.old_values = old_values

    def set_new_values(self, new_values: dict[str, Any]):
        """Set new values"""
        self.new_values = new_values

    def calculate_changed_fields(self):
        """Calculate changed fields"""
        if not self.old_values or not self.new_values:
            return

        changed = []
        for key in set(self.old_values.keys()) | set(self.new_values.keys()):
            if self.old_values.get(key) != self.new_values.get(key):
                changed.append(key)

        self.changed_fields = changed

    def set_context(self, key: str, value: Any):
        """Set context information"""
        if not self.context:
            self.context = {}
        self.context[key] = value

    def get_context(self, key: str, default: Any = None) -> Any:
        """Get context information"""
        return self.context.get(key, default) if self.context else default

    def set_metadata(self, key: str, value: Any):
        """Set metadata"""
        if not self.metadata:
            self.metadata = {}
        self.metadata[key] = value

    def get_metadata(self, key: str, default: Any = None) -> Any:
        """Get metadata"""
        return self.metadata.get(key, default) if self.metadata else default

    def add_tag(self, tag: str):
        """Add audit tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove audit tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def set_error(
        self,
        error_message: str,
        error_code: str | None = None,
        error_details: dict[str, Any] | None = None,
    ):
        """Set error information"""
        self.error_message = error_message
        self.error_code = error_code
        if error_details:
            self.error_details = error_details
        self.status = AuditStatus.FAILURE

    def set_success(
        self, result_message: str | None = None, result_code: str | None = None
    ):
        """Set success information"""
        self.result_message = result_message
        self.result_code = result_code
        self.status = AuditStatus.SUCCESS

    def set_warning(self, warning_message: str):
        """Set warning information"""
        self.result_message = warning_message
        self.status = AuditStatus.WARNING

    def set_geographic_info(
        self,
        country: str | None = None,
        region: str | None = None,
        city: str | None = None,
        timezone: str | None = None,
    ):
        """Set geographic information"""
        if country:
            self.country = country
        if region:
            self.region = region
        if city:
            self.city = city
        if timezone:
            self.timezone = timezone

    def set_device_info(
        self,
        device_type: str | None = None,
        device_model: str | None = None,
        platform: str | None = None,
        browser: str | None = None,
        os: str | None = None,
    ):
        """Set device information"""
        if device_type:
            self.device_type = device_type
        if device_model:
            self.device_model = device_model
        if platform:
            self.platform = platform
        if browser:
            self.browser = browser
        if os:
            self.os = os

    def add_related_entity(
        self, entity_type: str, entity_id: ObjectId, entity_name: str | None = None
    ):
        """Add related entity"""
        entity_data = {
            "type": entity_type,
            "id": entity_id,
            "name": entity_name,
            "timestamp": get_current_utc_datetime(),
        }
        self.related_entities.append(entity_data)

    def add_affected_user(self, user_id: ObjectId):
        """Add affected user"""
        if user_id not in self.affected_users:
            self.affected_users.append(user_id)

    def add_affected_resource(self, resource_id: ObjectId):
        """Add affected resource"""
        if resource_id not in self.affected_resources:
            self.affected_resources.append(resource_id)

    def add_audit_chain(self, audit_id: str):
        """Add audit chain ID"""
        if audit_id not in self.audit_chain:
            self.audit_chain.append(audit_id)

    def set_parent_audit(self, parent_id: str):
        """Set parent audit ID"""
        self.parent_audit_id = parent_id

    def add_child_audit(self, child_id: str):
        """Add child audit ID"""
        if child_id not in self.child_audit_ids:
            self.child_audit_ids.append(child_id)

    def review(self, reviewer_id: ObjectId, notes: str | None = None):
        """Mark as reviewed"""
        self.reviewed_by = reviewer_id
        self.reviewed_at = get_current_utc_datetime()
        self.review_notes = notes

    def approve(self, approver_id: ObjectId, notes: str | None = None):
        """Mark as approved"""
        self.approved_by = approver_id
        self.approved_at = get_current_utc_datetime()
        self.approval_notes = notes

    def is_successful(self) -> bool:
        """Check if action was successful"""
        return self.status == AuditStatus.SUCCESS

    def is_failed(self) -> bool:
        """Check if action failed"""
        return self.status == AuditStatus.FAILURE

    def is_warning(self) -> bool:
        """Check if action has warning"""
        return self.status == AuditStatus.WARNING

    def is_pending(self) -> bool:
        """Check if action is pending"""
        return self.status == AuditStatus.PENDING

    def is_high_severity(self) -> bool:
        """Check if action is high severity"""
        return self.severity in [AuditSeverity.HIGH, AuditSeverity.CRITICAL]

    def is_critical(self) -> bool:
        """Check if action is critical"""
        return self.severity == AuditSeverity.CRITICAL

    def is_reviewed(self) -> bool:
        """Check if action is reviewed"""
        return self.reviewed_by is not None

    def is_approved(self) -> bool:
        """Check if action is approved"""
        return self.approved_by is not None

    def is_create_action(self) -> bool:
        """Check if action is create"""
        return self.action == AuditAction.CREATE

    def is_read_action(self) -> bool:
        """Check if action is read"""
        return self.action == AuditAction.READ

    def is_update_action(self) -> bool:
        """Check if action is update"""
        return self.action == AuditAction.UPDATE

    def is_delete_action(self) -> bool:
        """Check if action is delete"""
        return self.action == AuditAction.DELETE

    def is_login_action(self) -> bool:
        """Check if action is login"""
        return self.action == AuditAction.LOGIN

    def is_logout_action(self) -> bool:
        """Check if action is logout"""
        return self.action == AuditAction.LOGOUT

    def is_login_failed_action(self) -> bool:
        """Check if action is login failed"""
        return self.action == AuditAction.LOGIN_FAILED

    def is_password_change_action(self) -> bool:
        """Check if action is password change"""
        return self.action == AuditAction.PASSWORD_CHANGE

    def is_permission_grant_action(self) -> bool:
        """Check if action is permission grant"""
        return self.action == AuditAction.PERMISSION_GRANT

    def is_permission_revoke_action(self) -> bool:
        """Check if action is permission revoke"""
        return self.action == AuditAction.PERMISSION_REVOKE

    def is_role_assign_action(self) -> bool:
        """Check if action is role assign"""
        return self.action == AuditAction.ROLE_ASSIGN

    def is_role_remove_action(self) -> bool:
        """Check if action is role remove"""
        return self.action == AuditAction.ROLE_REMOVE

    def is_system_config_action(self) -> bool:
        """Check if action is system config"""
        return self.action == AuditAction.SYSTEM_CONFIG

    def is_data_export_action(self) -> bool:
        """Check if action is data export"""
        return self.action == AuditAction.DATA_EXPORT

    def is_data_import_action(self) -> bool:
        """Check if action is data import"""
        return self.action == AuditAction.DATA_IMPORT

    def is_backup_action(self) -> bool:
        """Check if action is backup"""
        return self.action == AuditAction.BACKUP

    def is_restore_action(self) -> bool:
        """Check if action is restore"""
        return self.action == AuditAction.RESTORE

    def is_custom_action(self) -> bool:
        """Check if action is custom"""
        return self.action == AuditAction.CUSTOM

    def get_age_seconds(self) -> int:
        """Get audit age in seconds"""
        return int((get_current_utc_datetime() - self.timestamp).total_seconds())

    def get_age_minutes(self) -> int:
        """Get audit age in minutes"""
        return int((get_current_utc_datetime() - self.timestamp).total_seconds() / 60)

    def get_age_hours(self) -> int:
        """Get audit age in hours"""
        return int((get_current_utc_datetime() - self.timestamp).total_seconds() / 3600)

    def get_age_days(self) -> int:
        """Get audit age in days"""
        return int(
            (get_current_utc_datetime() - self.timestamp).total_seconds() / 86400
        )

    def get_duration_seconds(self) -> float:
        """Get duration in seconds"""
        if self.duration_ms:
            return self.duration_ms / 1000.0
        return 0.0

    def get_processing_time_seconds(self) -> float:
        """Get processing time in seconds"""
        if self.processing_time_ms:
            return self.processing_time_ms / 1000.0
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
                'error_details',
                'user_agent',
                'ip_address',
                'old_values',
                'new_values',
                'changed_fields',
                'context',
                'metadata',
            ]
        )

        # Add computed fields
        data['is_successful'] = self.is_successful()
        data['is_failed'] = self.is_failed()
        data['is_warning'] = self.is_warning()
        data['is_pending'] = self.is_pending()
        data['is_high_severity'] = self.is_high_severity()
        data['is_critical'] = self.is_critical()
        data['is_reviewed'] = self.is_reviewed()
        data['is_approved'] = self.is_approved()
        data['is_create_action'] = self.is_create_action()
        data['is_read_action'] = self.is_read_action()
        data['is_update_action'] = self.is_update_action()
        data['is_delete_action'] = self.is_delete_action()
        data['is_login_action'] = self.is_login_action()
        data['is_logout_action'] = self.is_logout_action()
        data['is_login_failed_action'] = self.is_login_failed_action()
        data['is_password_change_action'] = self.is_password_change_action()
        data['is_permission_grant_action'] = self.is_permission_grant_action()
        data['is_permission_revoke_action'] = self.is_permission_revoke_action()
        data['is_role_assign_action'] = self.is_role_assign_action()
        data['is_role_remove_action'] = self.is_role_remove_action()
        data['is_system_config_action'] = self.is_system_config_action()
        data['is_data_export_action'] = self.is_data_export_action()
        data['is_data_import_action'] = self.is_data_import_action()
        data['is_backup_action'] = self.is_backup_action()
        data['is_restore_action'] = self.is_restore_action()
        data['is_custom_action'] = self.is_custom_action()
        data['age_seconds'] = self.get_age_seconds()
        data['age_minutes'] = self.get_age_minutes()
        data['age_hours'] = self.get_age_hours()
        data['age_days'] = self.get_age_days()
        data['duration_seconds'] = self.get_duration_seconds()
        data['processing_time_seconds'] = self.get_processing_time_seconds()
        data['changed_fields_count'] = len(self.changed_fields)
        data['related_entities_count'] = len(self.related_entities)
        data['affected_users_count'] = len(self.affected_users)
        data['affected_resources_count'] = len(self.affected_resources)
        data['audit_chain_count'] = len(self.audit_chain)
        data['child_audit_ids_count'] = len(self.child_audit_ids)

        return data
