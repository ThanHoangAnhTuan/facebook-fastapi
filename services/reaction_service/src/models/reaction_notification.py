"""
Reaction notification model for reaction service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class NotificationType(str, Enum):
    """Notification types"""

    REACTION_RECEIVED = "reaction_received"
    REACTION_MILESTONE = "reaction_milestone"
    REACTION_TREND = "reaction_trend"
    REACTION_LEADERBOARD = "reaction_leaderboard"
    REACTION_ALERT = "reaction_alert"
    REACTION_SUMMARY = "reaction_summary"
    REACTION_ANALYTICS = "reaction_analytics"
    REACTION_MODERATION = "reaction_moderation"
    REACTION_APPEAL = "reaction_appeal"
    REACTION_SYSTEM = "reaction_system"


class ReactionNotification(BaseDocument):
    """
    Reaction notification model for managing reaction-related notifications
    """

    # Basic information
    user_id = fields.ObjectIdField(required=True)
    notification_type = fields.StrField(required=True)

    # Notification content
    title = fields.StrField(required=True, max_length=200)
    message = fields.StrField(required=True, max_length=1000)
    content_preview = fields.StrField(max_length=500, allow_none=True)

    # Notification target
    target_type = fields.StrField(allow_none=True)  # "post", "comment", "reply", "user"
    target_id = fields.ObjectIdField(allow_none=True)
    reaction_id = fields.ObjectIdField(allow_none=True)

    # Notification metadata
    notification_data = fields.DictField(default=dict)  # Additional notification data
    action_url = fields.StrField(allow_none=True)  # URL to navigate to when clicked
    action_type = fields.StrField(allow_none=True)  # "view", "reply", "like", "share"

    # Notification status
    is_read = fields.BoolField(default=False)
    is_delivered = fields.BoolField(default=False)
    is_sent = fields.BoolField(default=False)

    # Notification delivery
    delivery_method = fields.StrField(
        default="push"
    )  # "push", "email", "sms", "in_app"
    delivery_status = fields.StrField(
        default="pending"
    )  # "pending", "sent", "delivered", "failed", "bounced"
    delivery_attempts = fields.IntField(default=0)
    max_delivery_attempts = fields.IntField(default=3)

    # Notification timestamps
    sent_at = fields.DateTimeField(allow_none=True)
    delivered_at = fields.DateTimeField(allow_none=True)
    read_at = fields.DateTimeField(allow_none=True)
    expires_at = fields.DateTimeField(allow_none=True)

    # Notification priority
    priority = fields.StrField(default="normal")  # "low", "normal", "high", "urgent"
    urgency_score = fields.FloatField(default=0.0)  # 0-1 urgency score

    # Notification settings
    is_silent = fields.BoolField(default=False)
    is_persistent = fields.BoolField(default=True)
    is_actionable = fields.BoolField(default=True)

    # Notification grouping
    group_id = fields.StrField(allow_none=True)  # For grouping related notifications
    group_count = fields.IntField(default=1)  # Number of notifications in group

    # Notification analytics
    click_count = fields.IntField(default=0)
    view_count = fields.IntField(default=0)
    dismiss_count = fields.IntField(default=0)

    # Notification context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)

    # Notification moderation
    is_moderated = fields.BoolField(default=False)
    moderation_status = fields.StrField(allow_none=True)
    moderation_notes = fields.StrField(allow_none=True)
    moderated_by = fields.ObjectIdField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)

    class Meta:
        collection_name = "reaction_notifications"
        indexes = [
            "user_id",
            "notification_type",
            "target_type",
            "target_id",
            "reaction_id",
            "is_read",
            "is_delivered",
            "is_sent",
            "delivery_status",
            "priority",
            "group_id",
            "expires_at",
            "created_at",
        ]

    def is_reaction_received(self) -> bool:
        """Check if notification is reaction received"""
        return self.notification_type == NotificationType.REACTION_RECEIVED

    def is_reaction_milestone(self) -> bool:
        """Check if notification is reaction milestone"""
        return self.notification_type == NotificationType.REACTION_MILESTONE

    def is_reaction_trend(self) -> bool:
        """Check if notification is reaction trend"""
        return self.notification_type == NotificationType.REACTION_TREND

    def is_reaction_leaderboard(self) -> bool:
        """Check if notification is reaction leaderboard"""
        return self.notification_type == NotificationType.REACTION_LEADERBOARD

    def is_reaction_alert(self) -> bool:
        """Check if notification is reaction alert"""
        return self.notification_type == NotificationType.REACTION_ALERT

    def is_reaction_summary(self) -> bool:
        """Check if notification is reaction summary"""
        return self.notification_type == NotificationType.REACTION_SUMMARY

    def is_reaction_analytics(self) -> bool:
        """Check if notification is reaction analytics"""
        return self.notification_type == NotificationType.REACTION_ANALYTICS

    def is_reaction_moderation(self) -> bool:
        """Check if notification is reaction moderation"""
        return self.notification_type == NotificationType.REACTION_MODERATION

    def is_reaction_appeal(self) -> bool:
        """Check if notification is reaction appeal"""
        return self.notification_type == NotificationType.REACTION_APPEAL

    def is_reaction_system(self) -> bool:
        """Check if notification is reaction system"""
        return self.notification_type == NotificationType.REACTION_SYSTEM

    def is_expired(self) -> bool:
        """Check if notification has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def is_high_priority(self) -> bool:
        """Check if notification is high priority"""
        return self.priority in ["high", "urgent"]

    def is_urgent(self) -> bool:
        """Check if notification is urgent"""
        return self.priority == "urgent"

    def is_grouped(self) -> bool:
        """Check if notification is grouped"""
        return self.group_id is not None

    def mark_as_read(self):
        """Mark notification as read"""
        self.is_read = True
        self.read_at = get_current_utc_datetime()

    def mark_as_unread(self):
        """Mark notification as unread"""
        self.is_read = False
        self.read_at = None

    def mark_as_sent(self):
        """Mark notification as sent"""
        self.is_sent = True
        self.sent_at = get_current_utc_datetime()
        self.delivery_status = "sent"

    def mark_as_delivered(self):
        """Mark notification as delivered"""
        self.is_delivered = True
        self.delivered_at = get_current_utc_datetime()
        self.delivery_status = "delivered"

    def mark_as_failed(self):
        """Mark notification as failed"""
        self.delivery_status = "failed"
        self.delivery_attempts += 1

    def mark_as_bounced(self):
        """Mark notification as bounced"""
        self.delivery_status = "bounced"

    def increment_delivery_attempt(self):
        """Increment delivery attempt"""
        self.delivery_attempts += 1

    def can_retry_delivery(self) -> bool:
        """Check if delivery can be retried"""
        return self.delivery_attempts < self.max_delivery_attempts

    def set_priority(self, priority: str):
        """Set notification priority"""
        self.priority = priority

    def set_urgency_score(self, score: float):
        """Set urgency score (0-1)"""
        if 0 <= score <= 1:
            self.urgency_score = score

    def set_silent(self, is_silent: bool):
        """Set notification as silent"""
        self.is_silent = is_silent

    def set_persistent(self, is_persistent: bool):
        """Set notification as persistent"""
        self.is_persistent = is_persistent

    def set_actionable(self, is_actionable: bool):
        """Set notification as actionable"""
        self.is_actionable = is_actionable

    def set_group(self, group_id: str, group_count: int = 1):
        """Set notification group"""
        self.group_id = group_id
        self.group_count = group_count

    def ungroup(self):
        """Remove notification from group"""
        self.group_id = None
        self.group_count = 1

    def increment_click(self):
        """Increment click count"""
        self.click_count += 1

    def increment_view(self):
        """Increment view count"""
        self.view_count += 1

    def increment_dismiss(self):
        """Increment dismiss count"""
        self.dismiss_count += 1

    def set_expiration(self, hours: int):
        """Set notification expiration"""
        self.expires_at = get_current_utc_datetime() + timedelta(hours=hours)

    def set_action(self, action_type: str, action_url: str):
        """Set notification action"""
        self.action_type = action_type
        self.action_url = action_url

    def add_notification_data(self, key: str, value: Any):
        """Add notification data"""
        if not self.notification_data:
            self.notification_data = {}
        self.notification_data[key] = value

    def get_notification_data(self, key: str, default: Any = None) -> Any:
        """Get notification data"""
        if not self.notification_data:
            return default
        return self.notification_data.get(key, default)

    def moderate(self, status: str, notes: str, moderated_by: str):
        """Moderate the notification"""
        self.is_moderated = True
        self.moderation_status = status
        self.moderation_notes = notes
        self.moderated_by = moderated_by
        self.moderated_at = get_current_utc_datetime()

    def set_context(self, key: str, value: Any):
        """Set context data"""
        if not self.context:
            self.context = {}
        self.context[key] = value

    def get_context(self, key: str, default: Any = None) -> Any:
        """Get context data"""
        if not self.context:
            return default
        return self.context.get(key, default)

    def get_engagement_rate(self) -> float:
        """Calculate engagement rate"""
        if self.view_count == 0:
            return 0.0
        return (self.click_count / self.view_count) * 100

    def get_dismissal_rate(self) -> float:
        """Calculate dismissal rate"""
        if self.view_count == 0:
            return 0.0
        return (self.dismiss_count / self.view_count) * 100

    def is_recent(self, hours: int = 24) -> bool:
        """Check if notification is recent"""
        if not self.created_at:
            return False

        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)
        return self.created_at > cutoff_time

    def to_dict(self) -> dict[str, Any]:
        """Convert notification to dictionary"""
        return {
            'id': str(self.id),
            'user_id': str(self.user_id),
            'notification_type': self.notification_type,
            'title': self.title,
            'message': self.message,
            'content_preview': self.content_preview,
            'target_type': self.target_type,
            'target_id': str(self.target_id) if self.target_id else None,
            'reaction_id': str(self.reaction_id) if self.reaction_id else None,
            'notification_data': self.notification_data,
            'action_url': self.action_url,
            'action_type': self.action_type,
            'is_read': self.is_read,
            'is_delivered': self.is_delivered,
            'is_sent': self.is_sent,
            'delivery_method': self.delivery_method,
            'delivery_status': self.delivery_status,
            'delivery_attempts': self.delivery_attempts,
            'max_delivery_attempts': self.max_delivery_attempts,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'delivered_at': (
                self.delivered_at.isoformat() if self.delivered_at else None
            ),
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'priority': self.priority,
            'urgency_score': self.urgency_score,
            'is_silent': self.is_silent,
            'is_persistent': self.is_persistent,
            'is_actionable': self.is_actionable,
            'group_id': self.group_id,
            'group_count': self.group_count,
            'click_count': self.click_count,
            'view_count': self.view_count,
            'dismiss_count': self.dismiss_count,
            'context': self.context,
            'source': self.source,
            'is_moderated': self.is_moderated,
            'moderation_status': self.moderation_status,
            'moderation_notes': self.moderation_notes,
            'moderated_by': str(self.moderated_by) if self.moderated_by else None,
            'moderated_at': (
                self.moderated_at.isoformat() if self.moderated_at else None
            ),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_user(cls, user_id: str, limit: int = 50, skip: int = 0):
        """Find notifications by user"""
        return (
            cls.find({'user_id': user_id})
            .sort([('created_at', -1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_unread_by_user(cls, user_id: str, limit: int = 20):
        """Find unread notifications by user"""
        return (
            cls.find({'user_id': user_id, 'is_read': False})
            .sort([('created_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_by_type(cls, notification_type: str, limit: int = 100):
        """Find notifications by type"""
        return (
            cls.find({'notification_type': notification_type})
            .sort([('created_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_pending_delivery(cls, limit: int = 100):
        """Find pending delivery notifications"""
        return cls.find(
            {
                'delivery_status': 'pending',
                'delivery_attempts': {'$lt': '$max_delivery_attempts'},
            }
        ).limit(limit)

    @classmethod
    async def find_failed_delivery(cls, limit: int = 50):
        """Find failed delivery notifications"""
        return cls.find({'delivery_status': 'failed'}).limit(limit)

    @classmethod
    async def find_high_priority(cls, limit: int = 50):
        """Find high priority notifications"""
        return (
            cls.find({'priority': {'$in': ['high', 'urgent']}})
            .sort([('urgency_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_expired(cls, limit: int = 100):
        """Find expired notifications"""
        return cls.find({'expires_at': {'$lte': get_current_utc_datetime()}}).limit(
            limit
        )

    @classmethod
    async def find_by_group(cls, group_id: str):
        """Find notifications by group"""
        return cls.find({'group_id': group_id})

    @classmethod
    async def find_by_target(cls, target_type: str, target_id: str, limit: int = 50):
        """Find notifications by target"""
        return (
            cls.find({'target_type': target_type, 'target_id': target_id})
            .sort([('created_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_by_reaction(cls, reaction_id: str, limit: int = 50):
        """Find notifications by reaction"""
        return (
            cls.find({'reaction_id': reaction_id})
            .sort([('created_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def count_unread_by_user(cls, user_id: str) -> int:
        """Count unread notifications for user"""
        return await cls.count_documents({'user_id': user_id, 'is_read': False})

    @classmethod
    async def count_by_type(cls, notification_type: str) -> int:
        """Count notifications by type"""
        return await cls.count_documents({'notification_type': notification_type})

    @classmethod
    async def mark_all_as_read(cls, user_id: str):
        """Mark all notifications as read for user"""
        await cls.update_many(
            {'user_id': user_id, 'is_read': False},
            {'$set': {'is_read': True, 'read_at': get_current_utc_datetime()}},
        )

    @classmethod
    async def cleanup_expired_notifications(cls):
        """Clean up expired notifications"""
        expired_notifications = await cls.find_expired().to_list(None)

        for notification in expired_notifications:
            await notification.delete()

        return len(expired_notifications)

    @classmethod
    async def cleanup_old_notifications(cls, days: int = 30):
        """Clean up old notifications"""
        cutoff_date = get_current_utc_datetime() - timedelta(days=days)

        old_notifications = await cls.find(
            {'created_at': {'$lte': cutoff_date}, 'is_read': True}
        ).to_list(None)

        for notification in old_notifications:
            await notification.delete()

        return len(old_notifications)
