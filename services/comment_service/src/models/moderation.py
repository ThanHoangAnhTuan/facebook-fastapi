"""
Moderation model for comment service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp, get_current_utc_datetime


class ModerationStatus(str, Enum):
    """Moderation status"""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    FLAGGED = "flagged"
    UNDER_REVIEW = "under_review"
    ESCALATED = "escalated"
    RESOLVED = "resolved"


class CommentModeration(BaseDocument):
    """
    Comment moderation model for managing comment moderation
    """

    # Basic information
    comment_id = fields.ObjectIdField(required=True)
    reply_id = fields.ObjectIdField(allow_none=True)  # If moderating a reply

    # Moderation details
    status = fields.StrField(default=ModerationStatus.PENDING)
    moderation_type = fields.StrField(
        required=True
    )  # "automated", "manual", "user_report"

    # Moderation content
    original_content = fields.StrField(required=True)
    moderated_content = fields.StrField(allow_none=True)
    moderation_reason = fields.StrField(required=True)
    moderation_notes = fields.StrField(allow_none=True)

    # Moderation actions
    actions_taken = fields.ListField(fields.StrField(), default=list)
    # Possible actions: "hide", "delete", "edit", "warn", "suspend", "ban"

    # Moderation metadata
    flagged_by = fields.ObjectIdField(allow_none=True)  # User who flagged
    moderated_by = fields.ObjectIdField(allow_none=True)  # Moderator who handled
    reviewed_by = fields.ObjectIdField(
        allow_none=True
    )  # Reviewer who approved/rejected

    # Moderation timestamps
    flagged_at = fields.DateTimeField(allow_none=True)
    moderated_at = fields.DateTimeField(allow_none=True)
    reviewed_at = fields.DateTimeField(allow_none=True)
    resolved_at = fields.DateTimeField(allow_none=True)

    # Moderation scores
    toxicity_score = fields.FloatField(allow_none=True)
    spam_score = fields.FloatField(allow_none=True)
    inappropriate_score = fields.FloatField(allow_none=True)
    overall_score = fields.FloatField(allow_none=True)

    # Moderation categories
    violation_categories = fields.ListField(fields.StrField(), default=list)
    # Possible categories: "spam", "harassment", "hate_speech", "violence", "nudity", "false_info"

    # Moderation context
    context = fields.DictField(default=dict)
    source = fields.StrField(
        allow_none=True
    )  # "automated", "user_report", "moderator_review"

    # Moderation escalation
    is_escalated = fields.BoolField(default=False)
    escalation_reason = fields.StrField(allow_none=True)
    escalated_to = fields.ObjectIdField(allow_none=True)
    escalated_at = fields.DateTimeField(allow_none=True)

    # Moderation appeals
    is_appealed = fields.BoolField(default=False)
    appeal_reason = fields.StrField(allow_none=True)
    appealed_by = fields.ObjectIdField(allow_none=True)
    appealed_at = fields.DateTimeField(allow_none=True)
    appeal_status = fields.StrField(
        allow_none=True
    )  # "pending", "approved", "rejected"

    # Moderation history
    moderation_history = fields.ListField(fields.DictField(), default=list)

    # Moderation settings
    is_public = fields.BoolField(default=False)
    is_visible_to_user = fields.BoolField(default=True)

    class Meta:
        collection_name = "comment_moderations"
        indexes = [
            "comment_id",
            "reply_id",
            "status",
            "moderation_type",
            "flagged_by",
            "moderated_by",
            "reviewed_by",
            "is_escalated",
            "is_appealed",
            "created_at",
        ]

    def is_automated(self) -> bool:
        """Check if moderation is automated"""
        return self.moderation_type == "automated"

    def is_manual(self) -> bool:
        """Check if moderation is manual"""
        return self.moderation_type == "manual"

    def is_user_report(self) -> bool:
        """Check if moderation is from user report"""
        return self.moderation_type == "user_report"

    def is_pending(self) -> bool:
        """Check if moderation is pending"""
        return self.status == ModerationStatus.PENDING

    def is_approved(self) -> bool:
        """Check if moderation is approved"""
        return self.status == ModerationStatus.APPROVED

    def is_rejected(self) -> bool:
        """Check if moderation is rejected"""
        return self.status == ModerationStatus.REJECTED

    def is_flagged(self) -> bool:
        """Check if moderation is flagged"""
        return self.status == ModerationStatus.FLAGGED

    def is_under_review(self) -> bool:
        """Check if moderation is under review"""
        return self.status == ModerationStatus.UNDER_REVIEW

    def check_is_escalated(self) -> bool:
        """Check if moderation is escalated"""
        return self.is_escalated

    def is_resolved(self) -> bool:
        """Check if moderation is resolved"""
        return self.status == ModerationStatus.RESOLVED

    def approve(self, reviewed_by: str, notes: str | None = None):
        """Approve the moderation"""
        self.status = ModerationStatus.APPROVED
        self.reviewed_by = reviewed_by
        self.reviewed_at = get_current_utc_datetime()
        if notes:
            self.moderation_notes = notes

    def reject(self, reviewed_by: str, notes: str | None = None):
        """Reject the moderation"""
        self.status = ModerationStatus.REJECTED
        self.reviewed_by = reviewed_by
        self.reviewed_at = get_current_utc_datetime()
        if notes:
            self.moderation_notes = notes

    def flag(self, flagged_by: str, reason: str):
        """Flag the content"""
        self.status = ModerationStatus.FLAGGED
        self.flagged_by = flagged_by
        self.flagged_at = get_current_utc_datetime()
        self.moderation_reason = reason

    def escalate(self, reason: str, escalated_to: str):
        """Escalate the moderation"""
        self.is_escalated = True
        self.escalation_reason = reason
        self.escalated_to = escalated_to
        self.escalated_at = get_current_utc_datetime()
        self.status = ModerationStatus.ESCALATED

    def resolve(self, resolved_by: str, notes: str | None = None):
        """Resolve the moderation"""
        self.status = ModerationStatus.RESOLVED
        self.resolved_at = get_current_utc_datetime()
        if notes:
            self.moderation_notes = notes

    def add_action(self, action: str):
        """Add moderation action"""
        if action not in self.actions_taken:
            self.actions_taken.append(action)

    def remove_action(self, action: str):
        """Remove moderation action"""
        if action in self.actions_taken:
            self.actions_taken.remove(action)

    def add_violation_category(self, category: str):
        """Add violation category"""
        if category not in self.violation_categories:
            self.violation_categories.append(category)

    def remove_violation_category(self, category: str):
        """Remove violation category"""
        if category in self.violation_categories:
            self.violation_categories.remove(category)

    def set_moderation_scores(
        self,
        toxicity_score: float | None = None,
        spam_score: float | None = None,
        inappropriate_score: float | None = None,
        overall_score: float | None = None,
    ):
        """Set moderation scores"""
        if toxicity_score is not None:
            self.toxicity_score = toxicity_score
        if spam_score is not None:
            self.spam_score = spam_score
        if inappropriate_score is not None:
            self.inappropriate_score = inappropriate_score
        if overall_score is not None:
            self.overall_score = overall_score

    def appeal(self, appealed_by: str, reason: str):
        """Appeal the moderation"""
        self.is_appealed = True
        self.appeal_reason = reason
        self.appealed_by = appealed_by
        self.appealed_at = get_current_utc_datetime()
        self.appeal_status = "pending"

    def approve_appeal(self, approved_by: str, notes: str | None = None):
        """Approve the appeal"""
        self.appeal_status = "approved"
        if notes:
            self.moderation_notes = notes

    def reject_appeal(self, rejected_by: str, notes: str | None = None):
        """Reject the appeal"""
        self.appeal_status = "rejected"
        if notes:
            self.moderation_notes = notes

    def add_moderation_history(
        self, action: str, performed_by: str, notes: str | None = None
    ):
        """Add moderation history entry"""
        history_entry = {
            "action": action,
            "performed_by": performed_by,
            "performed_at": get_current_timestamp(),
            "notes": notes,
        }
        self.moderation_history.append(history_entry)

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

    def get_moderation_duration(self) -> int | None:
        """Get moderation duration in minutes"""
        if not self.flagged_at or not self.resolved_at:
            return None

        duration = self.resolved_at - self.flagged_at
        return int(duration.total_seconds() / 60)

    def get_appeal_duration(self) -> int | None:
        """Get appeal duration in minutes"""
        if not self.appealed_at or not self.appeal_status:
            return None

        end_time = get_current_utc_datetime()
        if self.appeal_status in ["approved", "rejected"]:
            end_time = (
                self.reviewed_at or self.resolved_at or get_current_utc_datetime()
            )

        duration = end_time - self.appealed_at
        return int(duration.total_seconds() / 60)

    def to_dict(self) -> dict[str, Any]:
        """Convert moderation to dictionary"""
        return {
            'id': str(self.id),
            'comment_id': str(self.comment_id),
            'reply_id': str(self.reply_id) if self.reply_id else None,
            'status': self.status,
            'moderation_type': self.moderation_type,
            'original_content': self.original_content,
            'moderated_content': self.moderated_content,
            'moderation_reason': self.moderation_reason,
            'moderation_notes': self.moderation_notes,
            'actions_taken': self.actions_taken,
            'flagged_by': str(self.flagged_by) if self.flagged_by else None,
            'moderated_by': str(self.moderated_by) if self.moderated_by else None,
            'reviewed_by': str(self.reviewed_by) if self.reviewed_by else None,
            'flagged_at': self.flagged_at.isoformat() if self.flagged_at else None,
            'moderated_at': (
                self.moderated_at.isoformat() if self.moderated_at else None
            ),
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'toxicity_score': self.toxicity_score,
            'spam_score': self.spam_score,
            'inappropriate_score': self.inappropriate_score,
            'overall_score': self.overall_score,
            'violation_categories': self.violation_categories,
            'context': self.context,
            'source': self.source,
            'is_escalated': self.is_escalated,
            'escalation_reason': self.escalation_reason,
            'escalated_to': str(self.escalated_to) if self.escalated_to else None,
            'escalated_at': (
                self.escalated_at.isoformat() if self.escalated_at else None
            ),
            'is_appealed': self.is_appealed,
            'appeal_reason': self.appeal_reason,
            'appealed_by': str(self.appealed_by) if self.appealed_by else None,
            'appealed_at': self.appealed_at.isoformat() if self.appealed_at else None,
            'appeal_status': self.appeal_status,
            'moderation_history': self.moderation_history,
            'is_public': self.is_public,
            'is_visible_to_user': self.is_visible_to_user,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_comment(cls, comment_id: str):
        """Find moderations by comment"""
        return cls.find({'comment_id': comment_id})

    @classmethod
    async def find_by_reply(cls, reply_id: str):
        """Find moderations by reply"""
        return cls.find({'reply_id': reply_id})

    @classmethod
    async def find_by_status(cls, status: str, limit: int = 50, skip: int = 0):
        """Find moderations by status"""
        return cls.find({'status': status}).limit(limit).skip(skip)

    @classmethod
    async def find_pending_moderations(cls, limit: int = 100):
        """Find pending moderations"""
        return cls.find({'status': ModerationStatus.PENDING}).limit(limit)

    @classmethod
    async def find_escalated_moderations(cls, limit: int = 50):
        """Find escalated moderations"""
        return cls.find({'is_escalated': True}).limit(limit)

    @classmethod
    async def find_appealed_moderations(cls, limit: int = 50):
        """Find appealed moderations"""
        return cls.find({'is_appealed': True}).limit(limit)

    @classmethod
    async def find_by_moderator(cls, moderator_id: str, limit: int = 50, skip: int = 0):
        """Find moderations by moderator"""
        return cls.find({'moderated_by': moderator_id}).limit(limit).skip(skip)

    @classmethod
    async def find_by_reviewer(cls, reviewer_id: str, limit: int = 50, skip: int = 0):
        """Find moderations by reviewer"""
        return cls.find({'reviewed_by': reviewer_id}).limit(limit).skip(skip)

    @classmethod
    async def find_by_violation_category(cls, category: str, limit: int = 50):
        """Find moderations by violation category"""
        return cls.find({'violation_categories': category}).limit(limit)

    @classmethod
    async def find_high_risk_moderations(cls, limit: int = 50):
        """Find high-risk moderations"""
        return cls.find({'overall_score': {'$gte': 0.8}}).limit(limit)

    @classmethod
    async def count_moderations_by_status(cls, status: str) -> int:
        """Count moderations by status"""
        return await cls.count_documents({'status': status})

    @classmethod
    async def count_moderations_by_moderator(cls, moderator_id: str) -> int:
        """Count moderations by moderator"""
        return await cls.count_documents({'moderated_by': moderator_id})

    @classmethod
    async def get_moderation_stats(cls) -> dict[str, int]:
        """Get moderation statistics"""
        # TODO: Implement MongoDB aggregation
        return {}

    @classmethod
    async def cleanup_old_moderations(cls, days: int = 365):
        """Clean up old resolved moderations"""

        cutoff_date = get_current_utc_datetime() - timedelta(days=days)

        old_moderations = await cls.find(
            {'status': ModerationStatus.RESOLVED, 'resolved_at': {'$lte': cutoff_date}}
        ).to_list(None)

        for moderation in old_moderations:
            await moderation.delete()

        return len(old_moderations)
