"""
Role model for managing user roles
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class RoleType(str, Enum):
    """Role types"""

    SYSTEM = "system"
    CUSTOM = "custom"
    TEMPORARY = "temporary"
    INHERITED = "inherited"


class Role(BaseDocument):
    """
    Role model for managing user roles
    """

    name = fields.StrField(required=True, unique=True)
    display_name = fields.StrField(required=True)
    description = fields.StrField(allow_none=True)

    # Role details
    role_type = fields.StrField(default=RoleType.CUSTOM)
    is_system_role = fields.BoolField(default=False)
    is_active = fields.BoolField(default=True)

    # Permissions
    permissions = fields.ListField(fields.StrField(), default=list)
    denied_permissions = fields.ListField(fields.StrField(), default=list)

    # Hierarchy
    parent_role = fields.StrField(allow_none=True)
    child_roles = fields.ListField(fields.StrField(), default=list)

    # Role scope
    scope = fields.StrField(
        default="global"
    )  # "global", "organization", "team", "project"
    scope_id = fields.ObjectIdField(
        allow_none=True
    )  # ID of the scope (org, team, etc.)

    # Role limits
    max_users = fields.IntField(
        allow_none=True
    )  # Maximum number of users with this role
    user_count = fields.IntField(default=0)  # Current number of users with this role

    # Role metadata
    priority = fields.IntField(default=0)  # Higher number = higher priority
    color = fields.StrField(allow_none=True)  # Role color for UI
    icon = fields.StrField(allow_none=True)  # Role icon for UI

    # Usage tracking
    usage_count = fields.IntField(default=0)
    last_used_at = fields.DateTimeField(allow_none=True)

    # Role constraints
    constraints = fields.DictField(default=dict)  # Additional constraints for role

    # Expiration (for temporary roles)
    expires_at = fields.DateTimeField(allow_none=True)
    is_temporary = fields.BoolField(default=False)

    class Meta:
        collection_name = "roles"
        indexes = [
            "name",
            "role_type",
            "is_system_role",
            "is_active",
            "scope",
            "scope_id",
            "priority",
            "expires_at",
        ]

    def add_permission(self, permission: str):
        """Add permission to role"""
        if permission not in self.permissions:
            self.permissions.append(permission)
        # Remove from denied permissions if present
        if permission in self.denied_permissions:
            self.denied_permissions.remove(permission)

    def remove_permission(self, permission: str):
        """Remove permission from role"""
        if permission in self.permissions:
            self.permissions.remove(permission)

    def deny_permission(self, permission: str):
        """Deny permission for role"""
        if permission not in self.denied_permissions:
            self.denied_permissions.append(permission)
        # Remove from allowed permissions if present
        if permission in self.permissions:
            self.permissions.remove(permission)

    def remove_denied_permission(self, permission: str):
        """Remove denied permission from role"""
        if permission in self.denied_permissions:
            self.denied_permissions.remove(permission)

    def has_permission(self, permission: str) -> bool:
        """Check if role has specific permission"""
        return permission in self.permissions

    def is_permission_denied(self, permission: str) -> bool:
        """Check if permission is explicitly denied"""
        return permission in self.denied_permissions

    def can_have_permission(self, permission: str) -> bool:
        """Check if role can have permission (not denied)"""
        return not self.is_permission_denied(permission)

    def add_child_role(self, child_role: str):
        """Add child role"""
        if child_role not in self.child_roles:
            self.child_roles.append(child_role)

    def remove_child_role(self, child_role: str):
        """Remove child role"""
        if child_role in self.child_roles:
            self.child_roles.remove(child_role)

    def set_constraint(self, key: str, value: Any):
        """Set role constraint"""
        if not self.constraints:
            self.constraints = {}
        self.constraints[key] = value

    def get_constraint(self, key: str, default: Any = None) -> Any:
        """Get role constraint"""
        if not self.constraints:
            return default
        return self.constraints.get(key, default)

    def remove_constraint(self, key: str):
        """Remove role constraint"""
        if self.constraints and key in self.constraints:
            del self.constraints[key]

    def increment_user_count(self):
        """Increment user count"""
        self.user_count += 1
        self.usage_count += 1
        self.last_used_at = get_current_utc_datetime()

    def decrement_user_count(self):
        """Decrement user count"""
        self.user_count = max(0, self.user_count - 1)

    def can_add_user(self) -> bool:
        """Check if role can accept more users"""
        if not self.max_users:
            return True
        return self.user_count < self.max_users

    def is_expired(self) -> bool:
        """Check if role has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def is_valid(self) -> bool:
        """Check if role is valid (active and not expired)"""
        return self.is_active and not self.is_expired()

    def set_temporary(self, duration_hours: int):
        """Set role as temporary"""
        self.is_temporary = True
        self.expires_at = get_current_utc_datetime() + timedelta(hours=duration_hours)

    def make_permanent(self):
        """Make role permanent"""
        self.is_temporary = False
        self.expires_at = None

    def extend_expiration(self, duration_hours: int):
        """Extend role expiration"""
        if self.is_temporary and self.expires_at:
            self.expires_at += timedelta(hours=duration_hours)

    def get_remaining_time_hours(self) -> int | None:
        """Get remaining time in hours"""
        if not self.expires_at:
            return None

        duration = self.expires_at - get_current_utc_datetime()
        return max(0, int(duration.total_seconds() / 3600))

    def to_dict(self) -> dict[str, Any]:
        """Convert role to dictionary"""
        return {
            'id': str(self.id),
            'name': self.name,
            'display_name': self.display_name,
            'description': self.description,
            'role_type': self.role_type,
            'is_system_role': self.is_system_role,
            'is_active': self.is_active,
            'permissions': self.permissions,
            'denied_permissions': self.denied_permissions,
            'parent_role': self.parent_role,
            'child_roles': self.child_roles,
            'scope': self.scope,
            'scope_id': str(self.scope_id) if self.scope_id else None,
            'max_users': self.max_users,
            'user_count': self.user_count,
            'priority': self.priority,
            'color': self.color,
            'icon': self.icon,
            'usage_count': self.usage_count,
            'last_used_at': (
                self.last_used_at.isoformat() if self.last_used_at else None
            ),
            'constraints': self.constraints,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'is_temporary': self.is_temporary,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_system_roles(cls):
        """Find system roles"""
        return cls.find({'is_system_role': True, 'is_active': True})

    @classmethod
    async def find_custom_roles(cls):
        """Find custom roles"""
        return cls.find({'is_system_role': False, 'is_active': True})

    @classmethod
    async def find_by_scope(cls, scope: str, scope_id: str | None = None):
        """Find roles by scope"""
        query = {'scope': scope, 'is_active': True}
        if scope_id:
            query['scope_id'] = scope_id
        return cls.find(query)

    @classmethod
    async def find_by_priority(cls, min_priority: int = 0):
        """Find roles by minimum priority"""
        return cls.find({'priority': {'$gte': min_priority}, 'is_active': True})

    @classmethod
    async def find_expired_roles(cls):
        """Find expired roles"""
        query = {
            'is_temporary': True,
            'expires_at': {'$lte': get_current_utc_datetime()},
        }
        return cls.find(query)

    @classmethod
    async def cleanup_expired_roles(cls):
        """Clean up expired roles"""
        expired_roles = await cls.find_expired_roles().to_list(None)
        for role in expired_roles:
            role.is_active = False
            await role.save()

        return len(expired_roles)

    @classmethod
    async def get_role_hierarchy(cls, role_name: str):
        """Get role hierarchy (parent and children)"""
        role = await cls.find_one({'name': role_name})
        if not role:
            return None

        hierarchy = {'role': role, 'parent': None, 'children': []}

        # Get parent role
        if role.parent_role:
            parent = await cls.find_one({'name': role.parent_role})
            hierarchy['parent'] = parent

        # Get child roles
        if role.child_roles:
            children = await cls.find({'name': {'$in': role.child_roles}}).to_list(None)
            hierarchy['children'] = children

        return hierarchy

    @classmethod
    async def get_role_permissions(cls, role_name: str) -> list[str]:
        """Get all permissions for a role (including inherited)"""
        role = await cls.find_one({'name': role_name})
        if not role:
            return []

        permissions = set(role.permissions)

        # Get permissions from parent role
        if role.parent_role:
            parent_permissions = await cls.get_role_permissions(role.parent_role)
            permissions.update(parent_permissions)

        # Remove denied permissions
        permissions -= set(role.denied_permissions)

        return list(permissions)

    @classmethod
    async def check_role_conflicts(cls, role_names: list[str]) -> list[str]:
        """Check for conflicts between roles"""
        roles = await cls.find({'name': {'$in': role_names}}).to_list(None)
        conflicts = []

        for role in roles:
            for denied in role.denied_permissions:
                for other_role in roles:
                    if (
                        other_role.name != role.name
                        and denied in other_role.permissions
                    ):
                        conflicts.append(
                            f"{role.name} denies {denied} but {other_role.name} allows it"
                        )

        return conflicts
