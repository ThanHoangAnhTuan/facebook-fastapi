"""
Friend activity model for friend service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime

# Score thresholds
HIGH_SCORE_THRESHOLD = 0.7


class ActivityType(str, Enum):
    """Activity types"""

    FRIEND_ADDED = "friend_added"
    FRIEND_REMOVED = "friend_removed"
    FRIEND_REQUEST_SENT = "friend_request_sent"
    FRIEND_REQUEST_ACCEPTED = "friend_request_accepted"
    FRIEND_REQUEST_REJECTED = "friend_request_rejected"
    FRIEND_REQUEST_CANCELLED = "friend_request_cancelled"
    FRIEND_BLOCKED = "friend_blocked"
    FRIEND_UNBLOCKED = "friend_unblocked"
    FRIEND_MUTED = "friend_muted"
    FRIEND_UNMUTED = "friend_unmuted"
    FRIEND_ARCHIVED = "friend_archived"
    FRIEND_UNARCHIVED = "friend_unarchived"
    FRIEND_GROUP_CREATED = "friend_group_created"
    FRIEND_GROUP_UPDATED = "friend_group_updated"
    FRIEND_GROUP_DELETED = "friend_group_deleted"
    FRIEND_ADDED_TO_GROUP = "friend_added_to_group"
    FRIEND_REMOVED_FROM_GROUP = "friend_removed_from_group"
    FRIEND_PROFILE_UPDATED = "friend_profile_updated"
    FRIEND_STATUS_CHANGED = "friend_status_changed"
    FRIEND_INTERACTION = "friend_interaction"
    FRIEND_MILESTONE = "friend_milestone"
    FRIEND_ANNIVERSARY = "friend_anniversary"
    FRIEND_BIRTHDAY = "friend_birthday"
    FRIEND_ACHIEVEMENT = "friend_achievement"
    FRIEND_RECOMMENDATION = "friend_recommendation"
    FRIEND_SUGGESTION = "friend_suggestion"
    FRIEND_IMPORT = "friend_import"
    FRIEND_EXPORT = "friend_export"
    FRIEND_SYNC = "friend_sync"
    FRIEND_BACKUP = "friend_backup"
    FRIEND_RESTORE = "friend_restore"
    FRIEND_MIGRATION = "friend_migration"
    FRIEND_CLEANUP = "friend_cleanup"
    FRIEND_ANALYTICS = "friend_analytics"
    FRIEND_REPORT = "friend_report"
    FRIEND_MODERATION = "friend_moderation"
    FRIEND_APPEAL = "friend_appeal"
    FRIEND_SYSTEM = "friend_system"


class ActivityStatus(str, Enum):
    """Activity status"""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    ARCHIVED = "archived"


class FriendActivity(BaseDocument):
    """
    Friend activity model for tracking friend-related activities
    """

    # Basic information
    user_id = fields.ObjectIdField(required=True)
    activity_type = fields.StrField(required=True)
    status = fields.StrField(default=ActivityStatus.COMPLETED)

    # Activity details
    activity_description = fields.StrField(required=True, max_length=500)
    activity_data = fields.DictField(default=dict)  # Additional activity data

    # Activity participants
    target_user_id = fields.ObjectIdField(allow_none=True)  # User involved in activity
    friend_id = fields.ObjectIdField(allow_none=True)  # Friend involved in activity
    group_id = fields.ObjectIdField(allow_none=True)  # Group involved in activity

    # Activity metadata
    activity_source = fields.StrField(
        allow_none=True
    )  # "user", "system", "import", "api"
    activity_context = fields.StrField(allow_none=True)  # Additional context
    activity_tags = fields.ListField(fields.StrField(), default=list)

    # Activity timestamps
    activity_timestamp = fields.DateTimeField(default=get_current_utc_datetime)
    processed_at = fields.DateTimeField(allow_none=True)
    completed_at = fields.DateTimeField(allow_none=True)

    # Activity settings
    is_visible = fields.BoolField(default=True)
    is_public = fields.BoolField(default=False)
    is_notifiable = fields.BoolField(default=True)
    is_trackable = fields.BoolField(default=True)

    # Activity analytics
    view_count = fields.IntField(default=0)
    click_count = fields.IntField(default=0)
    share_count = fields.IntField(default=0)
    engagement_score = fields.FloatField(default=0.0)

    # Activity notifications
    notification_sent = fields.BoolField(default=False)
    notification_delivered = fields.BoolField(default=False)
    notification_read = fields.BoolField(default=False)

    # Activity relationships
    related_activities = fields.ListField(fields.ObjectIdField(), default=list)
    parent_activity_id = fields.ObjectIdField(allow_none=True)

    # Activity scoring
    importance_score = fields.FloatField(default=0.0)
    relevance_score = fields.FloatField(default=0.0)
    impact_score = fields.FloatField(default=0.0)

    # Activity moderation
    is_moderated = fields.BoolField(default=False)
    moderation_status = fields.StrField(allow_none=True)
    moderation_notes = fields.StrField(allow_none=True)
    moderated_by = fields.ObjectIdField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)

    # Activity context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)

    class Meta:
        collection_name = "friend_activities"
        indexes = [
            "user_id",
            "activity_type",
            "status",
            "target_user_id",
            "friend_id",
            "group_id",
            "activity_timestamp",
            "is_visible",
            "is_public",
            "is_notifiable",
            "created_at",
        ]

    def is_pending(self) -> bool:
        """Check if activity is pending"""
        return self.status == ActivityStatus.PENDING

    def is_processing(self) -> bool:
        """Check if activity is processing"""
        return self.status == ActivityStatus.PROCESSING

    def is_completed(self) -> bool:
        """Check if activity is completed"""
        return self.status == ActivityStatus.COMPLETED

    def is_failed(self) -> bool:
        """Check if activity is failed"""
        return self.status == ActivityStatus.FAILED

    def is_cancelled(self) -> bool:
        """Check if activity is cancelled"""
        return self.status == ActivityStatus.CANCELLED

    def is_expired(self) -> bool:
        """Check if activity is expired"""
        return self.status == ActivityStatus.EXPIRED

    def is_archived(self) -> bool:
        """Check if activity is archived"""
        return self.status == ActivityStatus.ARCHIVED

    def check_is_visible(self) -> bool:
        """Check if activity is visible"""
        return self.is_visible

    def check_is_public(self) -> bool:
        """Check if activity is public"""
        return self.is_public

    def check_is_notifiable(self) -> bool:
        """Check if activity is notifiable"""
        return self.is_notifiable

    def check_is_trackable(self) -> bool:
        """Check if activity is trackable"""
        return self.is_trackable

    def check_is_moderated(self) -> bool:
        """Check if activity is moderated"""
        return self.is_moderated

    def mark_pending(self):
        """Mark activity as pending"""
        self.status = ActivityStatus.PENDING

    def mark_processing(self):
        """Mark activity as processing"""
        self.status = ActivityStatus.PROCESSING
        self.processed_at = get_current_utc_datetime()

    def mark_completed(self):
        """Mark activity as completed"""
        self.status = ActivityStatus.COMPLETED
        self.completed_at = get_current_utc_datetime()

    def mark_failed(self):
        """Mark activity as failed"""
        self.status = ActivityStatus.FAILED
        self.completed_at = get_current_utc_datetime()

    def mark_cancelled(self):
        """Mark activity as cancelled"""
        self.status = ActivityStatus.CANCELLED
        self.completed_at = get_current_utc_datetime()

    def mark_expired(self):
        """Mark activity as expired"""
        self.status = ActivityStatus.EXPIRED
        self.completed_at = get_current_utc_datetime()

    def archive(self):
        """Archive activity"""
        self.status = ActivityStatus.ARCHIVED
        self.is_visible = False

    def set_visible(self, is_visible: bool):
        """Set activity visibility"""
        self.is_visible = is_visible

    def set_public(self, is_public: bool):
        """Set activity as public"""
        self.is_public = is_public

    def set_notifiable(self, is_notifiable: bool):
        """Set activity as notifiable"""
        self.is_notifiable = is_notifiable

    def set_trackable(self, is_trackable: bool):
        """Set activity as trackable"""
        self.is_trackable = is_trackable

    def set_activity_description(self, description: str):
        """Set activity description"""
        self.activity_description = description

    def add_activity_data(self, key: str, value: Any):
        """Add activity data"""
        if not self.activity_data:
            self.activity_data = {}
        self.activity_data[key] = value

    def get_activity_data(self, key: str, default: Any = None) -> Any:
        """Get activity data"""
        if not self.activity_data:
            return default
        return self.activity_data.get(key, default)

    def add_tag(self, tag: str):
        """Add activity tag"""
        if tag not in self.activity_tags:
            self.activity_tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove activity tag"""
        if tag in self.activity_tags:
            self.activity_tags.remove(tag)

    def increment_view(self):
        """Increment view count"""
        self.view_count += 1

    def increment_click(self):
        """Increment click count"""
        self.click_count += 1

    def increment_share(self):
        """Increment share count"""
        self.share_count += 1

    def set_engagement_score(self, score: float):
        """Set engagement score"""
        self.engagement_score = score

    def mark_notification_sent(self):
        """Mark notification as sent"""
        self.notification_sent = True

    def mark_notification_delivered(self):
        """Mark notification as delivered"""
        self.notification_delivered = True

    def mark_notification_read(self):
        """Mark notification as read"""
        self.notification_read = True

    def add_related_activity(self, activity_id: str):
        """Add related activity"""
        if activity_id not in self.related_activities:
            self.related_activities.append(activity_id)

    def remove_related_activity(self, activity_id: str):
        """Remove related activity"""
        if activity_id in self.related_activities:
            self.related_activities.remove(activity_id)

    def set_parent_activity(self, parent_activity_id: str):
        """Set parent activity"""
        self.parent_activity_id = parent_activity_id

    def set_scoring(
        self, importance_score: float, relevance_score: float, impact_score: float
    ):
        """Set activity scoring"""
        self.importance_score = importance_score
        self.relevance_score = relevance_score
        self.impact_score = impact_score

    def moderate(self, status: str, notes: str, moderated_by: str):
        """Moderate the activity"""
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

    def get_processing_time(self) -> int | None:
        """Get processing time in minutes"""
        if not self.processed_at or not self.activity_timestamp:
            return None

        processing_time = self.processed_at - self.activity_timestamp
        return int(processing_time.total_seconds() / 60)

    def get_completion_time(self) -> int | None:
        """Get completion time in minutes"""
        if not self.completed_at or not self.activity_timestamp:
            return None

        completion_time = self.completed_at - self.activity_timestamp
        return int(completion_time.total_seconds() / 60)

    def get_engagement_rate(self) -> float:
        """Calculate engagement rate"""
        if self.view_count == 0:
            return 0.0
        return ((self.click_count + self.share_count) / self.view_count) * 100

    def is_recent(self, hours: int = 24) -> bool:
        """Check if activity is recent"""
        if not self.activity_timestamp:
            return False

        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)
        return self.activity_timestamp > cutoff_time

    def is_important(self) -> bool:
        """Check if activity is important"""
        return self.importance_score > HIGH_SCORE_THRESHOLD

    def is_high_impact(self) -> bool:
        """Check if activity has high impact"""
        return self.impact_score > HIGH_SCORE_THRESHOLD

    def is_highly_relevant(self) -> bool:
        """Check if activity is highly relevant"""
        return self.relevance_score > HIGH_SCORE_THRESHOLD

    def to_dict(self) -> dict[str, Any]:
        """Convert activity to dictionary"""
        return {
            'id': str(self.id),
            'user_id': str(self.user_id),
            'activity_type': self.activity_type,
            'status': self.status,
            'activity_description': self.activity_description,
            'activity_data': self.activity_data,
            'target_user_id': str(self.target_user_id) if self.target_user_id else None,
            'friend_id': str(self.friend_id) if self.friend_id else None,
            'group_id': str(self.group_id) if self.group_id else None,
            'activity_source': self.activity_source,
            'activity_context': self.activity_context,
            'activity_tags': self.activity_tags,
            'activity_timestamp': self.activity_timestamp.isoformat(),
            'processed_at': (
                self.processed_at.isoformat() if self.processed_at else None
            ),
            'completed_at': (
                self.completed_at.isoformat() if self.completed_at else None
            ),
            'is_visible': self.is_visible,
            'is_public': self.is_public,
            'is_notifiable': self.is_notifiable,
            'is_trackable': self.is_trackable,
            'view_count': self.view_count,
            'click_count': self.click_count,
            'share_count': self.share_count,
            'engagement_score': self.engagement_score,
            'notification_sent': self.notification_sent,
            'notification_delivered': self.notification_delivered,
            'notification_read': self.notification_read,
            'related_activities': [
                str(activity) for activity in self.related_activities
            ],
            'parent_activity_id': (
                str(self.parent_activity_id) if self.parent_activity_id else None
            ),
            'importance_score': self.importance_score,
            'relevance_score': self.relevance_score,
            'impact_score': self.impact_score,
            'is_moderated': self.is_moderated,
            'moderation_status': self.moderation_status,
            'moderation_notes': self.moderation_notes,
            'moderated_by': str(self.moderated_by) if self.moderated_by else None,
            'moderated_at': (
                self.moderated_at.isoformat() if self.moderated_at else None
            ),
            'context': self.context,
            'source': self.source,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_user(
        cls,
        user_id: str,
        activity_type: str | None = None,
        limit: int = 100,
        skip: int = 0,
    ):
        """Find activities by user"""
        query = {'user_id': user_id}
        if activity_type:
            query['activity_type'] = activity_type
        return (
            cls.find(query).sort([('activity_timestamp', -1)]).limit(limit).skip(skip)
        )

    @classmethod
    async def find_by_friend(cls, user_id: str, friend_id: str, limit: int = 50):
        """Find activities by friend"""
        return (
            cls.find({'user_id': user_id, 'friend_id': friend_id})
            .sort([('activity_timestamp', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_by_group(cls, user_id: str, group_id: str, limit: int = 50):
        """Find activities by group"""
        return (
            cls.find({'user_id': user_id, 'group_id': group_id})
            .sort([('activity_timestamp', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_recent_activities(
        cls, user_id: str, hours: int = 24, limit: int = 50
    ):
        """Find recent activities"""
        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)

        return (
            cls.find({'user_id': user_id, 'activity_timestamp': {'$gte': cutoff_time}})
            .sort([('activity_timestamp', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_important_activities(
        cls, user_id: str, min_importance: float = HIGH_SCORE_THRESHOLD, limit: int = 50
    ):
        """Find important activities"""
        return (
            cls.find({'user_id': user_id, 'importance_score': {'$gte': min_importance}})
            .sort([('importance_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_high_impact_activities(
        cls, user_id: str, min_impact: float = HIGH_SCORE_THRESHOLD, limit: int = 50
    ):
        """Find high impact activities"""
        return (
            cls.find({'user_id': user_id, 'impact_score': {'$gte': min_impact}})
            .sort([('impact_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_public_activities(cls, user_id: str, limit: int = 50):
        """Find public activities"""
        return (
            cls.find({'user_id': user_id, 'is_public': True, 'is_visible': True})
            .sort([('activity_timestamp', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_notifiable_activities(cls, user_id: str, limit: int = 50):
        """Find notifiable activities"""
        return (
            cls.find(
                {'user_id': user_id, 'is_notifiable': True, 'notification_sent': False}
            )
            .sort([('activity_timestamp', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_pending_activities(cls, user_id: str, limit: int = 50):
        """Find pending activities"""
        return (
            cls.find({'user_id': user_id, 'status': ActivityStatus.PENDING})
            .sort([('activity_timestamp', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_failed_activities(cls, user_id: str, limit: int = 50):
        """Find failed activities"""
        return (
            cls.find({'user_id': user_id, 'status': ActivityStatus.FAILED})
            .sort([('activity_timestamp', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_related_activities(cls, activity_id: str):
        """Find related activities"""
        return cls.find({'related_activities': activity_id})

    @classmethod
    async def find_child_activities(cls, parent_activity_id: str):
        """Find child activities"""
        return cls.find({'parent_activity_id': parent_activity_id})

    @classmethod
    async def count_activities_by_user(
        cls, user_id: str, activity_type: str | None = None
    ) -> int:
        """Count activities by user"""
        query = {'user_id': user_id}
        if activity_type:
            query['activity_type'] = activity_type
        return await cls.count_documents(query)

    @classmethod
    async def count_activities_by_type(cls, activity_type: str) -> int:
        """Count activities by type"""
        return await cls.count_documents({'activity_type': activity_type})

    @classmethod
    async def count_pending_activities(cls, user_id: str) -> int:
        """Count pending activities"""
        return await cls.count_documents(
            {'user_id': user_id, 'status': ActivityStatus.PENDING}
        )

    @classmethod
    async def count_failed_activities(cls, user_id: str) -> int:
        """Count failed activities"""
        return await cls.count_documents(
            {'user_id': user_id, 'status': ActivityStatus.FAILED}
        )

    @classmethod
    async def cleanup_old_activities(cls, days: int = 90):
        """Clean up old activities"""
        cutoff_date = get_current_utc_datetime() - timedelta(days=days)

        old_activities = await cls.find(
            {
                'activity_timestamp': {'$lte': cutoff_date},
                'status': {
                    '$in': [
                        ActivityStatus.COMPLETED,
                        ActivityStatus.FAILED,
                        ActivityStatus.CANCELLED,
                    ]
                },
            }
        ).to_list(None)

        for activity in old_activities:
            await activity.delete()

        return len(old_activities)
