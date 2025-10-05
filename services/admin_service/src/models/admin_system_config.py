from datetime import datetime
from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp, get_current_utc_datetime

# Constants
MAX_CHANGE_HISTORY = 10


class ConfigType(str, Enum):
    """Configuration types"""

    SYSTEM = "system"
    SECURITY = "security"
    PERFORMANCE = "performance"
    FEATURE = "feature"
    INTEGRATION = "integration"
    NOTIFICATION = "notification"
    BACKUP = "backup"
    MONITORING = "monitoring"
    CUSTOM = "custom"


class ConfigStatus(str, Enum):
    """Configuration status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"
    DEPRECATED = "deprecated"
    MAINTENANCE = "maintenance"


class ConfigScope(str, Enum):
    """Configuration scope"""

    GLOBAL = "global"
    SERVICE = "service"
    ENVIRONMENT = "environment"
    USER = "user"
    TENANT = "tenant"


class AdminSystemConfig(BaseDocument):
    """
    Admin system configuration model for managing system-wide configurations
    """

    # Basic information
    key = fields.StrField(required=True, unique=True, help_text="Configuration key")
    name = fields.StrField(required=True, help_text="Configuration name")
    description = fields.StrField(help_text="Configuration description")
    config_type = fields.StrField(
        required=True, choices=ConfigType, help_text="Type of configuration"
    )
    status = fields.StrField(
        choices=ConfigStatus,
        default=ConfigStatus.ACTIVE,
        help_text="Configuration status",
    )

    # Configuration scope
    scope = fields.StrField(
        required=True, choices=ConfigScope, help_text="Configuration scope"
    )
    service_name = fields.StrField(help_text="Service name for service-scoped configs")
    environment = fields.StrField(
        help_text="Environment for environment-scoped configs"
    )
    tenant_id = fields.ObjectIdField(help_text="Tenant ID for tenant-scoped configs")

    # Configuration value
    value = fields.AnyField(help_text="Configuration value")
    default_value = fields.AnyField(help_text="Default configuration value")
    previous_value = fields.AnyField(help_text="Previous configuration value")
    value_type = fields.StrField(
        required=True, help_text="Value type (string, int, float, bool, json, array)"
    )

    # Configuration constraints
    constraints = fields.DictField(default=dict, help_text="Configuration constraints")
    validation_rules = fields.DictField(default=dict, help_text="Validation rules")
    allowed_values = fields.ListField(
        fields.AnyField(), default=list, help_text="Allowed values"
    )
    min_value = fields.AnyField(help_text="Minimum value")
    max_value = fields.AnyField(help_text="Maximum value")

    # Configuration metadata
    tags = fields.ListField(
        fields.StrField(), default=list, help_text="Configuration tags"
    )
    categories = fields.ListField(
        fields.StrField(), default=list, help_text="Configuration categories"
    )
    attributes = fields.DictField(default=dict, help_text="Configuration attributes")

    # Configuration management
    created_by = fields.ObjectIdField(help_text="User who created the configuration")
    updated_by = fields.ObjectIdField(
        help_text="User who last updated the configuration"
    )
    managed_by = fields.ListField(
        fields.ObjectIdField(),
        default=list,
        help_text="Users who can manage this config",
    )

    # Configuration lifecycle
    effective_from = fields.DateTimeField(help_text="Configuration effective from date")
    effective_until = fields.DateTimeField(
        help_text="Configuration effective until date"
    )
    last_updated_at = fields.DateTimeField(help_text="Last update timestamp")
    change_history = fields.ListField(
        fields.DictField(), default=list, help_text="Change history"
    )

    # Configuration dependencies
    dependencies = fields.ListField(
        fields.StrField(), default=list, help_text="Configuration dependencies"
    )
    dependent_configs = fields.ListField(
        fields.StrField(), default=list, help_text="Dependent configurations"
    )
    conflicts_with = fields.ListField(
        fields.StrField(), default=list, help_text="Conflicting configurations"
    )

    # Configuration security
    is_sensitive = fields.BoolField(
        default=False, help_text="Whether configuration is sensitive"
    )
    is_encrypted = fields.BoolField(
        default=False, help_text="Whether value is encrypted"
    )
    encryption_key = fields.StrField(help_text="Encryption key identifier")
    access_level = fields.IntField(default=1, help_text="Access level required (1-10)")

    # Configuration validation
    is_validated = fields.BoolField(
        default=False, help_text="Whether configuration is validated"
    )
    validation_status = fields.StrField(help_text="Validation status")
    validation_errors = fields.ListField(
        fields.StrField(), default=list, help_text="Validation errors"
    )
    validated_by = fields.ObjectIdField(
        help_text="User who validated the configuration"
    )
    validated_at = fields.DateTimeField(help_text="Validation timestamp")

    # Configuration usage
    usage_count = fields.IntField(default=0, help_text="Usage count")
    last_used_at = fields.DateTimeField(help_text="Last usage timestamp")
    usage_analytics = fields.DictField(default=dict, help_text="Usage analytics")

    # Configuration monitoring
    is_monitored = fields.BoolField(
        default=False, help_text="Whether configuration is monitored"
    )
    monitoring_config = fields.DictField(
        default=dict, help_text="Monitoring configuration"
    )
    alert_thresholds = fields.DictField(default=dict, help_text="Alert thresholds")

    # Configuration analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "admin_system_configs"
        indexes = [
            "key",
            "name",
            "config_type",
            "status",
            "scope",
            "service_name",
            "environment",
            "tenant_id",
            "value_type",
            "is_sensitive",
            "is_encrypted",
            "access_level",
            "is_validated",
            "validation_status",
            "effective_from",
            "effective_until",
            "last_updated_at",
            "last_used_at",
            ("config_type", "status"),
            ("scope", "status"),
            ("service_name", "status"),
            ("environment", "status"),
            ("is_sensitive", "access_level"),
            ("is_validated", "validation_status"),
            ("effective_from", "effective_until"),
        ]

    def set_value(self, value: Any, updated_by: ObjectId = None):
        """Set configuration value"""
        self.previous_value = self.value
        self.value = value
        self.updated_by = updated_by
        self.last_updated_at = get_current_utc_datetime()

        # Add to change history
        change_record = {
            "old_value": self.previous_value,
            "new_value": value,
            "updated_by": updated_by,
            "updated_at": get_current_timestamp(),
        }
        self.change_history.append(change_record)

        # Keep only last N changes
        if len(self.change_history) > MAX_CHANGE_HISTORY:
            self.change_history = self.change_history[-MAX_CHANGE_HISTORY:]

    def get_value(self) -> Any:
        """Get configuration value"""
        return self.value

    def reset_to_default(self, updated_by: ObjectId = None):
        """Reset to default value"""
        if self.default_value is not None:
            self.set_value(self.default_value, updated_by)

    def set_default_value(self, default_value: Any):
        """Set default value"""
        self.default_value = default_value

    def set_constraint(self, key: str, value: Any):
        """Set configuration constraint"""
        if not self.constraints:
            self.constraints = {}
        self.constraints[key] = value

    def get_constraint(self, key: str, default: Any = None) -> Any:
        """Get configuration constraint"""
        return self.constraints.get(key, default) if self.constraints else default

    def set_validation_rule(self, key: str, value: Any):
        """Set validation rule"""
        if not self.validation_rules:
            self.validation_rules = {}
        self.validation_rules[key] = value

    def get_validation_rule(self, key: str, default: Any = None) -> Any:
        """Get validation rule"""
        return (
            self.validation_rules.get(key, default)
            if self.validation_rules
            else default
        )

    def add_allowed_value(self, value: Any):
        """Add allowed value"""
        if value not in self.allowed_values:
            self.allowed_values.append(value)

    def remove_allowed_value(self, value: Any):
        """Remove allowed value"""
        if value in self.allowed_values:
            self.allowed_values.remove(value)

    def is_value_allowed(self, value: Any) -> bool:
        """Check if value is allowed"""
        if not self.allowed_values:
            return True
        return value in self.allowed_values

    def set_range(self, min_value: Any, max_value: Any):
        """Set value range"""
        self.min_value = min_value
        self.max_value = max_value

    def is_value_in_range(self, value: Any) -> bool:
        """Check if value is in range"""
        if self.min_value is not None and value < self.min_value:
            return False
        return not (self.max_value is not None and value > self.max_value)

    def add_tag(self, tag: str):
        """Add configuration tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove configuration tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_category(self, category: str):
        """Add configuration category"""
        if category not in self.categories:
            self.categories.append(category)

    def remove_category(self, category: str):
        """Remove configuration category"""
        if category in self.categories:
            self.categories.remove(category)

    def set_attribute(self, key: str, value: Any):
        """Set configuration attribute"""
        if not self.attributes:
            self.attributes = {}
        self.attributes[key] = value

    def get_attribute(self, key: str, default: Any = None) -> Any:
        """Get configuration attribute"""
        return self.attributes.get(key, default) if self.attributes else default

    def add_manager(self, user_id: ObjectId):
        """Add configuration manager"""
        if user_id not in self.managed_by:
            self.managed_by.append(user_id)

    def remove_manager(self, user_id: ObjectId):
        """Remove configuration manager"""
        if user_id in self.managed_by:
            self.managed_by.remove(user_id)

    def can_be_managed_by(self, user_id: ObjectId) -> bool:
        """Check if configuration can be managed by user"""
        return user_id in self.managed_by

    def set_effective_period(
        self, effective_from: datetime, effective_until: datetime | None = None
    ):
        """Set effective period"""
        self.effective_from = effective_from
        self.effective_until = effective_until

    def is_effective(self) -> bool:
        """Check if configuration is currently effective"""
        now = get_current_utc_datetime()

        if self.effective_from and now < self.effective_from:
            return False

        return not (self.effective_until and now > self.effective_until)

    def is_expired(self) -> bool:
        """Check if configuration has expired"""
        if not self.effective_until:
            return False
        return get_current_utc_datetime() > self.effective_until

    def is_future_effective(self) -> bool:
        """Check if configuration is future effective"""
        if not self.effective_from:
            return False
        return get_current_utc_datetime() < self.effective_from

    def add_dependency(self, dependency: str):
        """Add configuration dependency"""
        if dependency not in self.dependencies:
            self.dependencies.append(dependency)

    def remove_dependency(self, dependency: str):
        """Remove configuration dependency"""
        if dependency in self.dependencies:
            self.dependencies.remove(dependency)

    def has_dependency(self, dependency: str) -> bool:
        """Check if configuration has dependency"""
        return dependency in self.dependencies

    def add_dependent_config(self, config_key: str):
        """Add dependent configuration"""
        if config_key not in self.dependent_configs:
            self.dependent_configs.append(config_key)

    def remove_dependent_config(self, config_key: str):
        """Remove dependent configuration"""
        if config_key in self.dependent_configs:
            self.dependent_configs.remove(config_key)

    def add_conflict(self, config_key: str):
        """Add conflicting configuration"""
        if config_key not in self.conflicts_with:
            self.conflicts_with.append(config_key)

    def remove_conflict(self, config_key: str):
        """Remove conflicting configuration"""
        if config_key in self.conflicts_with:
            self.conflicts_with.remove(config_key)

    def has_conflict(self, config_key: str) -> bool:
        """Check if configuration has conflict"""
        return config_key in self.conflicts_with

    def set_encryption(self, encryption_key: str):
        """Set encryption"""
        self.is_encrypted = True
        self.encryption_key = encryption_key

    def remove_encryption(self):
        """Remove encryption"""
        self.is_encrypted = False
        self.encryption_key = None

    def set_access_level(self, level: int):
        """Set access level"""
        self.access_level = max(1, min(10, level))

    def validate_configuration(
        self,
        validator_id: ObjectId,
        validation_status: str,
        errors: list[str] | None = None,
    ):
        """Validate configuration"""
        self.is_validated = True
        self.validation_status = validation_status
        self.validated_by = validator_id
        self.validated_at = get_current_utc_datetime()

        if errors:
            self.validation_errors = errors

    def invalidate_configuration(self, errors: list[str]):
        """Invalidate configuration"""
        self.is_validated = False
        self.validation_status = "invalid"
        self.validation_errors = errors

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

    def activate(self):
        """Activate configuration"""
        self.status = ConfigStatus.ACTIVE

    def deactivate(self):
        """Deactivate configuration"""
        self.status = ConfigStatus.INACTIVE

    def set_pending(self):
        """Set configuration to pending status"""
        self.status = ConfigStatus.PENDING

    def deprecate(self):
        """Deprecate configuration"""
        self.status = ConfigStatus.DEPRECATED

    def set_maintenance(self):
        """Set configuration to maintenance status"""
        self.status = ConfigStatus.MAINTENANCE

    def is_active(self) -> bool:
        """Check if configuration is active"""
        return self.status == ConfigStatus.ACTIVE

    def is_inactive(self) -> bool:
        """Check if configuration is inactive"""
        return self.status == ConfigStatus.INACTIVE

    def is_pending(self) -> bool:
        """Check if configuration is pending"""
        return self.status == ConfigStatus.PENDING

    def is_deprecated(self) -> bool:
        """Check if configuration is deprecated"""
        return self.status == ConfigStatus.DEPRECATED

    def is_in_maintenance(self) -> bool:
        """Check if configuration is in maintenance"""
        return self.status == ConfigStatus.MAINTENANCE

    def is_system_config_type(self) -> bool:
        """Check if configuration is system type"""
        return self.config_type == ConfigType.SYSTEM

    def is_security_config_type(self) -> bool:
        """Check if configuration is security type"""
        return self.config_type == ConfigType.SECURITY

    def is_performance_config_type(self) -> bool:
        """Check if configuration is performance type"""
        return self.config_type == ConfigType.PERFORMANCE

    def is_feature_config_type(self) -> bool:
        """Check if configuration is feature type"""
        return self.config_type == ConfigType.FEATURE

    def is_integration_config_type(self) -> bool:
        """Check if configuration is integration type"""
        return self.config_type == ConfigType.INTEGRATION

    def is_notification_config_type(self) -> bool:
        """Check if configuration is notification type"""
        return self.config_type == ConfigType.NOTIFICATION

    def is_backup_config_type(self) -> bool:
        """Check if configuration is backup type"""
        return self.config_type == ConfigType.BACKUP

    def is_monitoring_config_type(self) -> bool:
        """Check if configuration is monitoring type"""
        return self.config_type == ConfigType.MONITORING

    def is_custom_config_type(self) -> bool:
        """Check if configuration is custom type"""
        return self.config_type == ConfigType.CUSTOM

    def is_global_scope(self) -> bool:
        """Check if configuration has global scope"""
        return self.scope == ConfigScope.GLOBAL

    def is_service_scope(self) -> bool:
        """Check if configuration has service scope"""
        return self.scope == ConfigScope.SERVICE

    def is_environment_scope(self) -> bool:
        """Check if configuration has environment scope"""
        return self.scope == ConfigScope.ENVIRONMENT

    def is_user_scope(self) -> bool:
        """Check if configuration has user scope"""
        return self.scope == ConfigScope.USER

    def is_tenant_scope(self) -> bool:
        """Check if configuration has tenant scope"""
        return self.scope == ConfigScope.TENANT

    def get_age_days(self) -> int:
        """Get configuration age in days"""
        return int(
            (get_current_utc_datetime() - self.created_at).total_seconds() / 86400
        )

    def get_days_since_last_update(self) -> int | None:
        """Get days since last update"""
        if not self.last_updated_at:
            return None
        return int(
            (get_current_utc_datetime() - self.last_updated_at).total_seconds() / 86400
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
        data = self.to_dict(
            exclude_fields=[
                'analytics_data',
                'usage_analytics',
                'monitoring_config',
                'alert_thresholds',
                'managed_by',
                'encryption_key',
            ]
        )

        # Add computed fields
        data['is_active'] = self.is_active()
        data['is_inactive'] = self.is_inactive()
        data['is_pending'] = self.is_pending()
        data['is_deprecated'] = self.is_deprecated()
        data['is_in_maintenance'] = self.is_in_maintenance()
        data['is_system_config_type'] = self.is_system_config_type()
        data['is_security_config_type'] = self.is_security_config_type()
        data['is_performance_config_type'] = self.is_performance_config_type()
        data['is_feature_config_type'] = self.is_feature_config_type()
        data['is_integration_config_type'] = self.is_integration_config_type()
        data['is_notification_config_type'] = self.is_notification_config_type()
        data['is_backup_config_type'] = self.is_backup_config_type()
        data['is_monitoring_config_type'] = self.is_monitoring_config_type()
        data['is_custom_config_type'] = self.is_custom_config_type()
        data['is_global_scope'] = self.is_global_scope()
        data['is_service_scope'] = self.is_service_scope()
        data['is_environment_scope'] = self.is_environment_scope()
        data['is_user_scope'] = self.is_user_scope()
        data['is_tenant_scope'] = self.is_tenant_scope()
        data['is_effective'] = self.is_effective()
        data['is_expired'] = self.is_expired()
        data['is_future_effective'] = self.is_future_effective()
        data['age_days'] = self.get_age_days()
        data['days_since_last_update'] = self.get_days_since_last_update()
        data['days_since_last_use'] = self.get_days_since_last_use()
        data['change_history_count'] = len(self.change_history)
        data['dependencies_count'] = len(self.dependencies)
        data['dependent_configs_count'] = len(self.dependent_configs)
        data['conflicts_count'] = len(self.conflicts_with)
        data['managers_count'] = len(self.managed_by)
        data['validation_errors_count'] = len(self.validation_errors)

        return data
