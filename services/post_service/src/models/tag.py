"""
Tag model for post service
"""

from datetime import datetime
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class TagType(str, Enum):
    """Tag types"""

    GENERAL = "general"
    TREND = "trend"
    EVENT = "event"
    LOCATION = "location"
    PERSON = "person"
    BRAND = "brand"
    TOPIC = "topic"
    CUSTOM = "custom"


class PostTag(BaseDocument):
    """
    Post tag model for managing tags
    """

    # Basic information
    name = fields.StrField(required=True, unique=True)
    display_name = fields.StrField(required=True)
    description = fields.StrField(allow_none=True)

    # Tag details
    tag_type = fields.StrField(default=TagType.GENERAL)
    color = fields.StrField(allow_none=True)  # Hex color code
    icon = fields.StrField(allow_none=True)  # Icon name or URL

    # Tag usage
    usage_count = fields.IntField(default=0)
    post_count = fields.IntField(default=0)
    comment_count = fields.IntField(default=0)

    # Tag status
    is_active = fields.BoolField(default=True)
    is_trending = fields.BoolField(default=False)
    is_featured = fields.BoolField(default=False)

    # Tag metadata
    category = fields.StrField(allow_none=True)
    parent_tag = fields.StrField(allow_none=True)
    child_tags = fields.ListField(fields.StrField(), default=list)

    # Tag analytics
    view_count = fields.IntField(default=0)
    search_count = fields.IntField(default=0)
    follow_count = fields.IntField(default=0)

    # Tag settings
    is_public = fields.BoolField(default=True)
    is_searchable = fields.BoolField(default=True)
    is_followable = fields.BoolField(default=True)

    # Tag moderation
    is_moderated = fields.BoolField(default=False)
    moderation_status = fields.StrField(allow_none=True)
    moderation_notes = fields.StrField(allow_none=True)
    moderated_by = fields.ObjectIdField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)

    # Tag trends
    trend_score = fields.FloatField(default=0.0)
    trend_period = fields.StrField(allow_none=True)  # "daily", "weekly", "monthly"
    trend_start_date = fields.DateTimeField(allow_none=True)
    trend_end_date = fields.DateTimeField(allow_none=True)

    # Tag relationships
    related_tags = fields.ListField(fields.StrField(), default=list)
    similar_tags = fields.ListField(fields.StrField(), default=list)

    # Tag content
    content_rules = fields.DictField(default=dict)
    allowed_content_types = fields.ListField(fields.StrField(), default=list)

    class Meta:
        collection_name = "post_tags"
        indexes = [
            "name",
            "tag_type",
            "is_active",
            "is_trending",
            "is_featured",
            "usage_count",
            "trend_score",
            "created_at",
        ]

    def increment_usage(self):
        """Increment usage count"""
        self.usage_count += 1

    def decrement_usage(self):
        """Decrement usage count"""
        self.usage_count = max(0, self.usage_count - 1)

    def increment_post_count(self):
        """Increment post count"""
        self.post_count += 1

    def decrement_post_count(self):
        """Decrement post count"""
        self.post_count = max(0, self.post_count - 1)

    def increment_comment_count(self):
        """Increment comment count"""
        self.comment_count += 1

    def decrement_comment_count(self):
        """Decrement comment count"""
        self.comment_count = max(0, self.comment_count - 1)

    def increment_view(self):
        """Increment view count"""
        self.view_count += 1

    def increment_search(self):
        """Increment search count"""
        self.search_count += 1

    def increment_follow(self):
        """Increment follow count"""
        self.follow_count += 1

    def decrement_follow(self):
        """Decrement follow count"""
        self.follow_count = max(0, self.follow_count - 1)

    def set_trending(self, is_trending: bool):
        """Set tag as trending"""
        self.is_trending = is_trending

    def set_featured(self, is_featured: bool):
        """Set tag as featured"""
        self.is_featured = is_featured

    def set_active(self, is_active: bool):
        """Set tag as active/inactive"""
        self.is_active = is_active

    def set_public(self, is_public: bool):
        """Set tag as public/private"""
        self.is_public = is_public

    def set_searchable(self, is_searchable: bool):
        """Set tag as searchable/not searchable"""
        self.is_searchable = is_searchable

    def set_followable(self, is_followable: bool):
        """Set tag as followable/not followable"""
        self.is_followable = is_followable

    def add_child_tag(self, child_tag: str):
        """Add child tag"""
        if child_tag not in self.child_tags:
            self.child_tags.append(child_tag)

    def remove_child_tag(self, child_tag: str):
        """Remove child tag"""
        if child_tag in self.child_tags:
            self.child_tags.remove(child_tag)

    def add_related_tag(self, related_tag: str):
        """Add related tag"""
        if related_tag not in self.related_tags:
            self.related_tags.append(related_tag)

    def remove_related_tag(self, related_tag: str):
        """Remove related tag"""
        if related_tag in self.related_tags:
            self.related_tags.remove(related_tag)

    def add_similar_tag(self, similar_tag: str):
        """Add similar tag"""
        if similar_tag not in self.similar_tags:
            self.similar_tags.append(similar_tag)

    def remove_similar_tag(self, similar_tag: str):
        """Remove similar tag"""
        if similar_tag in self.similar_tags:
            self.similar_tags.remove(similar_tag)

    def set_trend_score(
        self, score: float, period: str, start_date: datetime, end_date: datetime
    ):
        """Set trend score and period"""
        self.trend_score = score
        self.trend_period = period
        self.trend_start_date = start_date
        self.trend_end_date = end_date

    def clear_trend(self):
        """Clear trend data"""
        self.trend_score = 0.0
        self.trend_period = None
        self.trend_start_date = None
        self.trend_end_date = None
        self.is_trending = False

    def set_content_rule(self, key: str, value: Any):
        """Set content rule"""
        if not self.content_rules:
            self.content_rules = {}
        self.content_rules[key] = value

    def get_content_rule(self, key: str, default: Any = None) -> Any:
        """Get content rule"""
        if not self.content_rules:
            return default
        return self.content_rules.get(key, default)

    def remove_content_rule(self, key: str):
        """Remove content rule"""
        if self.content_rules and key in self.content_rules:
            del self.content_rules[key]

    def add_allowed_content_type(self, content_type: str):
        """Add allowed content type"""
        if content_type not in self.allowed_content_types:
            self.allowed_content_types.append(content_type)

    def remove_allowed_content_type(self, content_type: str):
        """Remove allowed content type"""
        if content_type in self.allowed_content_types:
            self.allowed_content_types.remove(content_type)

    def is_content_type_allowed(self, content_type: str) -> bool:
        """Check if content type is allowed"""
        if not self.allowed_content_types:
            return True  # If no restrictions, all types are allowed
        return content_type in self.allowed_content_types

    def moderate(self, status: str, notes: str, moderated_by: str):
        """Moderate the tag"""
        self.is_moderated = True
        self.moderation_status = status
        self.moderation_notes = notes
        self.moderated_by = moderated_by
        self.moderated_at = get_current_utc_datetime()

    def get_popularity_score(self) -> float:
        """Calculate popularity score"""
        # Simple popularity calculation based on usage and engagement
        return (
            self.usage_count * 0.4
            + self.view_count * 0.3
            + self.search_count * 0.2
            + self.follow_count * 0.1
        )

    def get_trending_score(self) -> float:
        """Get trending score"""
        return self.trend_score

    def is_trending_now(self) -> bool:
        """Check if tag is currently trending"""
        if not self.is_trending or not self.trend_end_date:
            return False
        return get_current_utc_datetime() <= self.trend_end_date

    def to_dict(self) -> dict[str, Any]:
        """Convert tag to dictionary"""
        return {
            'id': str(self.id),
            'name': self.name,
            'display_name': self.display_name,
            'description': self.description,
            'tag_type': self.tag_type,
            'color': self.color,
            'icon': self.icon,
            'usage_count': self.usage_count,
            'post_count': self.post_count,
            'comment_count': self.comment_count,
            'is_active': self.is_active,
            'is_trending': self.is_trending,
            'is_featured': self.is_featured,
            'category': self.category,
            'parent_tag': self.parent_tag,
            'child_tags': self.child_tags,
            'view_count': self.view_count,
            'search_count': self.search_count,
            'follow_count': self.follow_count,
            'is_public': self.is_public,
            'is_searchable': self.is_searchable,
            'is_followable': self.is_followable,
            'is_moderated': self.is_moderated,
            'moderation_status': self.moderation_status,
            'moderation_notes': self.moderation_notes,
            'moderated_by': str(self.moderated_by) if self.moderated_by else None,
            'moderated_at': (
                self.moderated_at.isoformat() if self.moderated_at else None
            ),
            'trend_score': self.trend_score,
            'trend_period': self.trend_period,
            'trend_start_date': (
                self.trend_start_date.isoformat() if self.trend_start_date else None
            ),
            'trend_end_date': (
                self.trend_end_date.isoformat() if self.trend_end_date else None
            ),
            'related_tags': self.related_tags,
            'similar_tags': self.similar_tags,
            'content_rules': self.content_rules,
            'allowed_content_types': self.allowed_content_types,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_type(cls, tag_type: str, limit: int = 50, skip: int = 0):
        """Find tags by type"""
        return (
            cls.find({'tag_type': tag_type, 'is_active': True}).limit(limit).skip(skip)
        )

    @classmethod
    async def find_trending_tags(cls, limit: int = 20):
        """Find trending tags"""
        return (
            cls.find(
                {
                    'is_trending': True,
                    'is_active': True,
                    'trend_end_date': {'$gt': get_current_utc_datetime()},
                }
            )
            .sort([('trend_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_featured_tags(cls, limit: int = 20):
        """Find featured tags"""
        return cls.find({'is_featured': True, 'is_active': True}).limit(limit)

    @classmethod
    async def find_popular_tags(cls, limit: int = 50):
        """Find popular tags"""
        return (
            cls.find({'is_active': True, 'is_public': True})
            .sort([('usage_count', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_most_searched_tags(cls, limit: int = 20):
        """Find most searched tags"""
        return (
            cls.find({'is_active': True, 'is_searchable': True})
            .sort([('search_count', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_most_followed_tags(cls, limit: int = 20):
        """Find most followed tags"""
        return (
            cls.find({'is_active': True, 'is_followable': True})
            .sort([('follow_count', -1)])
            .limit(limit)
        )

    @classmethod
    async def search_tags(cls, query: str, limit: int = 20):
        """Search tags by name"""
        return cls.find(
            {
                'name': {'$regex': query, '$options': 'i'},
                'is_active': True,
                'is_searchable': True,
            }
        ).limit(limit)

    @classmethod
    async def find_related_tags(cls, tag_name: str, limit: int = 10):
        """Find related tags"""
        tag = await cls.find_one({'name': tag_name})
        if not tag or not tag.related_tags:
            return []

        return cls.find({'name': {'$in': tag.related_tags}, 'is_active': True}).limit(
            limit
        )

    @classmethod
    async def find_similar_tags(cls, tag_name: str, limit: int = 10):
        """Find similar tags"""
        tag = await cls.find_one({'name': tag_name})
        if not tag or not tag.similar_tags:
            return []

        return cls.find({'name': {'$in': tag.similar_tags}, 'is_active': True}).limit(
            limit
        )

    @classmethod
    async def find_child_tags(cls, parent_tag_name: str):
        """Find child tags"""
        return cls.find({'parent_tag': parent_tag_name, 'is_active': True})

    @classmethod
    async def find_by_category(cls, category: str, limit: int = 50):
        """Find tags by category"""
        return cls.find({'category': category, 'is_active': True}).limit(limit)

    @classmethod
    async def get_tag_stats(cls) -> dict[str, int]:
        """Get tag statistics"""
        # This would need to be implemented with MongoDB aggregation
        # For now, return empty dict
        return {}

    @classmethod
    async def cleanup_inactive_tags(cls):
        """Clean up inactive tags with no usage"""
        inactive_tags = await cls.find({'is_active': False, 'usage_count': 0}).to_list(
            None
        )

        for tag in inactive_tags:
            await tag.delete()

        return len(inactive_tags)
