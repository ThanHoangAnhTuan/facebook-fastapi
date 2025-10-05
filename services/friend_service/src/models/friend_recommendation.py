"""
Friend recommendation model for friend service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime

# Score thresholds
HIGH_SCORE_THRESHOLD = 0.7


class RecommendationType(str, Enum):
    """Recommendation types"""

    MUTUAL_FRIENDS = "mutual_friends"
    COMMON_INTERESTS = "common_interests"
    LOCATION_BASED = "location_based"
    WORKPLACE = "workplace"
    SCHOOL = "school"
    CONTACT_IMPORT = "contact_import"
    SOCIAL_GRAPH = "social_graph"
    BEHAVIORAL = "behavioral"
    DEMOGRAPHIC = "demographic"
    ACTIVITY_BASED = "activity_based"
    NETWORK_EXPANSION = "network_expansion"
    TRENDING = "trending"
    POPULAR = "popular"
    RECENT_ACTIVITY = "recent_activity"
    SEARCH_RESULT = "search_result"
    SUGGESTED = "suggested"


class RecommendationStatus(str, Enum):
    """Recommendation status"""

    ACTIVE = "active"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    IGNORED = "ignored"
    EXPIRED = "expired"
    HIDDEN = "hidden"
    DISMISSED = "dismissed"
    BLOCKED = "blocked"


class FriendRecommendation(BaseDocument):
    """
    Friend recommendation model for managing friend suggestions
    """

    # Basic information
    user_id = fields.ObjectIdField(required=True)
    recommended_user_id = fields.ObjectIdField(required=True)

    # Recommendation details
    recommendation_type = fields.StrField(required=True)
    status = fields.StrField(default=RecommendationStatus.ACTIVE)

    # Recommendation scoring
    confidence_score = fields.FloatField(default=0.0)
    relevance_score = fields.FloatField(default=0.0)
    quality_score = fields.FloatField(default=0.0)
    popularity_score = fields.FloatField(default=0.0)

    # Recommendation reasons
    reasons = fields.ListField(fields.StrField(), default=list)
    mutual_friends_count = fields.IntField(default=0)
    mutual_interests_count = fields.IntField(default=0)
    common_groups_count = fields.IntField(default=0)

    # Recommendation metadata
    recommendation_source = fields.StrField(allow_none=True)
    algorithm_version = fields.StrField(allow_none=True)
    recommendation_context = fields.DictField(default=dict)

    # Recommendation settings
    is_visible = fields.BoolField(default=True)
    is_priority = fields.BoolField(default=False)
    is_featured = fields.BoolField(default=False)

    # Recommendation timestamps
    recommended_at = fields.DateTimeField(default=get_current_utc_datetime)
    viewed_at = fields.DateTimeField(allow_none=True)
    interacted_at = fields.DateTimeField(allow_none=True)
    expires_at = fields.DateTimeField(allow_none=True)

    # Recommendation analytics
    view_count = fields.IntField(default=0)
    click_count = fields.IntField(default=0)
    accept_count = fields.IntField(default=0)
    reject_count = fields.IntField(default=0)
    ignore_count = fields.IntField(default=0)

    # Recommendation notifications
    notification_sent = fields.BoolField(default=False)
    notification_delivered = fields.BoolField(default=False)
    notification_read = fields.BoolField(default=False)

    # Recommendation context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)

    class Meta:
        collection_name = "friend_recommendations"
        indexes = [
            ("user_id", "recommended_user_id"),
            "user_id",
            "recommended_user_id",
            "recommendation_type",
            "status",
            "confidence_score",
            "relevance_score",
            "is_visible",
            "is_priority",
            "recommended_at",
            "expires_at",
            "created_at",
        ]

    def is_active(self) -> bool:
        """Check if recommendation is active"""
        return self.status == RecommendationStatus.ACTIVE

    def is_accepted(self) -> bool:
        """Check if recommendation is accepted"""
        return self.status == RecommendationStatus.ACCEPTED

    def is_rejected(self) -> bool:
        """Check if recommendation is rejected"""
        return self.status == RecommendationStatus.REJECTED

    def is_ignored(self) -> bool:
        """Check if recommendation is ignored"""
        return self.status == RecommendationStatus.IGNORED

    def is_expired(self) -> bool:
        """Check if recommendation is expired"""
        return self.status == RecommendationStatus.EXPIRED

    def is_hidden(self) -> bool:
        """Check if recommendation is hidden"""
        return self.status == RecommendationStatus.HIDDEN

    def is_dismissed(self) -> bool:
        """Check if recommendation is dismissed"""
        return self.status == RecommendationStatus.DISMISSED

    def is_blocked(self) -> bool:
        """Check if recommendation is blocked"""
        return self.status == RecommendationStatus.BLOCKED

    def is_expired_by_time(self) -> bool:
        """Check if recommendation has expired by time"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def check_is_visible(self) -> bool:
        """Check if recommendation is visible"""
        return self.is_visible

    def check_is_priority(self) -> bool:
        """Check if recommendation is priority"""
        return self.is_priority

    def check_is_featured(self) -> bool:
        """Check if recommendation is featured"""
        return self.is_featured

    def accept(self):
        """Accept the recommendation"""
        self.status = RecommendationStatus.ACCEPTED
        self.interacted_at = get_current_utc_datetime()
        self.accept_count += 1

    def reject(self):
        """Reject the recommendation"""
        self.status = RecommendationStatus.REJECTED
        self.interacted_at = get_current_utc_datetime()
        self.reject_count += 1

    def ignore(self):
        """Ignore the recommendation"""
        self.status = RecommendationStatus.IGNORED
        self.interacted_at = get_current_utc_datetime()
        self.ignore_count += 1

    def dismiss(self):
        """Dismiss the recommendation"""
        self.status = RecommendationStatus.DISMISSED
        self.interacted_at = get_current_utc_datetime()

    def hide(self):
        """Hide the recommendation"""
        self.status = RecommendationStatus.HIDDEN
        self.is_visible = False

    def block(self):
        """Block the recommendation"""
        self.status = RecommendationStatus.BLOCKED
        self.is_visible = False

    def expire(self):
        """Expire the recommendation"""
        self.status = RecommendationStatus.EXPIRED
        self.is_visible = False

    def set_visible(self, is_visible: bool):
        """Set recommendation visibility"""
        self.is_visible = is_visible

    def set_priority(self, is_priority: bool):
        """Set recommendation as priority"""
        self.is_priority = is_priority

    def set_featured(self, is_featured: bool):
        """Set recommendation as featured"""
        self.is_featured = is_featured

    def set_scoring(
        self,
        confidence_score: float,
        relevance_score: float,
        quality_score: float,
        popularity_score: float,
    ):
        """Set recommendation scoring"""
        self.confidence_score = confidence_score
        self.relevance_score = relevance_score
        self.quality_score = quality_score
        self.popularity_score = popularity_score

    def add_reason(self, reason: str):
        """Add recommendation reason"""
        if reason not in self.reasons:
            self.reasons.append(reason)

    def remove_reason(self, reason: str):
        """Remove recommendation reason"""
        if reason in self.reasons:
            self.reasons.remove(reason)

    def set_mutual_data(
        self, mutual_friends: int, mutual_interests: int, common_groups: int
    ):
        """Set mutual data"""
        self.mutual_friends_count = mutual_friends
        self.mutual_interests_count = mutual_interests
        self.common_groups_count = common_groups

    def set_expiration(self, hours: int):
        """Set recommendation expiration"""
        self.expires_at = get_current_utc_datetime() + timedelta(hours=hours)

    def mark_viewed(self):
        """Mark recommendation as viewed"""
        self.viewed_at = get_current_utc_datetime()
        self.view_count += 1

    def increment_click(self):
        """Increment click count"""
        self.click_count += 1

    def mark_notification_sent(self):
        """Mark notification as sent"""
        self.notification_sent = True

    def mark_notification_delivered(self):
        """Mark notification as delivered"""
        self.notification_delivered = True

    def mark_notification_read(self):
        """Mark notification as read"""
        self.notification_read = True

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
        return (
            (
                self.click_count
                + self.accept_count
                + self.reject_count
                + self.ignore_count
            )
            / self.view_count
        ) * 100

    def get_acceptance_rate(self) -> float:
        """Calculate acceptance rate"""
        total_interactions = self.accept_count + self.reject_count + self.ignore_count
        if total_interactions == 0:
            return 0.0
        return (self.accept_count / total_interactions) * 100

    def is_recent(self, hours: int = 24) -> bool:
        """Check if recommendation is recent"""
        if not self.recommended_at:
            return False

        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)
        return self.recommended_at > cutoff_time

    def is_high_quality(self) -> bool:
        """Check if recommendation is high quality"""
        return self.quality_score > HIGH_SCORE_THRESHOLD

    def is_high_confidence(self) -> bool:
        """Check if recommendation has high confidence"""
        return self.confidence_score > HIGH_SCORE_THRESHOLD

    def is_highly_relevant(self) -> bool:
        """Check if recommendation is highly relevant"""
        return self.relevance_score > HIGH_SCORE_THRESHOLD

    def to_dict(self) -> dict[str, Any]:
        """Convert recommendation to dictionary"""
        return {
            'id': str(self.id),
            'user_id': str(self.user_id),
            'recommended_user_id': str(self.recommended_user_id),
            'recommendation_type': self.recommendation_type,
            'status': self.status,
            'confidence_score': self.confidence_score,
            'relevance_score': self.relevance_score,
            'quality_score': self.quality_score,
            'popularity_score': self.popularity_score,
            'reasons': self.reasons,
            'mutual_friends_count': self.mutual_friends_count,
            'mutual_interests_count': self.mutual_interests_count,
            'common_groups_count': self.common_groups_count,
            'recommendation_source': self.recommendation_source,
            'algorithm_version': self.algorithm_version,
            'recommendation_context': self.recommendation_context,
            'is_visible': self.is_visible,
            'is_priority': self.is_priority,
            'is_featured': self.is_featured,
            'recommended_at': self.recommended_at.isoformat(),
            'viewed_at': self.viewed_at.isoformat() if self.viewed_at else None,
            'interacted_at': (
                self.interacted_at.isoformat() if self.interacted_at else None
            ),
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'view_count': self.view_count,
            'click_count': self.click_count,
            'accept_count': self.accept_count,
            'reject_count': self.reject_count,
            'ignore_count': self.ignore_count,
            'notification_sent': self.notification_sent,
            'notification_delivered': self.notification_delivered,
            'notification_read': self.notification_read,
            'context': self.context,
            'source': self.source,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_user(
        cls, user_id: str, status: str | None = None, limit: int = 50, skip: int = 0
    ):
        """Find recommendations by user"""
        query = {'user_id': user_id}
        if status:
            query['status'] = status
        return cls.find(query).sort([('confidence_score', -1)]).limit(limit).skip(skip)

    @classmethod
    async def find_active_recommendations(cls, user_id: str, limit: int = 20):
        """Find active recommendations"""
        return (
            cls.find(
                {
                    'user_id': user_id,
                    'status': RecommendationStatus.ACTIVE,
                    'is_visible': True,
                }
            )
            .sort([('is_priority', -1), ('confidence_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_priority_recommendations(cls, user_id: str, limit: int = 10):
        """Find priority recommendations"""
        return (
            cls.find(
                {
                    'user_id': user_id,
                    'is_priority': True,
                    'status': RecommendationStatus.ACTIVE,
                }
            )
            .sort([('confidence_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_featured_recommendations(cls, user_id: str, limit: int = 10):
        """Find featured recommendations"""
        return (
            cls.find(
                {
                    'user_id': user_id,
                    'is_featured': True,
                    'status': RecommendationStatus.ACTIVE,
                }
            )
            .sort([('confidence_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_high_quality_recommendations(
        cls, user_id: str, min_quality: float = HIGH_SCORE_THRESHOLD, limit: int = 20
    ):
        """Find high quality recommendations"""
        return (
            cls.find(
                {
                    'user_id': user_id,
                    'quality_score': {'$gte': min_quality},
                    'status': RecommendationStatus.ACTIVE,
                }
            )
            .sort([('quality_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_mutual_friend_recommendations(
        cls, user_id: str, min_mutual: int = 1, limit: int = 20
    ):
        """Find recommendations with mutual friends"""
        return (
            cls.find(
                {
                    'user_id': user_id,
                    'mutual_friends_count': {'$gte': min_mutual},
                    'status': RecommendationStatus.ACTIVE,
                }
            )
            .sort([('mutual_friends_count', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_expired_recommendations(cls, limit: int = 100):
        """Find expired recommendations"""
        return cls.find(
            {
                'expires_at': {'$lte': get_current_utc_datetime()},
                'status': RecommendationStatus.ACTIVE,
            }
        ).limit(limit)

    @classmethod
    async def find_recent_recommendations(
        cls, user_id: str, hours: int = 24, limit: int = 20
    ):
        """Find recent recommendations"""
        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)

        return (
            cls.find({'user_id': user_id, 'recommended_at': {'$gte': cutoff_time}})
            .sort([('recommended_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def count_active_recommendations(cls, user_id: str) -> int:
        """Count active recommendations"""
        return await cls.count_documents(
            {'user_id': user_id, 'status': RecommendationStatus.ACTIVE}
        )

    @classmethod
    async def count_priority_recommendations(cls, user_id: str) -> int:
        """Count priority recommendations"""
        return await cls.count_documents(
            {
                'user_id': user_id,
                'is_priority': True,
                'status': RecommendationStatus.ACTIVE,
            }
        )

    @classmethod
    async def cleanup_expired_recommendations(cls):
        """Clean up expired recommendations"""
        expired_recommendations = await cls.find_expired_recommendations().to_list(None)

        for recommendation in expired_recommendations:
            recommendation.expire()
            await recommendation.save()

        return len(expired_recommendations)
