"""
User settings model for user preferences and configurations
"""

from typing import Any

from umongo import fields

from core.models import BaseDocument


class UserSettings(BaseDocument):
    """
    User settings and preferences
    """

    user_id = fields.ObjectIdField(required=True, unique=True)

    # Notification preferences
    email_notifications = fields.BoolField(default=True)
    push_notifications = fields.BoolField(default=True)
    sms_notifications = fields.BoolField(default=False)

    # Email notification settings
    email_likes = fields.BoolField(default=True)
    email_comments = fields.BoolField(default=True)
    email_friend_requests = fields.BoolField(default=True)
    email_messages = fields.BoolField(default=True)
    email_mentions = fields.BoolField(default=True)
    email_newsletter = fields.BoolField(default=False)

    # Push notification settings
    push_likes = fields.BoolField(default=True)
    push_comments = fields.BoolField(default=True)
    push_friend_requests = fields.BoolField(default=True)
    push_messages = fields.BoolField(default=True)
    push_mentions = fields.BoolField(default=True)
    push_live_videos = fields.BoolField(default=True)

    # SMS notification settings
    sms_security_alerts = fields.BoolField(default=True)
    sms_login_alerts = fields.BoolField(default=False)
    sms_important_updates = fields.BoolField(default=False)

    # Privacy settings
    privacy_settings = fields.DictField(default=dict)

    # Language and region
    language = fields.StrField(default="en")
    timezone = fields.StrField(default="UTC")
    date_format = fields.StrField(default="MM/DD/YYYY")
    time_format = fields.StrField(default="12")  # 12 or 24 hour format

    # Display preferences
    theme = fields.StrField(default="light")  # light, dark, auto
    font_size = fields.StrField(default="medium")  # small, medium, large
    auto_play_videos = fields.BoolField(default=True)
    show_online_status = fields.BoolField(default=True)
    show_read_receipts = fields.BoolField(default=True)

    # Content preferences
    content_filter = fields.StrField(default="standard")  # standard, strict, off
    show_sensitive_content = fields.BoolField(default=False)
    auto_translate = fields.BoolField(default=False)
    translate_language = fields.StrField(allow_none=True)

    # Accessibility
    high_contrast = fields.BoolField(default=False)
    screen_reader = fields.BoolField(default=False)
    keyboard_navigation = fields.BoolField(default=False)
    reduced_motion = fields.BoolField(default=False)

    # Security settings
    two_factor_auth = fields.BoolField(default=False)
    login_notifications = fields.BoolField(default=True)
    session_timeout = fields.IntField(default=30)  # minutes
    require_password_for_sensitive_actions = fields.BoolField(default=True)

    # Data and privacy
    data_processing_consent = fields.BoolField(default=False)
    marketing_consent = fields.BoolField(default=False)
    analytics_consent = fields.BoolField(default=True)
    personalized_ads = fields.BoolField(default=True)

    # Account settings
    account_visibility = fields.StrField(default="public")  # public, friends, private
    search_visibility = fields.BoolField(default=True)
    profile_picture_visibility = fields.StrField(default="public")
    contact_info_visibility = fields.StrField(default="friends")

    # Activity settings
    activity_status = fields.StrField(
        default="visible"
    )  # visible, friends_only, hidden
    last_seen_visibility = fields.StrField(default="friends")
    typing_indicator = fields.BoolField(default=True)

    # Storage and backup
    auto_backup_photos = fields.BoolField(default=True)
    auto_backup_videos = fields.BoolField(default=True)
    cloud_storage_enabled = fields.BoolField(default=True)
    storage_quota_warning = fields.IntField(default=80)  # percentage

    # Advanced settings
    developer_mode = fields.BoolField(default=False)
    beta_features = fields.BoolField(default=False)
    debug_mode = fields.BoolField(default=False)
    api_access = fields.BoolField(default=False)

    # Custom settings (for extensibility)
    custom_settings = fields.DictField(default=dict)

    class Meta:
        collection_name = "user_settings"
        indexes = ["user_id", "language", "timezone", "theme"]

    def update_notification_setting(self, category: str, setting: str, value: bool):
        """Update notification setting"""
        if category == "email" and hasattr(self, f"email_{setting}"):
            setattr(self, f"email_{setting}", value)
        elif category == "push" and hasattr(self, f"push_{setting}"):
            setattr(self, f"push_{setting}", value)
        elif category == "sms" and hasattr(self, f"sms_{setting}"):
            setattr(self, f"sms_{setting}", value)

    def get_notification_setting(self, category: str, setting: str) -> bool:
        """Get notification setting"""
        if category == "email":
            return getattr(self, f"email_{setting}", False)
        elif category == "push":
            return getattr(self, f"push_{setting}", False)
        elif category == "sms":
            return getattr(self, f"sms_{setting}", False)
        return False

    def set_privacy_setting(self, key: str, value: Any):
        """Set privacy setting"""
        if not self.privacy_settings:
            self.privacy_settings = {}
        self.privacy_settings[key] = value

    def get_privacy_setting(self, key: str, default: Any = None) -> Any:
        """Get privacy setting"""
        if not self.privacy_settings:
            return default
        return self.privacy_settings.get(key, default)

    def set_custom_setting(self, key: str, value: Any):
        """Set custom setting"""
        if not self.custom_settings:
            self.custom_settings = {}
        self.custom_settings[key] = value

    def get_custom_setting(self, key: str, default: Any = None) -> Any:
        """Get custom setting"""
        if not self.custom_settings:
            return default
        return self.custom_settings.get(key, default)

    def enable_all_notifications(self):
        """Enable all notification types"""
        self.email_notifications = True
        self.push_notifications = True
        self.sms_notifications = True

        # Enable all email notifications
        self.email_likes = True
        self.email_comments = True
        self.email_friend_requests = True
        self.email_messages = True
        self.email_mentions = True

        # Enable all push notifications
        self.push_likes = True
        self.push_comments = True
        self.push_friend_requests = True
        self.push_messages = True
        self.push_mentions = True
        self.push_live_videos = True

    def disable_all_notifications(self):
        """Disable all notification types"""
        self.email_notifications = False
        self.push_notifications = False
        self.sms_notifications = False

        # Disable all email notifications
        self.email_likes = False
        self.email_comments = False
        self.email_friend_requests = False
        self.email_messages = False
        self.email_mentions = False
        self.email_newsletter = False

        # Disable all push notifications
        self.push_likes = False
        self.push_comments = False
        self.push_friend_requests = False
        self.push_messages = False
        self.push_mentions = False
        self.push_live_videos = False

    def enable_privacy_mode(self):
        """Enable maximum privacy settings"""
        self.account_visibility = "private"
        self.search_visibility = False
        self.profile_picture_visibility = "friends"
        self.contact_info_visibility = "private"
        self.activity_status = "hidden"
        self.last_seen_visibility = "private"
        self.show_online_status = False
        self.show_read_receipts = False

    def enable_public_mode(self):
        """Enable public visibility settings"""
        self.account_visibility = "public"
        self.search_visibility = True
        self.profile_picture_visibility = "public"
        self.contact_info_visibility = "public"
        self.activity_status = "visible"
        self.last_seen_visibility = "public"
        self.show_online_status = True
        self.show_read_receipts = True

    def to_dict(self) -> dict[str, Any]:
        """Convert settings to dictionary"""
        return {
            'user_id': str(self.user_id),
            'email_notifications': self.email_notifications,
            'push_notifications': self.push_notifications,
            'sms_notifications': self.sms_notifications,
            'email_likes': self.email_likes,
            'email_comments': self.email_comments,
            'email_friend_requests': self.email_friend_requests,
            'email_messages': self.email_messages,
            'email_mentions': self.email_mentions,
            'email_newsletter': self.email_newsletter,
            'push_likes': self.push_likes,
            'push_comments': self.push_comments,
            'push_friend_requests': self.push_friend_requests,
            'push_messages': self.push_messages,
            'push_mentions': self.push_mentions,
            'push_live_videos': self.push_live_videos,
            'sms_security_alerts': self.sms_security_alerts,
            'sms_login_alerts': self.sms_login_alerts,
            'sms_important_updates': self.sms_important_updates,
            'privacy_settings': self.privacy_settings,
            'language': self.language,
            'timezone': self.timezone,
            'date_format': self.date_format,
            'time_format': self.time_format,
            'theme': self.theme,
            'font_size': self.font_size,
            'auto_play_videos': self.auto_play_videos,
            'show_online_status': self.show_online_status,
            'show_read_receipts': self.show_read_receipts,
            'content_filter': self.content_filter,
            'show_sensitive_content': self.show_sensitive_content,
            'auto_translate': self.auto_translate,
            'translate_language': self.translate_language,
            'high_contrast': self.high_contrast,
            'screen_reader': self.screen_reader,
            'keyboard_navigation': self.keyboard_navigation,
            'reduced_motion': self.reduced_motion,
            'two_factor_auth': self.two_factor_auth,
            'login_notifications': self.login_notifications,
            'session_timeout': self.session_timeout,
            'require_password_for_sensitive_actions': self.require_password_for_sensitive_actions,
            'data_processing_consent': self.data_processing_consent,
            'marketing_consent': self.marketing_consent,
            'analytics_consent': self.analytics_consent,
            'personalized_ads': self.personalized_ads,
            'account_visibility': self.account_visibility,
            'search_visibility': self.search_visibility,
            'profile_picture_visibility': self.profile_picture_visibility,
            'contact_info_visibility': self.contact_info_visibility,
            'activity_status': self.activity_status,
            'last_seen_visibility': self.last_seen_visibility,
            'typing_indicator': self.typing_indicator,
            'auto_backup_photos': self.auto_backup_photos,
            'auto_backup_videos': self.auto_backup_videos,
            'cloud_storage_enabled': self.cloud_storage_enabled,
            'storage_quota_warning': self.storage_quota_warning,
            'developer_mode': self.developer_mode,
            'beta_features': self.beta_features,
            'debug_mode': self.debug_mode,
            'api_access': self.api_access,
            'custom_settings': self.custom_settings,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
