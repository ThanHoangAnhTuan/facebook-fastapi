"""
Permission model for managing user permissions
"""

from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class PermissionType(str, Enum):
    """Permission types"""

    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    ADMIN = "admin"
    MODERATE = "moderate"
    CUSTOM = "custom"


class Permission(BaseDocument):
    """
    Permission model for managing user permissions
    """

    name = fields.StrField(required=True, unique=True)
    display_name = fields.StrField(required=True)
    description = fields.StrField(allow_none=True)

    # Permission details
    permission_type = fields.StrField(default=PermissionType.CUSTOM)
    resource = fields.StrField(required=True)  # "user", "post", "comment", etc.
    action = fields.StrField(required=True)  # "create", "read", "update", "delete"

    # Permission scope
    scope = fields.StrField(default="global")  # "global", "own", "team", "organization"
    conditions = fields.DictField(default=dict)  # Additional conditions for permission

    # Hierarchy
    parent_permission = fields.StrField(allow_none=True)
    child_permissions = fields.ListField(fields.StrField(), default=list)

    # Metadata
    is_system_permission = fields.BoolField(default=False)
    is_active = fields.BoolField(default=True)
    priority = fields.IntField(default=0)  # Higher number = higher priority

    # Usage tracking
    usage_count = fields.IntField(default=0)
    last_used_at = fields.DateTimeField(allow_none=True)

    # Dependencies
    required_permissions = fields.ListField(fields.StrField(), default=list)
    conflicting_permissions = fields.ListField(fields.StrField(), default=list)

    class Meta:
        collection_name = "permissions"
        indexes = [
            "name",
            "resource",
            "action",
            "permission_type",
            "scope",
            "is_active",
            "priority",
        ]

    def add_child_permission(self, child_permission: str):
        """Add child permission"""
        if child_permission not in self.child_permissions:
            self.child_permissions.append(child_permission)

    def remove_child_permission(self, child_permission: str):
        """Remove child permission"""
        if child_permission in self.child_permissions:
            self.child_permissions.remove(child_permission)

    def add_required_permission(self, permission: str):
        """Add required permission"""
        if permission not in self.required_permissions:
            self.required_permissions.append(permission)

    def remove_required_permission(self, permission: str):
        """Remove required permission"""
        if permission in self.required_permissions:
            self.required_permissions.remove(permission)

    def add_conflicting_permission(self, permission: str):
        """Add conflicting permission"""
        if permission not in self.conflicting_permissions:
            self.conflicting_permissions.append(permission)

    def remove_conflicting_permission(self, permission: str):
        """Remove conflicting permission"""
        if permission in self.conflicting_permissions:
            self.conflicting_permissions.remove(permission)

    def has_conflict_with(self, permission: str) -> bool:
        """Check if permission conflicts with another"""
        return permission in self.conflicting_permissions

    def requires_permission(self, permission: str) -> bool:
        """Check if permission requires another permission"""
        return permission in self.required_permissions

    def update_usage(self):
        """Update usage statistics"""
        self.usage_count += 1
        self.last_used_at = get_current_utc_datetime()

    def set_condition(self, key: str, value: Any):
        """Set permission condition"""
        if not self.conditions:
            self.conditions = {}
        self.conditions[key] = value

    def get_condition(self, key: str, default: Any = None) -> Any:
        """Get permission condition"""
        if not self.conditions:
            return default
        return self.conditions.get(key, default)

    def remove_condition(self, key: str):
        """Remove permission condition"""
        if self.conditions and key in self.conditions:
            del self.conditions[key]

    def is_global_scope(self) -> bool:
        """Check if permission has global scope"""
        return self.scope == "global"

    def is_own_scope(self) -> bool:
        """Check if permission has own scope"""
        return self.scope == "own"

    def is_team_scope(self) -> bool:
        """Check if permission has team scope"""
        return self.scope == "team"

    def is_organization_scope(self) -> bool:
        """Check if permission has organization scope"""
        return self.scope == "organization"

    def get_full_permission_name(self) -> str:
        """Get full permission name (resource:action)"""
        return f"{self.resource}:{self.action}"

    def to_dict(self) -> dict[str, Any]:
        """Convert permission to dictionary"""
        return {
            'id': str(self.id),
            'name': self.name,
            'display_name': self.display_name,
            'description': self.description,
            'permission_type': self.permission_type,
            'resource': self.resource,
            'action': self.action,
            'scope': self.scope,
            'conditions': self.conditions,
            'parent_permission': self.parent_permission,
            'child_permissions': self.child_permissions,
            'is_system_permission': self.is_system_permission,
            'is_active': self.is_active,
            'priority': self.priority,
            'usage_count': self.usage_count,
            'last_used_at': (
                self.last_used_at.isoformat() if self.last_used_at else None
            ),
            'required_permissions': self.required_permissions,
            'conflicting_permissions': self.conflicting_permissions,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_resource(cls, resource: str):
        """Find permissions by resource"""
        return cls.find({'resource': resource, 'is_active': True})

    @classmethod
    async def find_by_action(cls, action: str):
        """Find permissions by action"""
        return cls.find({'action': action, 'is_active': True})

    @classmethod
    async def find_by_scope(cls, scope: str):
        """Find permissions by scope"""
        return cls.find({'scope': scope, 'is_active': True})

    @classmethod
    async def find_system_permissions(cls):
        """Find system permissions"""
        return cls.find({'is_system_permission': True, 'is_active': True})

    @classmethod
    async def find_custom_permissions(cls):
        """Find custom permissions"""
        return cls.find({'is_system_permission': False, 'is_active': True})

    @classmethod
    async def find_by_priority(cls, min_priority: int = 0):
        """Find permissions by minimum priority"""
        return cls.find({'priority': {'$gte': min_priority}, 'is_active': True})

    @classmethod
    async def get_permission_hierarchy(cls, permission_name: str):
        """Get permission hierarchy (parent and children)"""
        permission = await cls.find_one({'name': permission_name})
        if not permission:
            return None

        hierarchy = {'permission': permission, 'parent': None, 'children': []}

        # Get parent permission
        if permission.parent_permission:
            parent = await cls.find_one({'name': permission.parent_permission})
            hierarchy['parent'] = parent

        # Get child permissions
        if permission.child_permissions:
            children = await cls.find(
                {'name': {'$in': permission.child_permissions}}
            ).to_list(None)
            hierarchy['children'] = children

        return hierarchy

    @classmethod
    async def check_permission_conflicts(cls, permission_names: list[str]) -> list[str]:
        """Check for conflicts between permissions"""
        permissions = await cls.find({'name': {'$in': permission_names}}).to_list(None)
        conflicts = []

        for permission in permissions:
            for conflicting in permission.conflicting_permissions:
                if conflicting in permission_names:
                    conflicts.append(f"{permission.name} conflicts with {conflicting}")

        return conflicts

    @classmethod
    async def get_required_permissions(cls, permission_names: list[str]) -> list[str]:
        """Get all required permissions for a list of permissions"""
        permissions = await cls.find({'name': {'$in': permission_names}}).to_list(None)
        required = set()

        for permission in permissions:
            required.update(permission.required_permissions)

        return list(required)
