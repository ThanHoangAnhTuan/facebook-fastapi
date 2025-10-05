from datetime import datetime
from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class RoleType(str, Enum):
    """Role types"""

    SYSTEM = "system"
    CUSTOM = "custom"
    TEMPLATE = "template"
    INHERITED = "inherited"


class RoleStatus(str, Enum):
    """Role status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    DEPRECATED = "deprecated"
    MAINTENANCE = "maintenance"


class RoleScope(str, Enum):
    """Role scope"""

    GLOBAL = "global"
    SERVICE = "service"
    RESOURCE = "resource"
    USER = "user"


class AdminRole(BaseDocument):
    """
    Admin role model for managing administrative roles and permissions
    """

    # Basic information
    name = fields.StrField(required=True, unique=True, help_text="Role name")
    display_name = fields.StrField(required=True, help_text="Role display name")
    description = fields.StrField(help_text="Role description")
    role_type = fields.StrField(
        required=True, choices=RoleType, help_text="Type of role"
    )
    status = fields.StrField(
        choices=RoleStatus, default=RoleStatus.ACTIVE, help_text="Role status"
    )

    # Role configuration
    scope = fields.StrField(
        choices=RoleScope, default=RoleScope.GLOBAL, help_text="Role scope"
    )
    priority = fields.IntField(default=1, help_text="Role priority (1-10)")
    level = fields.IntField(default=1, help_text="Role level (1-10)")

    # Permissions
    permissions = fields.ListField(
        fields.StrField(), default=list, help_text="Role permissions"
    )
    permission_groups = fields.ListField(
        fields.StrField(), default=list, help_text="Permission groups"
    )
    denied_permissions = fields.ListField(
        fields.StrField(), default=list, help_text="Explicitly denied permissions"
    )

    # Role hierarchy
    parent_roles = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Parent role IDs"
    )
    child_roles = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Child role IDs"
    )
    inherited_permissions = fields.ListField(
        fields.StrField(), default=list, help_text="Inherited permissions"
    )

    # Role constraints
    constraints = fields.DictField(default=dict, help_text="Role constraints")
    time_restrictions = fields.DictField(
        default=dict, help_text="Time-based restrictions"
    )
    ip_restrictions = fields.ListField(
        fields.StrField(), default=list, help_text="IP address restrictions"
    )
    location_restrictions = fields.DictField(
        default=dict, help_text="Location restrictions"
    )

    # Role metadata
    tags = fields.ListField(fields.StrField(), default=list, help_text="Role tags")
    categories = fields.ListField(
        fields.StrField(), default=list, help_text="Role categories"
    )
    attributes = fields.DictField(default=dict, help_text="Role attributes")

    # Role management
    created_by = fields.ObjectIdField(help_text="User who created the role")
    managed_by = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Users who can manage this role"
    )
    is_system_role = fields.BoolField(
        default=False, help_text="Whether this is a system role"
    )
    is_default_role = fields.BoolField(
        default=False, help_text="Whether this is a default role"
    )

    # Role usage
    user_count = fields.IntField(default=0, help_text="Number of users with this role")
    max_users = fields.IntField(help_text="Maximum number of users allowed")
    usage_quota = fields.IntField(help_text="Usage quota")

    # Role lifecycle
    effective_from = fields.DateTimeField(help_text="Role effective from date")
    effective_until = fields.DateTimeField(help_text="Role effective until date")
    last_used_at = fields.DateTimeField(help_text="Last usage timestamp")

    # Role analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "admin_roles"
        indexes = [
            "name",
            "display_name",
            "role_type",
            "status",
            "scope",
            "priority",
            "level",
            "created_by",
            "is_system_role",
            "is_default_role",
            "effective_from",
            "effective_until",
            "last_used_at",
            ("role_type", "status"),
            ("scope", "status"),
            ("status", "priority"),
            ("is_system_role", "status"),
            ("is_default_role", "status"),
        ]

    def add_permission(self, permission: str):
        """Add permission to role"""
        if permission not in self.permissions:
            self.permissions.append(permission)

    def remove_permission(self, permission: str):
        """Remove permission from role"""
        if permission in self.permissions:
            self.permissions.remove(permission)

    def has_permission(self, permission: str) -> bool:
        """Check if role has permission"""
        return permission in self.permissions

    def add_permission_group(self, group: str):
        """Add permission group to role"""
        if group not in self.permission_groups:
            self.permission_groups.append(group)

    def remove_permission_group(self, group: str):
        """Remove permission group from role"""
        if group in self.permission_groups:
            self.permission_groups.remove(group)

    def has_permission_group(self, group: str) -> bool:
        """Check if role has permission group"""
        return group in self.permission_groups

    def add_denied_permission(self, permission: str):
        """Add denied permission"""
        if permission not in self.denied_permissions:
            self.denied_permissions.append(permission)

    def remove_denied_permission(self, permission: str):
        """Remove denied permission"""
        if permission in self.denied_permissions:
            self.denied_permissions.remove(permission)

    def is_permission_denied(self, permission: str) -> bool:
        """Check if permission is explicitly denied"""
        return permission in self.denied_permissions

    def add_parent_role(self, parent_role_id: ObjectId):
        """Add parent role"""
        if parent_role_id not in self.parent_roles:
            self.parent_roles.append(parent_role_id)

    def remove_parent_role(self, parent_role_id: ObjectId):
        """Remove parent role"""
        if parent_role_id in self.parent_roles:
            self.parent_roles.remove(parent_role_id)

    def has_parent_role(self, parent_role_id: ObjectId) -> bool:
        """Check if role has parent role"""
        return parent_role_id in self.parent_roles

    def add_child_role(self, child_role_id: ObjectId):
        """Add child role"""
        if child_role_id not in self.child_roles:
            self.child_roles.append(child_role_id)

    def remove_child_role(self, child_role_id: ObjectId):
        """Remove child role"""
        if child_role_id in self.child_roles:
            self.child_roles.remove(child_role_id)

    def has_child_role(self, child_role_id: ObjectId) -> bool:
        """Check if role has child role"""
        return child_role_id in self.child_roles

    def add_inherited_permission(self, permission: str):
        """Add inherited permission"""
        if permission not in self.inherited_permissions:
            self.inherited_permissions.append(permission)

    def remove_inherited_permission(self, permission: str):
        """Remove inherited permission"""
        if permission in self.inherited_permissions:
            self.inherited_permissions.remove(permission)

    def get_all_permissions(self) -> list[str]:
        """Get all permissions (direct + inherited - denied)"""
        all_permissions = set(self.permissions + self.inherited_permissions)
        denied_permissions = set(self.denied_permissions)
        return list(all_permissions - denied_permissions)

    def set_constraint(self, key: str, value: Any):
        """Set role constraint"""
        if not self.constraints:
            self.constraints = {}
        self.constraints[key] = value

    def get_constraint(self, key: str, default: Any = None) -> Any:
        """Get role constraint"""
        return self.constraints.get(key, default) if self.constraints else default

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

    def set_location_restriction(self, key: str, value: Any):
        """Set location restriction"""
        if not self.location_restrictions:
            self.location_restrictions = {}
        self.location_restrictions[key] = value

    def get_location_restriction(self, key: str, default: Any = None) -> Any:
        """Get location restriction"""
        return (
            self.location_restrictions.get(key, default)
            if self.location_restrictions
            else default
        )

    def add_tag(self, tag: str):
        """Add role tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove role tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_category(self, category: str):
        """Add role category"""
        if category not in self.categories:
            self.categories.append(category)

    def remove_category(self, category: str):
        """Remove role category"""
        if category in self.categories:
            self.categories.remove(category)

    def set_attribute(self, key: str, value: Any):
        """Set role attribute"""
        if not self.attributes:
            self.attributes = {}
        self.attributes[key] = value

    def get_attribute(self, key: str, default: Any = None) -> Any:
        """Get role attribute"""
        return self.attributes.get(key, default) if self.attributes else default

    def add_manager(self, user_id: ObjectId):
        """Add role manager"""
        if user_id not in self.managed_by:
            self.managed_by.append(user_id)

    def remove_manager(self, user_id: ObjectId):
        """Remove role manager"""
        if user_id in self.managed_by:
            self.managed_by.remove(user_id)

    def can_be_managed_by(self, user_id: ObjectId) -> bool:
        """Check if role can be managed by user"""
        return user_id in self.managed_by

    def set_priority(self, priority: int):
        """Set role priority"""
        self.priority = max(1, min(10, priority))

    def set_level(self, level: int):
        """Set role level"""
        self.level = max(1, min(10, level))

    def set_scope(self, scope: str):
        """Set role scope"""
        self.scope = scope

    def set_effective_period(
        self, effective_from: datetime, effective_until: datetime | None = None
    ):
        """Set role effective period"""
        self.effective_from = effective_from
        self.effective_until = effective_until

    def is_effective(self) -> bool:
        """Check if role is currently effective"""
        now = get_current_utc_datetime()

        if self.effective_from and now < self.effective_from:
            return False

        return not (self.effective_until and now > self.effective_until)

    def is_expired(self) -> bool:
        """Check if role has expired"""
        if not self.effective_until:
            return False
        return get_current_utc_datetime() > self.effective_until

    def is_future_effective(self) -> bool:
        """Check if role is future effective"""
        if not self.effective_from:
            return False
        return get_current_utc_datetime() < self.effective_from

    def increment_user_count(self):
        """Increment user count"""
        self.user_count += 1
        self.last_used_at = get_current_utc_datetime()

    def decrement_user_count(self):
        """Decrement user count"""
        if self.user_count > 0:
            self.user_count -= 1

    def is_user_limit_reached(self) -> bool:
        """Check if user limit is reached"""
        if self.max_users is None:
            return False
        return self.user_count >= self.max_users

    def is_quota_exceeded(self) -> bool:
        """Check if usage quota is exceeded"""
        if self.usage_quota is None:
            return False
        return self.user_count > self.usage_quota

    def activate(self):
        """Activate role"""
        self.status = RoleStatus.ACTIVE

    def deactivate(self):
        """Deactivate role"""
        self.status = RoleStatus.INACTIVE

    def deprecate(self):
        """Deprecate role"""
        self.status = RoleStatus.DEPRECATED

    def set_maintenance(self):
        """Set role to maintenance status"""
        self.status = RoleStatus.MAINTENANCE

    def is_active(self) -> bool:
        """Check if role is active"""
        return self.status == RoleStatus.ACTIVE

    def is_inactive(self) -> bool:
        """Check if role is inactive"""
        return self.status == RoleStatus.INACTIVE

    def is_deprecated(self) -> bool:
        """Check if role is deprecated"""
        return self.status == RoleStatus.DEPRECATED

    def is_in_maintenance(self) -> bool:
        """Check if role is in maintenance"""
        return self.status == RoleStatus.MAINTENANCE

    def is_system_role_type(self) -> bool:
        """Check if role is system type"""
        return self.role_type == RoleType.SYSTEM

    def is_custom_role_type(self) -> bool:
        """Check if role is custom type"""
        return self.role_type == RoleType.CUSTOM

    def is_template_role_type(self) -> bool:
        """Check if role is template type"""
        return self.role_type == RoleType.TEMPLATE

    def is_inherited_role_type(self) -> bool:
        """Check if role is inherited type"""
        return self.role_type == RoleType.INHERITED

    def is_global_scope(self) -> bool:
        """Check if role has global scope"""
        return self.scope == RoleScope.GLOBAL

    def is_service_scope(self) -> bool:
        """Check if role has service scope"""
        return self.scope == RoleScope.SERVICE

    def is_resource_scope(self) -> bool:
        """Check if role has resource scope"""
        return self.scope == RoleScope.RESOURCE

    def is_user_scope(self) -> bool:
        """Check if role has user scope"""
        return self.scope == RoleScope.USER

    def get_age_days(self) -> int:
        """Get role age in days"""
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
        data = self.to_dict(exclude_fields=['analytics_data', 'managed_by'])

        # Add computed fields
        data['is_active'] = self.is_active()
        data['is_inactive'] = self.is_inactive()
        data['is_deprecated'] = self.is_deprecated()
        data['is_in_maintenance'] = self.is_in_maintenance()
        data['is_system_role_type'] = self.is_system_role_type()
        data['is_custom_role_type'] = self.is_custom_role_type()
        data['is_template_role_type'] = self.is_template_role_type()
        data['is_inherited_role_type'] = self.is_inherited_role_type()
        data['is_global_scope'] = self.is_global_scope()
        data['is_service_scope'] = self.is_service_scope()
        data['is_resource_scope'] = self.is_resource_scope()
        data['is_user_scope'] = self.is_user_scope()
        data['is_effective'] = self.is_effective()
        data['is_expired'] = self.is_expired()
        data['is_future_effective'] = self.is_future_effective()
        data['is_user_limit_reached'] = self.is_user_limit_reached()
        data['is_quota_exceeded'] = self.is_quota_exceeded()
        data['age_days'] = self.get_age_days()
        data['days_since_last_use'] = self.get_days_since_last_use()
        data['all_permissions'] = self.get_all_permissions()
        data['permissions_count'] = len(self.permissions)
        data['inherited_permissions_count'] = len(self.inherited_permissions)
        data['denied_permissions_count'] = len(self.denied_permissions)
        data['parent_roles_count'] = len(self.parent_roles)
        data['child_roles_count'] = len(self.child_roles)
        data['managers_count'] = len(self.managed_by)

        return data
