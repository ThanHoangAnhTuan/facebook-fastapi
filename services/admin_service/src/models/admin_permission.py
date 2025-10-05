from datetime import datetime
from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class PermissionType(str, Enum):
    """Permission types"""

    RESOURCE = "resource"
    ACTION = "action"
    FEATURE = "feature"
    API = "api"
    UI = "ui"
    DATA = "data"
    SYSTEM = "system"
    CUSTOM = "custom"


class PermissionScope(str, Enum):
    """Permission scope"""

    GLOBAL = "global"
    SERVICE = "service"
    RESOURCE = "resource"
    INSTANCE = "instance"
    FIELD = "field"


class PermissionLevel(str, Enum):
    """Permission levels"""

    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    EXECUTE = "execute"
    ADMIN = "admin"
    OWNER = "owner"


class AdminPermission(BaseDocument):
    """
    Admin permission model for managing administrative permissions
    """

    # Basic information
    name = fields.StrField(required=True, unique=True, help_text="Permission name")
    display_name = fields.StrField(required=True, help_text="Permission display name")
    description = fields.StrField(help_text="Permission description")
    permission_type = fields.StrField(
        required=True, choices=PermissionType, help_text="Type of permission"
    )
    scope = fields.StrField(
        required=True, choices=PermissionScope, help_text="Permission scope"
    )
    level = fields.StrField(
        required=True, choices=PermissionLevel, help_text="Permission level"
    )

    # Permission configuration
    resource = fields.StrField(help_text="Resource name")
    action = fields.StrField(help_text="Action name")
    service = fields.StrField(help_text="Service name")
    endpoint = fields.StrField(help_text="API endpoint")
    method = fields.StrField(help_text="HTTP method")

    # Permission hierarchy
    parent_permissions = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Parent permission IDs"
    )
    child_permissions = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Child permission IDs"
    )
    depends_on = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Dependency permission IDs"
    )
    conflicts_with = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Conflicting permission IDs"
    )

    # Permission constraints
    constraints = fields.DictField(default=dict, help_text="Permission constraints")
    conditions = fields.DictField(default=dict, help_text="Permission conditions")
    time_restrictions = fields.DictField(
        default=dict, help_text="Time-based restrictions"
    )
    ip_restrictions = fields.ListField(
        fields.StrField(), default=list, help_text="IP address restrictions"
    )

    # Permission metadata
    tags = fields.ListField(
        fields.StrField(), default=list, help_text="Permission tags"
    )
    categories = fields.ListField(
        fields.StrField(), default=list, help_text="Permission categories"
    )
    attributes = fields.DictField(default=dict, help_text="Permission attributes")

    # Permission management
    is_system_permission = fields.BoolField(
        default=False, help_text="Whether this is a system permission"
    )
    is_dangerous = fields.BoolField(
        default=False, help_text="Whether this is a dangerous permission"
    )
    requires_approval = fields.BoolField(
        default=False, help_text="Whether this permission requires approval"
    )
    approval_required_by = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Users who can approve"
    )

    # Permission usage
    usage_count = fields.IntField(default=0, help_text="Usage count")
    last_used_at = fields.DateTimeField(help_text="Last usage timestamp")
    usage_analytics = fields.DictField(default=dict, help_text="Usage analytics")

    # Permission lifecycle
    effective_from = fields.DateTimeField(help_text="Permission effective from date")
    effective_until = fields.DateTimeField(help_text="Permission effective until date")
    deprecated_at = fields.DateTimeField(help_text="Deprecation timestamp")
    replacement_permission = fields.ObjectIdField(help_text="Replacement permission ID")

    # Permission analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "admin_permissions"
        indexes = [
            "name",
            "display_name",
            "permission_type",
            "scope",
            "level",
            "resource",
            "action",
            "service",
            "endpoint",
            "method",
            "is_system_permission",
            "is_dangerous",
            "requires_approval",
            "effective_from",
            "effective_until",
            "deprecated_at",
            "last_used_at",
            ("permission_type", "scope"),
            ("scope", "level"),
            ("resource", "action"),
            ("service", "endpoint"),
            ("is_system_permission", "is_dangerous"),
            ("requires_approval", "effective_from"),
        ]

    def add_parent_permission(self, parent_id: ObjectId):
        """Add parent permission"""
        if parent_id not in self.parent_permissions:
            self.parent_permissions.append(parent_id)

    def remove_parent_permission(self, parent_id: ObjectId):
        """Remove parent permission"""
        if parent_id in self.parent_permissions:
            self.parent_permissions.remove(parent_id)

    def has_parent_permission(self, parent_id: ObjectId) -> bool:
        """Check if permission has parent permission"""
        return parent_id in self.parent_permissions

    def add_child_permission(self, child_id: ObjectId):
        """Add child permission"""
        if child_id not in self.child_permissions:
            self.child_permissions.append(child_id)

    def remove_child_permission(self, child_id: ObjectId):
        """Remove child permission"""
        if child_id in self.child_permissions:
            self.child_permissions.remove(child_id)

    def has_child_permission(self, child_id: ObjectId) -> bool:
        """Check if permission has child permission"""
        return child_id in self.child_permissions

    def add_dependency(self, dependency_id: ObjectId):
        """Add dependency permission"""
        if dependency_id not in self.depends_on:
            self.depends_on.append(dependency_id)

    def remove_dependency(self, dependency_id: ObjectId):
        """Remove dependency permission"""
        if dependency_id in self.depends_on:
            self.depends_on.remove(dependency_id)

    def has_dependency(self, dependency_id: ObjectId) -> bool:
        """Check if permission has dependency"""
        return dependency_id in self.depends_on

    def add_conflict(self, conflict_id: ObjectId):
        """Add conflicting permission"""
        if conflict_id not in self.conflicts_with:
            self.conflicts_with.append(conflict_id)

    def remove_conflict(self, conflict_id: ObjectId):
        """Remove conflicting permission"""
        if conflict_id in self.conflicts_with:
            self.conflicts_with.remove(conflict_id)

    def has_conflict(self, conflict_id: ObjectId) -> bool:
        """Check if permission has conflict"""
        return conflict_id in self.conflicts_with

    def set_constraint(self, key: str, value: Any):
        """Set permission constraint"""
        if not self.constraints:
            self.constraints = {}
        self.constraints[key] = value

    def get_constraint(self, key: str, default: Any = None) -> Any:
        """Get permission constraint"""
        return self.constraints.get(key, default) if self.constraints else default

    def set_condition(self, key: str, value: Any):
        """Set permission condition"""
        if not self.conditions:
            self.conditions = {}
        self.conditions[key] = value

    def get_condition(self, key: str, default: Any = None) -> Any:
        """Get permission condition"""
        return self.conditions.get(key, default) if self.conditions else default

    def set_time_restriction(self, key: str, value: Any):
        """Set time restriction"""
        if not self.time_restrictions:
            self.time_restrictions = {}
        self.time_restrictions[key] = value

    def get_time_restriction(self, key: str, default: Any = None) -> Any:
        """Get time restriction"""
        return (
            self.time_restrictions.get(key, default)
            if self.time_restrictions
            else default
        )

    def add_ip_restriction(self, ip_address: str):
        """Add IP restriction"""
        if ip_address not in self.ip_restrictions:
            self.ip_restrictions.append(ip_address)

    def remove_ip_restriction(self, ip_address: str):
        """Remove IP restriction"""
        if ip_address in self.ip_restrictions:
            self.ip_restrictions.remove(ip_address)

    def is_ip_allowed(self, ip_address: str) -> bool:
        """Check if IP address is allowed"""
        if not self.ip_restrictions:
            return True
        return ip_address in self.ip_restrictions

    def add_tag(self, tag: str):
        """Add permission tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove permission tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_category(self, category: str):
        """Add permission category"""
        if category not in self.categories:
            self.categories.append(category)

    def remove_category(self, category: str):
        """Remove permission category"""
        if category in self.categories:
            self.categories.remove(category)

    def set_attribute(self, key: str, value: Any):
        """Set permission attribute"""
        if not self.attributes:
            self.attributes = {}
        self.attributes[key] = value

    def get_attribute(self, key: str, default: Any = None) -> Any:
        """Get permission attribute"""
        return self.attributes.get(key, default) if self.attributes else default

    def add_approver(self, user_id: ObjectId):
        """Add approval user"""
        if user_id not in self.approval_required_by:
            self.approval_required_by.append(user_id)

    def remove_approver(self, user_id: ObjectId):
        """Remove approval user"""
        if user_id in self.approval_required_by:
            self.approval_required_by.remove(user_id)

    def can_be_approved_by(self, user_id: ObjectId) -> bool:
        """Check if permission can be approved by user"""
        return user_id in self.approval_required_by

    def set_effective_period(
        self, effective_from: datetime, effective_until: datetime | None = None
    ):
        """Set permission effective period"""
        self.effective_from = effective_from
        self.effective_until = effective_until

    def is_effective(self) -> bool:
        """Check if permission is currently effective"""
        now = get_current_utc_datetime()

        if self.effective_from and now < self.effective_from:
            return False

        return not (self.effective_until and now > self.effective_until)

    def is_expired(self) -> bool:
        """Check if permission has expired"""
        if not self.effective_until:
            return False
        return get_current_utc_datetime() > self.effective_until

    def is_future_effective(self) -> bool:
        """Check if permission is future effective"""
        if not self.effective_from:
            return False
        return get_current_utc_datetime() < self.effective_from

    def deprecate(self, replacement_permission_id: ObjectId = None):
        """Deprecate permission"""
        self.deprecated_at = get_current_utc_datetime()
        if replacement_permission_id:
            self.replacement_permission = replacement_permission_id

    def is_deprecated(self) -> bool:
        """Check if permission is deprecated"""
        return self.deprecated_at is not None

    def increment_usage_count(self):
        """Increment usage count"""
        self.usage_count += 1
        self.last_used_at = get_current_utc_datetime()

    def set_usage_analytics(self, key: str, value: Any):
        """Set usage analytics"""
        if not self.usage_analytics:
            self.usage_analytics = {}
        self.usage_analytics[key] = value

    def get_usage_analytics(self, key: str, default: Any = None) -> Any:
        """Get usage analytics"""
        return (
            self.usage_analytics.get(key, default) if self.usage_analytics else default
        )

    def is_resource_permission(self) -> bool:
        """Check if permission is resource type"""
        return self.permission_type == PermissionType.RESOURCE

    def is_action_permission(self) -> bool:
        """Check if permission is action type"""
        return self.permission_type == PermissionType.ACTION

    def is_feature_permission(self) -> bool:
        """Check if permission is feature type"""
        return self.permission_type == PermissionType.FEATURE

    def is_api_permission(self) -> bool:
        """Check if permission is API type"""
        return self.permission_type == PermissionType.API

    def is_ui_permission(self) -> bool:
        """Check if permission is UI type"""
        return self.permission_type == PermissionType.UI

    def is_data_permission(self) -> bool:
        """Check if permission is data type"""
        return self.permission_type == PermissionType.DATA

    def is_system_permission_type(self) -> bool:
        """Check if permission is system type"""
        return self.permission_type == PermissionType.SYSTEM

    def is_custom_permission_type(self) -> bool:
        """Check if permission is custom type"""
        return self.permission_type == PermissionType.CUSTOM

    def is_global_scope(self) -> bool:
        """Check if permission has global scope"""
        return self.scope == PermissionScope.GLOBAL

    def is_service_scope(self) -> bool:
        """Check if permission has service scope"""
        return self.scope == PermissionScope.SERVICE

    def is_resource_scope(self) -> bool:
        """Check if permission has resource scope"""
        return self.scope == PermissionScope.RESOURCE

    def is_instance_scope(self) -> bool:
        """Check if permission has instance scope"""
        return self.scope == PermissionScope.INSTANCE

    def is_field_scope(self) -> bool:
        """Check if permission has field scope"""
        return self.scope == PermissionScope.FIELD

    def is_read_level(self) -> bool:
        """Check if permission is read level"""
        return self.level == PermissionLevel.READ

    def is_write_level(self) -> bool:
        """Check if permission is write level"""
        return self.level == PermissionLevel.WRITE

    def is_delete_level(self) -> bool:
        """Check if permission is delete level"""
        return self.level == PermissionLevel.DELETE

    def is_execute_level(self) -> bool:
        """Check if permission is execute level"""
        return self.level == PermissionLevel.EXECUTE

    def is_admin_level(self) -> bool:
        """Check if permission is admin level"""
        return self.level == PermissionLevel.ADMIN

    def is_owner_level(self) -> bool:
        """Check if permission is owner level"""
        return self.level == PermissionLevel.OWNER

    def get_age_days(self) -> int:
        """Get permission age in days"""
        return int(
            (get_current_utc_datetime() - self.created_at).total_seconds() / 86400
        )

    def get_days_since_last_use(self) -> int | None:
        """Get days since last use"""
        if not self.last_used_at:
            return None
        return int(
            (get_current_utc_datetime() - self.last_used_at).total_seconds() / 86400
        )

    def get_days_since_deprecation(self) -> int | None:
        """Get days since deprecation"""
        if not self.deprecated_at:
            return None
        return int(
            (get_current_utc_datetime() - self.deprecated_at).total_seconds() / 86400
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
            exclude_fields=['analytics_data', 'approval_required_by', 'usage_analytics']
        )

        # Add computed fields
        data['is_resource_permission'] = self.is_resource_permission()
        data['is_action_permission'] = self.is_action_permission()
        data['is_feature_permission'] = self.is_feature_permission()
        data['is_api_permission'] = self.is_api_permission()
        data['is_ui_permission'] = self.is_ui_permission()
        data['is_data_permission'] = self.is_data_permission()
        data['is_system_permission_type'] = self.is_system_permission_type()
        data['is_custom_permission_type'] = self.is_custom_permission_type()
        data['is_global_scope'] = self.is_global_scope()
        data['is_service_scope'] = self.is_service_scope()
        data['is_resource_scope'] = self.is_resource_scope()
        data['is_instance_scope'] = self.is_instance_scope()
        data['is_field_scope'] = self.is_field_scope()
        data['is_read_level'] = self.is_read_level()
        data['is_write_level'] = self.is_write_level()
        data['is_delete_level'] = self.is_delete_level()
        data['is_execute_level'] = self.is_execute_level()
        data['is_admin_level'] = self.is_admin_level()
        data['is_owner_level'] = self.is_owner_level()
        data['is_effective'] = self.is_effective()
        data['is_expired'] = self.is_expired()
        data['is_future_effective'] = self.is_future_effective()
        data['is_deprecated'] = self.is_deprecated()
        data['age_days'] = self.get_age_days()
        data['days_since_last_use'] = self.get_days_since_last_use()
        data['days_since_deprecation'] = self.get_days_since_deprecation()
        data['parent_permissions_count'] = len(self.parent_permissions)
        data['child_permissions_count'] = len(self.child_permissions)
        data['dependencies_count'] = len(self.depends_on)
        data['conflicts_count'] = len(self.conflicts_with)
        data['approvers_count'] = len(self.approval_required_by)

        return data
