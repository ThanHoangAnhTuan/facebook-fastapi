"""
Friend group model for friend service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class GroupType(str, Enum):
    """Group types"""

    CLOSE_FRIENDS = "close_friends"
    FAMILY = "family"
    COLLEAGUES = "colleagues"
    SCHOOL_FRIENDS = "school_friends"
    WORK_FRIENDS = "work_friends"
    NEIGHBORS = "neighbors"
    ONLINE_FRIENDS = "online_friends"
    MUTUAL_FRIENDS = "mutual_friends"
    BUSINESS_CONTACTS = "business_contacts"
    ACQUAINTANCES = "acquaintances"
    CUSTOM = "custom"


class GroupStatus(str, Enum):
    """Group status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"
    DELETED = "deleted"
    HIDDEN = "hidden"


class FriendGroup(BaseDocument):
    """
    Friend group model for managing friend groups
    """

    # Basic information
    user_id = fields.ObjectIdField(required=True)
    group_name = fields.StrField(required=True, max_length=100)
    group_description = fields.StrField(max_length=500, allow_none=True)

    # Group details
    group_type = fields.StrField(default=GroupType.CUSTOM)
    status = fields.StrField(default=GroupStatus.ACTIVE)

    # Group metadata
    group_color = fields.StrField(allow_none=True)  # Hex color code
    group_icon = fields.StrField(allow_none=True)  # Icon identifier
    group_tags = fields.ListField(fields.StrField(), default=list)

    # Group settings
    is_default = fields.BoolField(default=False)
    is_public = fields.BoolField(default=False)
    is_visible = fields.BoolField(default=True)
    is_editable = fields.BoolField(default=True)

    # Group members
    members = fields.ListField(fields.ObjectIdField(), default=list)
    member_count = fields.IntField(default=0)
    max_members = fields.IntField(allow_none=True)

    # Group permissions
    permissions = fields.DictField(default=dict)
    privacy_settings = fields.DictField(default=dict)

    # Group activity
    activity_count = fields.IntField(default=0)
    last_activity_at = fields.DateTimeField(allow_none=True)
    last_activity_type = fields.StrField(allow_none=True)

    # Group statistics
    total_interactions = fields.IntField(default=0)
    total_messages = fields.IntField(default=0)
    total_posts = fields.IntField(default=0)
    total_events = fields.IntField(default=0)

    # Group engagement
    engagement_score = fields.FloatField(default=0.0)
    activity_score = fields.FloatField(default=0.0)
    cohesion_score = fields.FloatField(default=0.0)

    # Group notifications
    notification_settings = fields.DictField(default=dict)
    is_notification_enabled = fields.BoolField(default=True)

    # Group timeline
    created_at = fields.DateTimeField(default=get_current_utc_datetime)
    last_modified_at = fields.DateTimeField(default=get_current_utc_datetime)

    # Group context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)

    # Group analytics
    member_activity_distribution = fields.DictField(default=dict)
    interaction_patterns = fields.DictField(default=dict)
    growth_rate = fields.FloatField(default=0.0)

    class Meta:
        collection_name = "friend_groups"
        indexes = [
            "user_id",
            "group_name",
            "group_type",
            "status",
            "is_default",
            "is_public",
            "is_visible",
            "member_count",
            "last_activity_at",
            "created_at",
        ]

    def is_active(self) -> bool:
        """Check if group is active"""
        return self.status == GroupStatus.ACTIVE

    def is_inactive(self) -> bool:
        """Check if group is inactive"""
        return self.status == GroupStatus.INACTIVE

    def is_archived(self) -> bool:
        """Check if group is archived"""
        return self.status == GroupStatus.ARCHIVED

    def is_deleted(self) -> bool:
        """Check if group is deleted"""
        return self.status == GroupStatus.DELETED

    def is_hidden(self) -> bool:
        """Check if group is hidden"""
        return self.status == GroupStatus.HIDDEN

    def check_is_default(self) -> bool:
        """Check if group is default"""
        return self.is_default

    def check_is_public(self) -> bool:
        """Check if group is public"""
        return self.is_public

    def check_is_visible(self) -> bool:
        """Check if group is visible"""
        return self.is_visible

    def check_is_editable(self) -> bool:
        """Check if group is editable"""
        return self.is_editable

    def is_full(self) -> bool:
        """Check if group is full"""
        if not self.max_members:
            return False
        return self.member_count >= self.max_members

    def activate(self):
        """Activate group"""
        self.status = GroupStatus.ACTIVE
        self.is_visible = True

    def deactivate(self):
        """Deactivate group"""
        self.status = GroupStatus.INACTIVE
        self.is_visible = False

    def archive(self):
        """Archive group"""
        self.status = GroupStatus.ARCHIVED
        self.is_visible = False

    def unarchive(self):
        """Unarchive group"""
        if self.status == GroupStatus.ARCHIVED:
            self.status = GroupStatus.ACTIVE
            self.is_visible = True

    def hide(self):
        """Hide group"""
        self.status = GroupStatus.HIDDEN
        self.is_visible = False

    def show(self):
        """Show group"""
        if self.status == GroupStatus.HIDDEN:
            self.status = GroupStatus.ACTIVE
        self.is_visible = True

    def delete_group(self):
        """Soft delete group"""
        self.status = GroupStatus.DELETED
        self.is_visible = False

    def restore(self):
        """Restore deleted group"""
        if self.status == GroupStatus.DELETED:
            self.status = GroupStatus.ACTIVE
            self.is_visible = True

    def set_group_name(self, name: str):
        """Set group name"""
        self.group_name = name
        self.last_modified_at = get_current_utc_datetime()

    def set_group_description(self, description: str):
        """Set group description"""
        self.group_description = description
        self.last_modified_at = get_current_utc_datetime()

    def set_group_type(self, group_type: str):
        """Set group type"""
        self.group_type = group_type
        self.last_modified_at = get_current_utc_datetime()

    def set_group_color(self, color: str):
        """Set group color"""
        self.group_color = color
        self.last_modified_at = get_current_utc_datetime()

    def set_group_icon(self, icon: str):
        """Set group icon"""
        self.group_icon = icon
        self.last_modified_at = get_current_utc_datetime()

    def add_tag(self, tag: str):
        """Add group tag"""
        if tag not in self.group_tags:
            self.group_tags.append(tag)
            self.last_modified_at = get_current_utc_datetime()

    def remove_tag(self, tag: str):
        """Remove group tag"""
        if tag in self.group_tags:
            self.group_tags.remove(tag)
            self.last_modified_at = get_current_utc_datetime()

    def set_default(self, is_default: bool):
        """Set group as default"""
        self.is_default = is_default
        self.last_modified_at = get_current_utc_datetime()

    def set_public(self, is_public: bool):
        """Set group as public"""
        self.is_public = is_public
        self.last_modified_at = get_current_utc_datetime()

    def set_editable(self, is_editable: bool):
        """Set group as editable"""
        self.is_editable = is_editable
        self.last_modified_at = get_current_utc_datetime()

    def set_max_members(self, max_members: int):
        """Set maximum members"""
        self.max_members = max_members
        self.last_modified_at = get_current_utc_datetime()

    def add_member(self, member_id: str):
        """Add member to group"""
        if member_id not in self.members and not self.is_full():
            self.members.append(member_id)
            self.member_count += 1
            self.last_modified_at = get_current_utc_datetime()

    def remove_member(self, member_id: str):
        """Remove member from group"""
        if member_id in self.members:
            self.members.remove(member_id)
            self.member_count = max(0, self.member_count - 1)
            self.last_modified_at = get_current_utc_datetime()

    def is_member(self, member_id: str) -> bool:
        """Check if user is member"""
        return member_id in self.members

    def set_permission(self, key: str, value: Any):
        """Set group permission"""
        if not self.permissions:
            self.permissions = {}
        self.permissions[key] = value
        self.last_modified_at = get_current_utc_datetime()

    def get_permission(self, key: str, default: Any = None) -> Any:
        """Get group permission"""
        if not self.permissions:
            return default
        return self.permissions.get(key, default)

    def set_privacy_setting(self, key: str, value: Any):
        """Set privacy setting"""
        if not self.privacy_settings:
            self.privacy_settings = {}
        self.privacy_settings[key] = value
        self.last_modified_at = get_current_utc_datetime()

    def get_privacy_setting(self, key: str, default: Any = None) -> Any:
        """Get privacy setting"""
        if not self.privacy_settings:
            return default
        return self.privacy_settings.get(key, default)

    def record_activity(self, activity_type: str):
        """Record group activity"""
        self.activity_count += 1
        self.last_activity_at = get_current_utc_datetime()
        self.last_activity_type = activity_type
        self.last_modified_at = get_current_utc_datetime()

    def increment_interactions(self):
        """Increment total interactions"""
        self.total_interactions += 1
        self.record_activity("interaction")

    def increment_messages(self):
        """Increment total messages"""
        self.total_messages += 1
        self.record_activity("message")

    def increment_posts(self):
        """Increment total posts"""
        self.total_posts += 1
        self.record_activity("post")

    def increment_events(self):
        """Increment total events"""
        self.total_events += 1
        self.record_activity("event")

    def set_engagement_score(self, score: float):
        """Set engagement score"""
        self.engagement_score = score

    def set_activity_score(self, score: float):
        """Set activity score"""
        self.activity_score = score

    def set_cohesion_score(self, score: float):
        """Set cohesion score"""
        self.cohesion_score = score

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

    def add_member_activity(self, member_id: str, activity_count: int):
        """Add member activity data"""
        if not self.member_activity_distribution:
            self.member_activity_distribution = {}
        self.member_activity_distribution[member_id] = activity_count

    def add_interaction_pattern(self, pattern: str, count: int):
        """Add interaction pattern"""
        if not self.interaction_patterns:
            self.interaction_patterns = {}
        self.interaction_patterns[pattern] = count

    def set_growth_rate(self, rate: float):
        """Set growth rate"""
        self.growth_rate = rate

    def get_activity_rate(self) -> float:
        """Calculate activity rate"""
        if self.member_count == 0:
            return 0.0
        return self.activity_count / self.member_count

    def get_interaction_rate(self) -> float:
        """Calculate interaction rate"""
        if self.member_count == 0:
            return 0.0
        return self.total_interactions / self.member_count

    def get_engagement_rate(self) -> float:
        """Calculate engagement rate"""
        if self.total_interactions == 0:
            return 0.0
        return (
            self.total_messages + self.total_posts + self.total_events
        ) / self.total_interactions

    def is_recently_active(self, hours: int = 24) -> bool:
        """Check if group is recently active"""
        if not self.last_activity_at:
            return False

        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)
        return self.last_activity_at > cutoff_time

    def is_growing(self) -> bool:
        """Check if group is growing"""
        return self.growth_rate > 0

    def is_declining(self) -> bool:
        """Check if group is declining"""
        return self.growth_rate < 0

    def to_dict(self) -> dict[str, Any]:
        """Convert group to dictionary"""
        return {
            'id': str(self.id),
            'user_id': str(self.user_id),
            'group_name': self.group_name,
            'group_description': self.group_description,
            'group_type': self.group_type,
            'status': self.status,
            'group_color': self.group_color,
            'group_icon': self.group_icon,
            'group_tags': self.group_tags,
            'is_default': self.is_default,
            'is_public': self.is_public,
            'is_visible': self.is_visible,
            'is_editable': self.is_editable,
            'members': [str(member) for member in self.members],
            'member_count': self.member_count,
            'max_members': self.max_members,
            'permissions': self.permissions,
            'privacy_settings': self.privacy_settings,
            'activity_count': self.activity_count,
            'last_activity_at': (
                self.last_activity_at.isoformat() if self.last_activity_at else None
            ),
            'last_activity_type': self.last_activity_type,
            'total_interactions': self.total_interactions,
            'total_messages': self.total_messages,
            'total_posts': self.total_posts,
            'total_events': self.total_events,
            'engagement_score': self.engagement_score,
            'activity_score': self.activity_score,
            'cohesion_score': self.cohesion_score,
            'notification_settings': self.notification_settings,
            'is_notification_enabled': self.is_notification_enabled,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_modified_at': self.last_modified_at.isoformat(),
            'context': self.context,
            'source': self.source,
            'member_activity_distribution': self.member_activity_distribution,
            'interaction_patterns': self.interaction_patterns,
            'growth_rate': self.growth_rate,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_user(
        cls, user_id: str, status: str | None = None, limit: int = 50, skip: int = 0
    ):
        """Find groups by user"""
        query = {'user_id': user_id}
        if status:
            query['status'] = status
        return cls.find(query).sort([('created_at', -1)]).limit(limit).skip(skip)

    @classmethod
    async def find_by_type(cls, user_id: str, group_type: str, limit: int = 20):
        """Find groups by type"""
        return (
            cls.find(
                {
                    'user_id': user_id,
                    'group_type': group_type,
                    'status': GroupStatus.ACTIVE,
                }
            )
            .sort([('created_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_default_groups(cls, user_id: str):
        """Find default groups"""
        return cls.find(
            {'user_id': user_id, 'is_default': True, 'status': GroupStatus.ACTIVE}
        )

    @classmethod
    async def find_public_groups(cls, user_id: str, limit: int = 20):
        """Find public groups"""
        return (
            cls.find(
                {'user_id': user_id, 'is_public': True, 'status': GroupStatus.ACTIVE}
            )
            .sort([('created_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_active_groups(cls, user_id: str, limit: int = 50):
        """Find active groups"""
        return (
            cls.find(
                {'user_id': user_id, 'status': GroupStatus.ACTIVE, 'is_visible': True}
            )
            .sort([('last_activity_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_recently_active_groups(
        cls, user_id: str, hours: int = 24, limit: int = 20
    ):
        """Find recently active groups"""
        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)

        return (
            cls.find(
                {
                    'user_id': user_id,
                    'last_activity_at': {'$gte': cutoff_time},
                    'status': GroupStatus.ACTIVE,
                }
            )
            .sort([('last_activity_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_groups_by_member(cls, user_id: str, member_id: str, limit: int = 20):
        """Find groups by member"""
        return (
            cls.find(
                {'user_id': user_id, 'members': member_id, 'status': GroupStatus.ACTIVE}
            )
            .sort([('last_activity_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_high_engagement_groups(
        cls, user_id: str, min_engagement: float = 0.5, limit: int = 20
    ):
        """Find high engagement groups"""
        return (
            cls.find(
                {
                    'user_id': user_id,
                    'engagement_score': {'$gte': min_engagement},
                    'status': GroupStatus.ACTIVE,
                }
            )
            .sort([('engagement_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_growing_groups(cls, user_id: str, limit: int = 20):
        """Find growing groups"""
        return (
            cls.find(
                {
                    'user_id': user_id,
                    'growth_rate': {'$gt': 0},
                    'status': GroupStatus.ACTIVE,
                }
            )
            .sort([('growth_rate', -1)])
            .limit(limit)
        )

    @classmethod
    async def count_groups_by_user(cls, user_id: str, status: str | None = None) -> int:
        """Count groups by user"""
        query = {'user_id': user_id}
        if status:
            query['status'] = status
        return await cls.count_documents(query)

    @classmethod
    async def count_groups_by_type(cls, user_id: str, group_type: str) -> int:
        """Count groups by type"""
        return await cls.count_documents(
            {'user_id': user_id, 'group_type': group_type, 'status': GroupStatus.ACTIVE}
        )

    @classmethod
    async def count_members_in_groups(cls, user_id: str) -> int:
        """Count total members in all groups"""
        groups = await cls.find_by_user(user_id).to_list(None)
        return sum(group.member_count for group in groups)

    @classmethod
    async def cleanup_empty_groups(cls, user_id: str):
        """Clean up empty groups"""
        empty_groups = await cls.find(
            {'user_id': user_id, 'member_count': 0, 'status': GroupStatus.ACTIVE}
        ).to_list(None)

        for group in empty_groups:
            group.archive()
            await group.save()

        return len(empty_groups)
