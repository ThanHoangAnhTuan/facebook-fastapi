from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class TemplateType(str, Enum):
    """Template types"""

    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    IN_APP = "in_app"
    WEBHOOK = "webhook"
    SLACK = "slack"
    DISCORD = "discord"
    TELEGRAM = "telegram"


class TemplateStatus(str, Enum):
    """Template status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    DRAFT = "draft"
    ARCHIVED = "archived"


class TemplateCategory(str, Enum):
    """Template categories"""

    SOCIAL = "social"
    SYSTEM = "system"
    SECURITY = "security"
    MARKETING = "marketing"
    TRANSACTIONAL = "transactional"
    PROMOTIONAL = "promotional"
    REMINDER = "reminder"
    ALERT = "alert"


class NotificationTemplate(BaseDocument):
    """
    Notification template model for managing notification templates
    """

    # Basic information
    name = fields.StrField(required=True, help_text="Template name")
    description = fields.StrField(help_text="Template description")
    template_type = fields.StrField(
        required=True, choices=TemplateType, help_text="Type of template"
    )
    category = fields.StrField(choices=TemplateCategory, help_text="Template category")
    status = fields.StrField(
        choices=TemplateStatus,
        default=TemplateStatus.DRAFT,
        help_text="Template status",
    )

    # Template content
    subject = fields.StrField(help_text="Email subject or notification title")
    title_template = fields.StrField(help_text="Title template with variables")
    message_template = fields.StrField(
        required=True, help_text="Message template with variables"
    )
    html_template = fields.StrField(help_text="HTML template for email")
    text_template = fields.StrField(help_text="Plain text template")

    # Template variables
    required_variables = fields.ListField(
        fields.StrField(), default=list, help_text="Required template variables"
    )
    optional_variables = fields.ListField(
        fields.StrField(), default=list, help_text="Optional template variables"
    )
    variable_descriptions = fields.DictField(
        default=dict, help_text="Variable descriptions"
    )
    default_values = fields.DictField(default=dict, help_text="Default variable values")

    # Template settings
    priority = fields.StrField(
        default="normal", help_text="Default notification priority"
    )
    channels = fields.ListField(
        fields.StrField(), default=list, help_text="Default delivery channels"
    )
    auto_send = fields.BoolField(
        default=True, help_text="Whether to auto-send notifications"
    )
    batch_enabled = fields.BoolField(
        default=False, help_text="Whether batching is enabled"
    )
    batch_size = fields.IntField(
        default=100, help_text="Batch size for grouped notifications"
    )
    batch_delay = fields.IntField(default=300, help_text="Batch delay in seconds")

    # Timing settings
    send_immediately = fields.BoolField(
        default=True, help_text="Whether to send immediately"
    )
    delay_seconds = fields.IntField(
        default=0, help_text="Delay before sending in seconds"
    )
    max_retries = fields.IntField(default=3, help_text="Maximum retry attempts")
    retry_delay = fields.IntField(default=60, help_text="Retry delay in seconds")

    # Expiration settings
    expires_after_hours = fields.IntField(help_text="Expiration time in hours")
    auto_delete = fields.BoolField(
        default=False, help_text="Whether to auto-delete after expiration"
    )

    # Localization
    language = fields.StrField(default="en", help_text="Template language")
    locale = fields.StrField(default="en_US", help_text="Template locale")
    translations = fields.DictField(default=dict, help_text="Template translations")

    # Styling and formatting
    css_styles = fields.StrField(help_text="CSS styles for HTML templates")
    inline_styles = fields.BoolField(
        default=False, help_text="Whether to use inline styles"
    )
    theme = fields.StrField(help_text="Template theme")
    color_scheme = fields.DictField(default=dict, help_text="Color scheme")

    # Branding
    logo_url = fields.StrField(help_text="Logo URL")
    brand_colors = fields.DictField(default=dict, help_text="Brand colors")
    footer_text = fields.StrField(help_text="Footer text")
    unsubscribe_url = fields.StrField(help_text="Unsubscribe URL")

    # Template metadata
    version = fields.StrField(default="1.0", help_text="Template version")
    tags = fields.ListField(fields.StrField(), default=list, help_text="Template tags")
    keywords = fields.ListField(
        fields.StrField(), default=list, help_text="Template keywords"
    )

    # Usage tracking
    usage_count = fields.IntField(
        default=0, help_text="Number of times template was used"
    )
    success_count = fields.IntField(default=0, help_text="Number of successful sends")
    failure_count = fields.IntField(default=0, help_text="Number of failed sends")
    last_used_at = fields.DateTimeField(help_text="Last usage timestamp")

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    # Template validation
    validation_rules = fields.DictField(
        default=dict, help_text="Template validation rules"
    )
    test_data = fields.DictField(
        default=dict, help_text="Test data for template validation"
    )

    class Meta:
        collection = "notification_templates"
        indexes = [
            "name",
            "template_type",
            "category",
            "status",
            "language",
            "locale",
            "last_used_at",
            ("template_type", "status"),
            ("category", "status"),
            ("language", "locale"),
            ("status", "template_type"),
        ]

    def activate(self):
        """Activate the template"""
        self.status = TemplateStatus.ACTIVE

    def deactivate(self):
        """Deactivate the template"""
        self.status = TemplateStatus.INACTIVE

    def archive(self):
        """Archive the template"""
        self.status = TemplateStatus.ARCHIVED

    def add_required_variable(self, variable: str, description: str | None = None):
        """Add required variable"""
        if variable not in self.required_variables:
            self.required_variables.append(variable)
        if description:
            self.variable_descriptions[variable] = description

    def add_optional_variable(
        self, variable: str, description: str | None = None, default_value: Any = None
    ):
        """Add optional variable"""
        if variable not in self.optional_variables:
            self.optional_variables.append(variable)
        if description:
            self.variable_descriptions[variable] = description
        if default_value is not None:
            self.default_values[variable] = default_value

    def remove_variable(self, variable: str):
        """Remove variable from template"""
        if variable in self.required_variables:
            self.required_variables.remove(variable)
        if variable in self.optional_variables:
            self.optional_variables.remove(variable)
        if variable in self.variable_descriptions:
            del self.variable_descriptions[variable]
        if variable in self.default_values:
            del self.default_values[variable]

    def get_all_variables(self) -> list[str]:
        """Get all template variables"""
        return self.required_variables + self.optional_variables

    def validate_variables(self, variables: dict[str, Any]) -> dict[str, Any]:
        """Validate template variables"""
        errors = {}

        # Check required variables
        for var in self.required_variables:
            if var not in variables:
                errors[var] = f"Required variable '{var}' is missing"

        # Check for unknown variables
        all_vars = self.get_all_variables()
        for var in variables:
            if var not in all_vars:
                errors[var] = f"Unknown variable '{var}'"

        return errors

    def render_template(self, variables: dict[str, Any]) -> dict[str, str]:
        """Render template with variables"""
        # Validate variables first
        errors = self.validate_variables(variables)
        if errors:
            raise ValueError(f"Template validation errors: {errors}")

        # Merge with default values
        render_vars = {**self.default_values, **variables}

        # Render templates
        rendered = {}
        if self.title_template:
            rendered['title'] = self.title_template.format(**render_vars)
        if self.message_template:
            rendered['message'] = self.message_template.format(**render_vars)
        if self.subject:
            rendered['subject'] = self.subject.format(**render_vars)
        if self.html_template:
            rendered['html'] = self.html_template.format(**render_vars)
        if self.text_template:
            rendered['text'] = self.text_template.format(**render_vars)

        return rendered

    def add_channel(self, channel: str):
        """Add delivery channel"""
        if channel not in self.channels:
            self.channels.append(channel)

    def remove_channel(self, channel: str):
        """Remove delivery channel"""
        if channel in self.channels:
            self.channels.remove(channel)

    def add_tag(self, tag: str):
        """Add tag to template"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove tag from template"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_keyword(self, keyword: str):
        """Add keyword to template"""
        if keyword not in self.keywords:
            self.keywords.append(keyword)

    def remove_keyword(self, keyword: str):
        """Remove keyword from template"""
        if keyword in self.keywords:
            self.keywords.remove(keyword)

    def set_translation(self, language: str, translations: dict[str, str]):
        """Set template translations for a language"""
        self.translations[language] = translations

    def get_translation(self, language: str) -> dict[str, str] | None:
        """Get template translations for a language"""
        return self.translations.get(language)

    def increment_usage(self, success: bool = True):
        """Increment usage count"""
        self.usage_count += 1
        if success:
            self.success_count += 1
        else:
            self.failure_count += 1
        self.last_used_at = get_current_utc_datetime()

    def get_success_rate(self) -> float:
        """Get template success rate"""
        if self.usage_count == 0:
            return 0.0
        return (self.success_count / self.usage_count) * 100

    def get_failure_rate(self) -> float:
        """Get template failure rate"""
        if self.usage_count == 0:
            return 0.0
        return (self.failure_count / self.usage_count) * 100

    def set_analytics_data(self, key: str, value: Any):
        """Set analytics data"""
        if not self.analytics_data:
            self.analytics_data = {}
        self.analytics_data[key] = value

    def get_analytics_data(self, key: str, default: Any = None) -> Any:
        """Get analytics data"""
        return self.analytics_data.get(key, default) if self.analytics_data else default

    def set_validation_rule(self, key: str, rule: Any):
        """Set validation rule"""
        if not self.validation_rules:
            self.validation_rules = {}
        self.validation_rules[key] = rule

    def get_validation_rule(self, key: str, default: Any = None) -> Any:
        """Get validation rule"""
        return (
            self.validation_rules.get(key, default)
            if self.validation_rules
            else default
        )

    def set_test_data(self, key: str, value: Any):
        """Set test data"""
        if not self.test_data:
            self.test_data = {}
        self.test_data[key] = value

    def get_test_data(self, key: str, default: Any = None) -> Any:
        """Get test data"""
        return self.test_data.get(key, default) if self.test_data else default

    def is_active(self) -> bool:
        """Check if template is active"""
        return self.status == TemplateStatus.ACTIVE

    def is_draft(self) -> bool:
        """Check if template is draft"""
        return self.status == TemplateStatus.DRAFT

    def is_archived(self) -> bool:
        """Check if template is archived"""
        return self.status == TemplateStatus.ARCHIVED

    def to_public_dict(self) -> dict[str, Any]:
        """Convert to public dictionary, excluding sensitive information"""
        data = self.to_dict(
            exclude_fields=['analytics_data', 'validation_rules', 'test_data']
        )

        # Add computed fields
        data['all_variables'] = self.get_all_variables()
        data['success_rate'] = self.get_success_rate()
        data['failure_rate'] = self.get_failure_rate()
        data['is_active'] = self.is_active()
        data['is_draft'] = self.is_draft()
        data['is_archived'] = self.is_archived()

        return data
