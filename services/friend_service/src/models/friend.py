"""
Friend model for friend service
"""

from datetime import datetime, timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class FriendStatus(str, Enum):
    """Friend status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    BLOCKED = "blocked"
    MUTED = "muted"
    ARCHIVED = "archived"
    DELETED = "deleted"


class FriendType(str, Enum):
    """Friend types"""

    CLOSE_FRIEND = "close_friend"
    FAMILY = "family"
    COLLEAGUE = "colleague"
    ACQUAINTANCE = "acquaintance"
    SCHOOL_FRIEND = "school_friend"
    WORK_FRIEND = "work_friend"
    NEIGHBOR = "neighbor"
    ONLINE_FRIEND = "online_friend"
    MUTUAL_FRIEND = "mutual_friend"
    CELEBRITY = "celebrity"
    BUSINESS = "business"
    OTHER = "other"


class Friend(BaseDocument):
    """
    Friend model for managing friend relationships
    """

    # Basic information
    user_id = fields.ObjectIdField(required=True)
    friend_id = fields.ObjectIdField(required=True)

    # Friend relationship
    friend_type = fields.StrField(default=FriendType.ACQUAINTANCE)
    status = fields.StrField(default=FriendStatus.ACTIVE)

    # Friend metadata
    nickname = fields.StrField(max_length=100, allow_none=True)
    notes = fields.StrField(max_length=500, allow_none=True)
    tags = fields.ListField(fields.StrField(), default=list)

    # Friend settings
    is_close_friend = fields.BoolField(default=False)
    is_family = fields.BoolField(default=False)
    is_colleague = fields.BoolField(default=False)
    is_muted = fields.BoolField(default=False)
    is_archived = fields.BoolField(default=False)

    # Friend visibility
    is_visible = fields.BoolField(default=True)
    visibility_settings = fields.DictField(default=dict)

    # Friend interaction
    interaction_count = fields.IntField(default=0)
    last_interaction_at = fields.DateTimeField(allow_none=True)
    last_interaction_type = fields.StrField(allow_none=True)

    # Friend activity
    activity_score = fields.FloatField(default=0.0)
    engagement_score = fields.FloatField(default=0.0)
    closeness_score = fields.FloatField(default=0.0)

    # Friend statistics
    messages_count = fields.IntField(default=0)
    posts_liked_count = fields.IntField(default=0)
    posts_commented_count = fields.IntField(default=0)
    posts_shared_count = fields.IntField(default=0)
    photos_tagged_count = fields.IntField(default=0)
    events_attended_count = fields.IntField(default=0)

    # Friend timeline
    friendship_started_at = fields.DateTimeField(default=get_current_utc_datetime)
    friendship_anniversary = fields.DateTimeField(allow_none=True)
    friendship_duration_days = fields.IntField(default=0)

    # Friend groups
    friend_groups = fields.ListField(fields.ObjectIdField(), default=list)
    primary_group = fields.ObjectIdField(allow_none=True)

    # Friend recommendations
    recommendation_score = fields.FloatField(default=0.0)
    recommendation_reasons = fields.ListField(fields.StrField(), default=list)

    # Friend privacy
    privacy_level = fields.StrField(
        default="friends"
    )  # "public", "friends", "close_friends", "custom"
    privacy_settings = fields.DictField(default=dict)

    # Friend notifications
    notification_settings = fields.DictField(default=dict)
    is_notification_enabled = fields.BoolField(default=True)

    # Friend context
    context = fields.DictField(default=dict)
    source = fields.StrField(
        allow_none=True
    )  # "manual", "suggestion", "import", "mutual"

    # Friend analytics
    mutual_friends_count = fields.IntField(default=0)
    mutual_interests_count = fields.IntField(default=0)
    common_groups_count = fields.IntField(default=0)

    class Meta:
        collection_name = "friends"
        indexes = [
            ("user_id", "friend_id"),
            "user_id",
            "friend_id",
            "friend_type",
            "status",
            "is_close_friend",
            "is_family",
            "is_colleague",
            "is_muted",
            "is_archived",
            "friendship_started_at",
            "last_interaction_at",
            "activity_score",
            "engagement_score",
            "closeness_score",
            "created_at",
        ]

    def is_active(self) -> bool:
        """Check if friend is active"""
        return self.status == FriendStatus.ACTIVE

    def is_inactive(self) -> bool:
        """Check if friend is inactive"""
        return self.status == FriendStatus.INACTIVE

    def is_blocked(self) -> bool:
        """Check if friend is blocked"""
        return self.status == FriendStatus.BLOCKED

    def check_is_muted(self) -> bool:
        """Check if friend is muted"""
        return self.status == FriendStatus.MUTED or self.is_muted

    def check_is_archived(self) -> bool:
        """Check if friend is archived"""
        return self.status == FriendStatus.ARCHIVED or self.is_archived

    def is_deleted(self) -> bool:
        """Check if friend is deleted"""
        return self.status == FriendStatus.DELETED

    def check_is_close_friend(self) -> bool:
        """Check if friend is close friend"""
        return self.is_close_friend or self.friend_type == FriendType.CLOSE_FRIEND

    def check_is_family(self) -> bool:
        """Check if friend is family"""
        return self.is_family or self.friend_type == FriendType.FAMILY

    def check_is_colleague(self) -> bool:
        """Check if friend is colleague"""
        return self.is_colleague or self.friend_type == FriendType.COLLEAGUE

    def check_is_visible(self) -> bool:
        """Check if friend is visible"""
        return self.is_visible

    def activate(self):
        """Activate friend relationship"""
        self.status = FriendStatus.ACTIVE
        self.is_visible = True

    def deactivate(self):
        """Deactivate friend relationship"""
        self.status = FriendStatus.INACTIVE
        self.is_visible = False

    def block(self):
        """Block friend"""
        self.status = FriendStatus.BLOCKED
        self.is_visible = False

    def unblock(self):
        """Unblock friend"""
        if self.status == FriendStatus.BLOCKED:
            self.status = FriendStatus.ACTIVE
            self.is_visible = True

    def mute(self):
        """Mute friend"""
        self.status = FriendStatus.MUTED
        self.is_muted = True

    def unmute(self):
        """Unmute friend"""
        if self.status == FriendStatus.MUTED:
            self.status = FriendStatus.ACTIVE
        self.is_muted = False

    def archive(self):
        """Archive friend"""
        self.status = FriendStatus.ARCHIVED
        self.is_archived = True
        self.is_visible = False

    def unarchive(self):
        """Unarchive friend"""
        if self.status == FriendStatus.ARCHIVED:
            self.status = FriendStatus.ACTIVE
        self.is_archived = False
        self.is_visible = True

    def delete_friend(self):
        """Soft delete friend relationship"""
        self.status = FriendStatus.DELETED
        self.is_visible = False

    def restore(self):
        """Restore deleted friend"""
        if self.status == FriendStatus.DELETED:
            self.status = FriendStatus.ACTIVE
            self.is_visible = True

    def set_friend_type(self, friend_type: str):
        """Set friend type"""
        self.friend_type = friend_type

        # Update boolean flags based on type
        if friend_type == FriendType.CLOSE_FRIEND:
            self.is_close_friend = True
        elif friend_type == FriendType.FAMILY:
            self.is_family = True
        elif friend_type == FriendType.COLLEAGUE:
            self.is_colleague = True

    def set_nickname(self, nickname: str):
        """Set friend nickname"""
        self.nickname = nickname

    def set_notes(self, notes: str):
        """Set friend notes"""
        self.notes = notes

    def add_tag(self, tag: str):
        """Add friend tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove friend tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def set_visibility_setting(self, key: str, value: Any):
        """Set visibility setting"""
        if not self.visibility_settings:
            self.visibility_settings = {}
        self.visibility_settings[key] = value

    def get_visibility_setting(self, key: str, default: Any = None) -> Any:
        """Get visibility setting"""
        if not self.visibility_settings:
            return default
        return self.visibility_settings.get(key, default)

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

    def set_notification_setting(self, key: str, value: Any):
        """Set notification setting"""
        if not self.notification_settings:
            self.notification_settings = {}
        self.notification_settings[key] = value

    def get_notification_setting(self, key: str, default: Any = None) -> Any:
        """Get notification setting"""
        if not self.notification_settings:
            return default
        return self.notification_settings.get(key, default)

    def record_interaction(self, interaction_type: str):
        """Record friend interaction"""
        self.interaction_count += 1
        self.last_interaction_at = get_current_utc_datetime()
        self.last_interaction_type = interaction_type

    def increment_messages(self):
        """Increment messages count"""
        self.messages_count += 1
        self.record_interaction("message")

    def increment_posts_liked(self):
        """Increment posts liked count"""
        self.posts_liked_count += 1
        self.record_interaction("like")

    def increment_posts_commented(self):
        """Increment posts commented count"""
        self.posts_commented_count += 1
        self.record_interaction("comment")

    def increment_posts_shared(self):
        """Increment posts shared count"""
        self.posts_shared_count += 1
        self.record_interaction("share")

    def increment_photos_tagged(self):
        """Increment photos tagged count"""
        self.photos_tagged_count += 1
        self.record_interaction("tag")

    def increment_events_attended(self):
        """Increment events attended count"""
        self.events_attended_count += 1
        self.record_interaction("event")

    def set_activity_score(self, score: float):
        """Set activity score"""
        self.activity_score = score

    def set_engagement_score(self, score: float):
        """Set engagement score"""
        self.engagement_score = score

    def set_closeness_score(self, score: float):
        """Set closeness score"""
        self.closeness_score = score

    def add_friend_group(self, group_id: str):
        """Add friend to group"""
        if group_id not in self.friend_groups:
            self.friend_groups.append(group_id)

    def remove_friend_group(self, group_id: str):
        """Remove friend from group"""
        if group_id in self.friend_groups:
            self.friend_groups.remove(group_id)

    def set_primary_group(self, group_id: str):
        """Set primary friend group"""
        self.primary_group = group_id
        if group_id not in self.friend_groups:
            self.add_friend_group(group_id)

    def set_recommendation_score(self, score: float, reasons: list[str] | None = None):
        """Set recommendation score and reasons"""
        self.recommendation_score = score
        if reasons:
            self.recommendation_reasons = reasons

    def set_privacy_level(self, level: str):
        """Set privacy level"""
        self.privacy_level = level

    def enable_notifications(self):
        """Enable notifications"""
        self.is_notification_enabled = True

    def disable_notifications(self):
        """Disable notifications"""
        self.is_notification_enabled = False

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

    def calculate_friendship_duration(self):
        """Calculate friendship duration in days"""
        if self.friendship_started_at:
            duration = get_current_utc_datetime() - self.friendship_started_at
            self.friendship_duration_days = duration.days

    def set_friendship_anniversary(self, anniversary_date: datetime):
        """Set friendship anniversary"""
        self.friendship_anniversary = anniversary_date

    def get_total_interactions(self) -> int:
        """Get total interactions count"""
        return (
            self.messages_count
            + self.posts_liked_count
            + self.posts_commented_count
            + self.posts_shared_count
            + self.photos_tagged_count
            + self.events_attended_count
        )

    def get_engagement_rate(self) -> float:
        """Calculate engagement rate"""
        if self.friendship_duration_days == 0:
            return 0.0
        return (self.get_total_interactions() / self.friendship_duration_days) * 100

    def is_recent_friend(self, days: int = 30) -> bool:
        """Check if friend is recent"""
        if not self.friendship_started_at:
            return False

        cutoff_date = get_current_utc_datetime() - timedelta(days=days)
        return self.friendship_started_at > cutoff_date

    def is_active_friend(self, days: int = 7) -> bool:
        """Check if friend is active recently"""
        if not self.last_interaction_at:
            return False

        cutoff_date = get_current_utc_datetime() - timedelta(days=days)
        return self.last_interaction_at > cutoff_date

    def to_dict(self) -> dict[str, Any]:
        """Convert friend to dictionary"""
        return {
            'id': str(self.id),
            'user_id': str(self.user_id),
            'friend_id': str(self.friend_id),
            'friend_type': self.friend_type,
            'status': self.status,
            'nickname': self.nickname,
            'notes': self.notes,
            'tags': self.tags,
            'is_close_friend': self.is_close_friend,
            'is_family': self.is_family,
            'is_colleague': self.is_colleague,
            'is_muted': self.is_muted,
            'is_archived': self.is_archived,
            'is_visible': self.is_visible,
            'visibility_settings': self.visibility_settings,
            'interaction_count': self.interaction_count,
            'last_interaction_at': (
                self.last_interaction_at.isoformat()
                if self.last_interaction_at
                else None
            ),
            'last_interaction_type': self.last_interaction_type,
            'activity_score': self.activity_score,
            'engagement_score': self.engagement_score,
            'closeness_score': self.closeness_score,
            'messages_count': self.messages_count,
            'posts_liked_count': self.posts_liked_count,
            'posts_commented_count': self.posts_commented_count,
            'posts_shared_count': self.posts_shared_count,
            'photos_tagged_count': self.photos_tagged_count,
            'events_attended_count': self.events_attended_count,
            'friendship_started_at': self.friendship_started_at.isoformat(),
            'friendship_anniversary': (
                self.friendship_anniversary.isoformat()
                if self.friendship_anniversary
                else None
            ),
            'friendship_duration_days': self.friendship_duration_days,
            'friend_groups': [str(group) for group in self.friend_groups],
            'primary_group': str(self.primary_group) if self.primary_group else None,
            'recommendation_score': self.recommendation_score,
            'recommendation_reasons': self.recommendation_reasons,
            'privacy_level': self.privacy_level,
            'privacy_settings': self.privacy_settings,
            'notification_settings': self.notification_settings,
            'is_notification_enabled': self.is_notification_enabled,
            'context': self.context,
            'source': self.source,
            'mutual_friends_count': self.mutual_friends_count,
            'mutual_interests_count': self.mutual_interests_count,
            'common_groups_count': self.common_groups_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_user(
        cls, user_id: str, status: str | None = None, limit: int = 100, skip: int = 0
    ):
        """Find friends by user"""
        query = {'user_id': user_id}
        if status:
            query['status'] = status
        return (
            cls.find(query)
            .sort([('friendship_started_at', -1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_by_friend(
        cls,
        friend_id: str,
        status: str | None = None,
        limit: int = 100,
        skip: int = 0,
    ):
        """Find friends by friend ID"""
        query = {'friend_id': friend_id}
        if status:
            query['status'] = status
        return (
            cls.find(query)
            .sort([('friendship_started_at', -1)])
            .limit(limit)
            .skip(skip)
        )

    @classmethod
    async def find_friendship(cls, user_id: str, friend_id: str):
        """Find specific friendship"""
        return await cls.find_one({'user_id': user_id, 'friend_id': friend_id})

    @classmethod
    async def find_close_friends(cls, user_id: str, limit: int = 50):
        """Find close friends"""
        return (
            cls.find(
                {
                    'user_id': user_id,
                    'is_close_friend': True,
                    'status': FriendStatus.ACTIVE,
                }
            )
            .sort([('closeness_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_family(cls, user_id: str, limit: int = 50):
        """Find family members"""
        return (
            cls.find(
                {'user_id': user_id, 'is_family': True, 'status': FriendStatus.ACTIVE}
            )
            .sort([('friendship_started_at', 1)])
            .limit(limit)
        )

    @classmethod
    async def find_colleagues(cls, user_id: str, limit: int = 50):
        """Find colleagues"""
        return (
            cls.find(
                {
                    'user_id': user_id,
                    'is_colleague': True,
                    'status': FriendStatus.ACTIVE,
                }
            )
            .sort([('friendship_started_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_muted_friends(cls, user_id: str, limit: int = 50):
        """Find muted friends"""
        return (
            cls.find({'user_id': user_id, 'is_muted': True})
            .sort([('last_interaction_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_archived_friends(cls, user_id: str, limit: int = 50):
        """Find archived friends"""
        return (
            cls.find({'user_id': user_id, 'is_archived': True})
            .sort([('friendship_started_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_blocked_friends(cls, user_id: str, limit: int = 50):
        """Find blocked friends"""
        return (
            cls.find({'user_id': user_id, 'status': FriendStatus.BLOCKED})
            .sort([('created_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_recent_friends(cls, user_id: str, days: int = 30, limit: int = 50):
        """Find recent friends"""
        cutoff_date = get_current_utc_datetime() - timedelta(days=days)

        return (
            cls.find(
                {
                    'user_id': user_id,
                    'friendship_started_at': {'$gte': cutoff_date},
                    'status': FriendStatus.ACTIVE,
                }
            )
            .sort([('friendship_started_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_active_friends(cls, user_id: str, days: int = 7, limit: int = 50):
        """Find active friends"""
        cutoff_date = get_current_utc_datetime() - timedelta(days=days)

        return (
            cls.find(
                {
                    'user_id': user_id,
                    'last_interaction_at': {'$gte': cutoff_date},
                    'status': FriendStatus.ACTIVE,
                }
            )
            .sort([('last_interaction_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_friends_by_group(cls, user_id: str, group_id: str, limit: int = 50):
        """Find friends by group"""
        return (
            cls.find(
                {
                    'user_id': user_id,
                    'friend_groups': group_id,
                    'status': FriendStatus.ACTIVE,
                }
            )
            .sort([('friendship_started_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_mutual_friends(cls, user1_id: str, user2_id: str, limit: int = 50):
        """Find mutual friends between two users"""
        # This would require a more complex query to find mutual friends
        # For now, return empty list
        return []

    @classmethod
    async def count_friends_by_user(
        cls, user_id: str, status: str | None = None
    ) -> int:
        """Count friends by user"""
        query = {'user_id': user_id}
        if status:
            query['status'] = status
        return await cls.count_documents(query)

    @classmethod
    async def count_close_friends(cls, user_id: str) -> int:
        """Count close friends"""
        return await cls.count_documents(
            {'user_id': user_id, 'is_close_friend': True, 'status': FriendStatus.ACTIVE}
        )

    @classmethod
    async def count_family_members(cls, user_id: str) -> int:
        """Count family members"""
        return await cls.count_documents(
            {'user_id': user_id, 'is_family': True, 'status': FriendStatus.ACTIVE}
        )

    @classmethod
    async def count_colleagues(cls, user_id: str) -> int:
        """Count colleagues"""
        return await cls.count_documents(
            {'user_id': user_id, 'is_colleague': True, 'status': FriendStatus.ACTIVE}
        )
