"""
Friend request model for friend service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class RequestStatus(str, Enum):
    """Request status"""

    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    WITHDRAWN = "withdrawn"


class RequestType(str, Enum):
    """Request types"""

    FRIEND_REQUEST = "friend_request"
    FOLLOW_REQUEST = "follow_request"
    CONNECTION_REQUEST = "connection_request"
    NETWORK_REQUEST = "network_request"
    BUSINESS_REQUEST = "business_request"
    FAMILY_REQUEST = "family_request"
    COLLEAGUE_REQUEST = "colleague_request"
    MUTUAL_FRIEND_REQUEST = "mutual_friend_request"
    SUGGESTED_REQUEST = "suggested_request"
    IMPORTED_REQUEST = "imported_request"


class FriendRequest(BaseDocument):
    """
    Friend request model for managing friend requests
    """

    # Basic information
    requester_id = fields.ObjectIdField(required=True)
    recipient_id = fields.ObjectIdField(required=True)

    # Request details
    request_type = fields.StrField(default=RequestType.FRIEND_REQUEST)
    status = fields.StrField(default=RequestStatus.PENDING)

    # Request message
    message = fields.StrField(max_length=500, allow_none=True)
    personal_message = fields.StrField(max_length=1000, allow_none=True)

    # Request metadata
    request_source = fields.StrField(
        allow_none=True
    )  # "manual", "suggestion", "import", "mutual"
    mutual_friends_count = fields.IntField(default=0)
    mutual_interests_count = fields.IntField(default=0)
    common_groups_count = fields.IntField(default=0)

    # Request settings
    is_urgent = fields.BoolField(default=False)
    is_priority = fields.BoolField(default=False)
    is_anonymous = fields.BoolField(default=False)

    # Request timestamps
    sent_at = fields.DateTimeField(default=get_current_utc_datetime)
    responded_at = fields.DateTimeField(allow_none=True)
    expires_at = fields.DateTimeField(allow_none=True)

    # Request response
    response_message = fields.StrField(max_length=500, allow_none=True)
    response_reason = fields.StrField(allow_none=True)

    # Request analytics
    view_count = fields.IntField(default=0)
    click_count = fields.IntField(default=0)
    share_count = fields.IntField(default=0)

    # Request notifications
    notification_sent = fields.BoolField(default=False)
    notification_delivered = fields.BoolField(default=False)
    notification_read = fields.BoolField(default=False)

    # Request context
    context = fields.DictField(default=dict)
    source = fields.StrField(allow_none=True)

    # Request moderation
    is_moderated = fields.BoolField(default=False)
    moderation_status = fields.StrField(allow_none=True)
    moderation_notes = fields.StrField(allow_none=True)
    moderated_by = fields.ObjectIdField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)

    # Request relationships
    related_requests = fields.ListField(fields.ObjectIdField(), default=list)
    parent_request_id = fields.ObjectIdField(allow_none=True)

    # Request scoring
    relevance_score = fields.FloatField(default=0.0)
    acceptance_probability = fields.FloatField(default=0.0)
    quality_score = fields.FloatField(default=0.0)

    class Meta:
        collection_name = "friend_requests"
        indexes = [
            ("requester_id", "recipient_id"),
            "requester_id",
            "recipient_id",
            "request_type",
            "status",
            "is_urgent",
            "is_priority",
            "sent_at",
            "expires_at",
            "created_at",
        ]

    def is_pending(self) -> bool:
        """Check if request is pending"""
        return self.status == RequestStatus.PENDING

    def is_accepted(self) -> bool:
        """Check if request is accepted"""
        return self.status == RequestStatus.ACCEPTED

    def is_rejected(self) -> bool:
        """Check if request is rejected"""
        return self.status == RequestStatus.REJECTED

    def is_cancelled(self) -> bool:
        """Check if request is cancelled"""
        return self.status == RequestStatus.CANCELLED

    def is_expired(self) -> bool:
        """Check if request is expired"""
        return self.status == RequestStatus.EXPIRED

    def is_withdrawn(self) -> bool:
        """Check if request is withdrawn"""
        return self.status == RequestStatus.WITHDRAWN

    def is_expired_by_time(self) -> bool:
        """Check if request has expired by time"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def check_is_urgent(self) -> bool:
        """Check if request is urgent"""
        return self.is_urgent

    def check_is_priority(self) -> bool:
        """Check if request is priority"""
        return self.is_priority

    def check_is_anonymous(self) -> bool:
        """Check if request is anonymous"""
        return self.is_anonymous

    def check_is_moderated(self) -> bool:
        """Check if request is moderated"""
        return self.is_moderated

    def accept(
        self, response_message: str | None = None, response_reason: str | None = None
    ):
        """Accept the friend request"""
        self.status = RequestStatus.ACCEPTED
        self.responded_at = get_current_utc_datetime()
        if response_message:
            self.response_message = response_message
        if response_reason:
            self.response_reason = response_reason

    def reject(
        self, response_message: str | None = None, response_reason: str | None = None
    ):
        """Reject the friend request"""
        self.status = RequestStatus.REJECTED
        self.responded_at = get_current_utc_datetime()
        if response_message:
            self.response_message = response_message
        if response_reason:
            self.response_reason = response_reason

    def cancel(self):
        """Cancel the friend request"""
        self.status = RequestStatus.CANCELLED
        self.responded_at = get_current_utc_datetime()

    def withdraw(self):
        """Withdraw the friend request"""
        self.status = RequestStatus.WITHDRAWN
        self.responded_at = get_current_utc_datetime()

    def expire(self):
        """Expire the friend request"""
        self.status = RequestStatus.EXPIRED
        self.responded_at = get_current_utc_datetime()

    def set_urgent(self, is_urgent: bool):
        """Set request as urgent"""
        self.is_urgent = is_urgent

    def set_priority(self, is_priority: bool):
        """Set request as priority"""
        self.is_priority = is_priority

    def set_anonymous(self, is_anonymous: bool):
        """Set request as anonymous"""
        self.is_anonymous = is_anonymous

    def set_message(self, message: str):
        """Set request message"""
        self.message = message

    def set_personal_message(self, personal_message: str):
        """Set personal message"""
        self.personal_message = personal_message

    def set_expiration(self, hours: int):
        """Set request expiration"""
        self.expires_at = get_current_utc_datetime() + timedelta(hours=hours)

    def set_mutual_data(
        self, mutual_friends: int, mutual_interests: int, common_groups: int
    ):
        """Set mutual data"""
        self.mutual_friends_count = mutual_friends
        self.mutual_interests_count = mutual_interests
        self.common_groups_count = common_groups

    def increment_view(self):
        """Increment view count"""
        self.view_count += 1

    def increment_click(self):
        """Increment click count"""
        self.click_count += 1

    def increment_share(self):
        """Increment share count"""
        self.share_count += 1

    def mark_notification_sent(self):
        """Mark notification as sent"""
        self.notification_sent = True

    def mark_notification_delivered(self):
        """Mark notification as delivered"""
        self.notification_delivered = True

    def mark_notification_read(self):
        """Mark notification as read"""
        self.notification_read = True

    def add_related_request(self, request_id: str):
        """Add related request"""
        if request_id not in self.related_requests:
            self.related_requests.append(request_id)

    def remove_related_request(self, request_id: str):
        """Remove related request"""
        if request_id in self.related_requests:
            self.related_requests.remove(request_id)

    def set_parent_request(self, parent_request_id: str):
        """Set parent request"""
        self.parent_request_id = parent_request_id

    def set_scoring(
        self,
        relevance_score: float,
        acceptance_probability: float,
        quality_score: float,
    ):
        """Set request scoring"""
        self.relevance_score = relevance_score
        self.acceptance_probability = acceptance_probability
        self.quality_score = quality_score

    def moderate(self, status: str, notes: str, moderated_by: str):
        """Moderate the request"""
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

    def get_response_time(self) -> int | None:
        """Get response time in minutes"""
        if not self.responded_at or not self.sent_at:
            return None

        response_time = self.responded_at - self.sent_at
        return int(response_time.total_seconds() / 60)

    def get_engagement_rate(self) -> float:
        """Calculate engagement rate"""
        if self.view_count == 0:
            return 0.0
        return ((self.click_count + self.share_count) / self.view_count) * 100

    def is_recent(self, hours: int = 24) -> bool:
        """Check if request is recent"""
        if not self.sent_at:
            return False
        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)
        return self.sent_at > cutoff_time

    def to_dict(self) -> dict[str, Any]:
        """Convert request to dictionary"""
        return {
            'id': str(self.id),
            'requester_id': str(self.requester_id),
            'recipient_id': str(self.recipient_id),
            'request_type': self.request_type,
            'status': self.status,
            'message': self.message,
            'personal_message': self.personal_message,
            'request_source': self.request_source,
            'mutual_friends_count': self.mutual_friends_count,
            'mutual_interests_count': self.mutual_interests_count,
            'common_groups_count': self.common_groups_count,
            'is_urgent': self.is_urgent,
            'is_priority': self.is_priority,
            'is_anonymous': self.is_anonymous,
            'sent_at': self.sent_at.isoformat(),
            'responded_at': (
                self.responded_at.isoformat() if self.responded_at else None
            ),
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'response_message': self.response_message,
            'response_reason': self.response_reason,
            'view_count': self.view_count,
            'click_count': self.click_count,
            'share_count': self.share_count,
            'notification_sent': self.notification_sent,
            'notification_delivered': self.notification_delivered,
            'notification_read': self.notification_read,
            'context': self.context,
            'source': self.source,
            'is_moderated': self.is_moderated,
            'moderation_status': self.moderation_status,
            'moderation_notes': self.moderation_notes,
            'moderated_by': str(self.moderated_by) if self.moderated_by else None,
            'moderated_at': (
                self.moderated_at.isoformat() if self.moderated_at else None
            ),
            'related_requests': [str(request) for request in self.related_requests],
            'parent_request_id': (
                str(self.parent_request_id) if self.parent_request_id else None
            ),
            'relevance_score': self.relevance_score,
            'acceptance_probability': self.acceptance_probability,
            'quality_score': self.quality_score,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_requester(
        cls,
        requester_id: str,
        status: str | None = None,
        limit: int = 50,
        skip: int = 0,
    ):
        """Find requests by requester"""
        query = {'requester_id': requester_id}
        if status:
            query['status'] = status
        return cls.find(query).sort([('sent_at', -1)]).limit(limit).skip(skip)

    @classmethod
    async def find_by_recipient(
        cls,
        recipient_id: str,
        status: str | None = None,
        limit: int = 50,
        skip: int = 0,
    ):
        """Find requests by recipient"""
        query = {'recipient_id': recipient_id}
        if status:
            query['status'] = status
        return cls.find(query).sort([('sent_at', -1)]).limit(limit).skip(skip)

    @classmethod
    async def find_pending_requests(cls, recipient_id: str, limit: int = 20):
        """Find pending requests for recipient"""
        return (
            cls.find({'recipient_id': recipient_id, 'status': RequestStatus.PENDING})
            .sort([('is_priority', -1), ('is_urgent', -1), ('sent_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_urgent_requests(cls, recipient_id: str, limit: int = 10):
        """Find urgent requests"""
        return (
            cls.find(
                {
                    'recipient_id': recipient_id,
                    'is_urgent': True,
                    'status': RequestStatus.PENDING,
                }
            )
            .sort([('sent_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_priority_requests(cls, recipient_id: str, limit: int = 10):
        """Find priority requests"""
        return (
            cls.find(
                {
                    'recipient_id': recipient_id,
                    'is_priority': True,
                    'status': RequestStatus.PENDING,
                }
            )
            .sort([('sent_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_expired_requests(cls, limit: int = 100):
        """Find expired requests"""
        return cls.find(
            {
                'expires_at': {'$lte': get_current_utc_datetime()},
                'status': RequestStatus.PENDING,
            }
        ).limit(limit)

    @classmethod
    async def find_recent_requests(cls, hours: int = 24, limit: int = 50):
        """Find recent requests"""
        cutoff_time = get_current_utc_datetime() - timedelta(hours=hours)

        return (
            cls.find({'sent_at': {'$gte': cutoff_time}})
            .sort([('sent_at', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_mutual_friend_requests(cls, user_id: str, limit: int = 20):
        """Find requests with mutual friends"""
        return (
            cls.find(
                {
                    'recipient_id': user_id,
                    'mutual_friends_count': {'$gt': 0},
                    'status': RequestStatus.PENDING,
                }
            )
            .sort([('mutual_friends_count', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_high_quality_requests(
        cls, recipient_id: str, min_quality: float = 0.7, limit: int = 20
    ):
        """Find high quality requests"""
        return (
            cls.find(
                {
                    'recipient_id': recipient_id,
                    'quality_score': {'$gte': min_quality},
                    'status': RequestStatus.PENDING,
                }
            )
            .sort([('quality_score', -1)])
            .limit(limit)
        )

    @classmethod
    async def find_related_requests(cls, request_id: str):
        """Find related requests"""
        return cls.find({'related_requests': request_id})

    @classmethod
    async def find_child_requests(cls, parent_request_id: str):
        """Find child requests"""
        return cls.find({'parent_request_id': parent_request_id})

    @classmethod
    async def count_pending_requests(cls, recipient_id: str) -> int:
        """Count pending requests for recipient"""
        return await cls.count_documents(
            {'recipient_id': recipient_id, 'status': RequestStatus.PENDING}
        )

    @classmethod
    async def count_urgent_requests(cls, recipient_id: str) -> int:
        """Count urgent requests for recipient"""
        return await cls.count_documents(
            {
                'recipient_id': recipient_id,
                'is_urgent': True,
                'status': RequestStatus.PENDING,
            }
        )

    @classmethod
    async def count_priority_requests(cls, recipient_id: str) -> int:
        """Count priority requests for recipient"""
        return await cls.count_documents(
            {
                'recipient_id': recipient_id,
                'is_priority': True,
                'status': RequestStatus.PENDING,
            }
        )

    @classmethod
    async def count_requests_by_type(cls, request_type: str) -> int:
        """Count requests by type"""
        return await cls.count_documents({'request_type': request_type})

    @classmethod
    async def cleanup_expired_requests(cls):
        """Clean up expired requests"""
        expired_requests = await cls.find_expired_requests().to_list(None)

        for request in expired_requests:
            request.expire()
            await request.save()

        return len(expired_requests)

    @classmethod
    async def cleanup_old_requests(cls, days: int = 90):
        """Clean up old requests"""
        cutoff_date = get_current_utc_datetime() - timedelta(days=days)

        old_requests = await cls.find(
            {
                'created_at': {'$lte': cutoff_date},
                'status': {
                    '$in': [
                        RequestStatus.REJECTED,
                        RequestStatus.CANCELLED,
                        RequestStatus.EXPIRED,
                    ]
                },
            }
        ).to_list(None)

        for request in old_requests:
            await request.delete()

        return len(old_requests)
