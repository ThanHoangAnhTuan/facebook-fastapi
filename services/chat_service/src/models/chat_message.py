from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp, get_current_utc_datetime

# Constants
MIN_PARTICIPANTS_FOR_DELIVERY = 2
MIN_PARTICIPANTS_FOR_READ = 2


class MessageType(str, Enum):
    """Message types"""

    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    FILE = "file"
    LOCATION = "location"
    CONTACT = "contact"
    STICKER = "sticker"
    GIF = "gif"
    POLL = "poll"
    SYSTEM = "system"
    CALL = "call"
    VOICE_MESSAGE = "voice_message"
    VIDEO_MESSAGE = "video_message"


class MessageStatus(str, Enum):
    """Message status"""

    SENDING = "sending"
    SENT = "sent"
    DELIVERED = "delivered"
    READ = "read"
    FAILED = "failed"
    DELETED = "deleted"
    EDITED = "edited"


class MessagePriority(str, Enum):
    """Message priority"""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class ChatMessage(BaseDocument):
    """
    Chat message model for individual messages in conversations
    """

    # Basic information
    conversation_id = fields.ObjectIdField(required=True, help_text="Conversation ID")
    sender_id = fields.ObjectIdField(
        required=True, help_text="User who sent the message"
    )
    message_type = fields.StrField(
        required=True, choices=MessageType, help_text="Type of message"
    )
    status = fields.StrField(
        choices=MessageStatus, default=MessageStatus.SENDING, help_text="Message status"
    )
    priority = fields.StrField(
        choices=MessagePriority,
        default=MessagePriority.NORMAL,
        help_text="Message priority",
    )

    # Message content
    content = fields.StrField(help_text="Message text content")
    formatted_content = fields.StrField(
        help_text="Formatted message content (HTML/Markdown)"
    )
    content_language = fields.StrField(help_text="Language of the message content")

    # Message threading and replies
    parent_message_id = fields.ObjectIdField(
        help_text="Parent message ID (for replies)"
    )
    thread_id = fields.ObjectIdField(help_text="Thread ID (for message threads)")
    reply_to_message_id = fields.ObjectIdField(help_text="Message being replied to")
    is_thread_starter = fields.BoolField(
        default=False, help_text="Whether this starts a thread"
    )

    # Message metadata
    message_metadata = fields.DictField(
        default=dict, help_text="Additional message metadata"
    )
    client_message_id = fields.StrField(help_text="Client-side message ID")
    client_timestamp = fields.DateTimeField(help_text="Client-side timestamp")

    # Delivery and read status
    delivered_to = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Users who received the message"
    )
    read_by = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Users who read the message"
    )
    read_at = fields.DictField(default=dict, help_text="Read timestamps by user ID")
    delivered_at = fields.DictField(
        default=dict, help_text="Delivery timestamps by user ID"
    )

    # Message reactions
    reaction_count = fields.IntField(default=0, help_text="Total number of reactions")
    reactions = fields.DictField(default=dict, help_text="Reactions by type and user")

    # Mentions and tags
    mentioned_users = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Mentioned user IDs"
    )
    hashtags = fields.ListField(
        fields.StrField(), default=list, help_text="Hashtags in the message"
    )
    mentions_processed = fields.BoolField(
        default=False, help_text="Whether mentions have been processed"
    )

    # Message editing
    is_edited = fields.BoolField(
        default=False, help_text="Whether message has been edited"
    )
    edited_at = fields.DateTimeField(help_text="Last edit timestamp")
    edit_count = fields.IntField(default=0, help_text="Number of times edited")
    original_content = fields.StrField(help_text="Original message content")

    # Message deletion
    is_deleted = fields.BoolField(default=False, help_text="Whether message is deleted")
    deleted_at = fields.DateTimeField(help_text="Deletion timestamp")
    deleted_by = fields.ObjectIdField(help_text="User who deleted the message")
    deletion_reason = fields.StrField(help_text="Reason for deletion")

    # Message forwarding
    is_forwarded = fields.BoolField(
        default=False, help_text="Whether message is forwarded"
    )
    forwarded_from_message_id = fields.ObjectIdField(
        help_text="Original message ID if forwarded"
    )
    forwarded_from_conversation_id = fields.ObjectIdField(
        help_text="Original conversation ID if forwarded"
    )
    forwarded_by = fields.ObjectIdField(help_text="User who forwarded the message")
    forwarded_at = fields.DateTimeField(help_text="Forward timestamp")

    # Message encryption
    is_encrypted = fields.BoolField(
        default=False, help_text="Whether message is encrypted"
    )
    encryption_key_id = fields.StrField(help_text="Encryption key identifier")
    encrypted_content = fields.StrField(help_text="Encrypted message content")

    # Message moderation
    moderation_status = fields.StrField(
        default="pending", help_text="Content moderation status"
    )
    moderation_score = fields.FloatField(help_text="Moderation confidence score")
    moderation_flags = fields.ListField(
        fields.StrField(), default=list, help_text="Moderation flags"
    )
    is_flagged = fields.BoolField(default=False, help_text="Whether message is flagged")
    flagged_by = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Users who flagged the message"
    )

    # Message analytics
    view_count = fields.IntField(default=0, help_text="Number of times viewed")
    share_count = fields.IntField(default=0, help_text="Number of times shared")
    copy_count = fields.IntField(default=0, help_text="Number of times copied")
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    # Message expiration
    expires_at = fields.DateTimeField(help_text="Message expiration timestamp")
    auto_delete = fields.BoolField(
        default=False, help_text="Whether to auto-delete message"
    )

    # Related entities
    related_post_id = fields.ObjectIdField(help_text="Related post ID")
    related_event_id = fields.ObjectIdField(help_text="Related event ID")
    related_media_id = fields.ObjectIdField(help_text="Related media ID")

    class Meta:
        collection = "chat_messages"
        indexes = [
            "conversation_id",
            "sender_id",
            "message_type",
            "status",
            "parent_message_id",
            "thread_id",
            "reply_to_message_id",
            "is_deleted",
            "is_edited",
            "is_forwarded",
            "moderation_status",
            "expires_at",
            ("conversation_id", "created_at"),
            ("sender_id", "created_at"),
            ("conversation_id", "status"),
            ("message_type", "created_at"),
            ("parent_message_id", "created_at"),
            ("thread_id", "created_at"),
        ]

    def mark_as_sent(self):
        """Mark message as sent"""
        self.status = MessageStatus.SENT

    def mark_as_delivered(self, user_id: ObjectId):
        """Mark message as delivered to user"""
        if user_id not in self.delivered_to:
            self.delivered_to.append(user_id)
            self.delivered_at[str(user_id)] = get_current_timestamp()

        # Update status if delivered to all participants
        if len(self.delivered_to) >= MIN_PARTICIPANTS_FOR_DELIVERY:
            self.status = MessageStatus.DELIVERED

    def mark_as_read(self, user_id: ObjectId):
        """Mark message as read by user"""
        if user_id not in self.read_by:
            self.read_by.append(user_id)
            self.read_at[str(user_id)] = get_current_timestamp()

        # Update status if read by all participants
        if len(self.read_by) >= MIN_PARTICIPANTS_FOR_READ:
            self.status = MessageStatus.READ

    def add_reaction(self, user_id: ObjectId, reaction_type: str):
        """Add reaction to message"""
        if not self.reactions:
            self.reactions = {}

        if reaction_type not in self.reactions:
            self.reactions[reaction_type] = []

        if user_id not in self.reactions[reaction_type]:
            self.reactions[reaction_type].append(user_id)
            self.reaction_count += 1

    def remove_reaction(self, user_id: ObjectId, reaction_type: str):
        """Remove reaction from message"""
        if (
            self.reactions
            and reaction_type in self.reactions
            and user_id in self.reactions[reaction_type]
        ):
            self.reactions[reaction_type].remove(user_id)
            self.reaction_count -= 1

            # Remove reaction type if empty
            if not self.reactions[reaction_type]:
                del self.reactions[reaction_type]

    def get_reaction_count(self, reaction_type: str) -> int:
        """Get count of specific reaction type"""
        if self.reactions and reaction_type in self.reactions:
            return len(self.reactions[reaction_type])
        return 0

    def has_reaction(self, user_id: ObjectId, reaction_type: str) -> bool:
        """Check if user has reacted with specific type"""
        return (
            self.reactions
            and reaction_type in self.reactions
            and user_id in self.reactions[reaction_type]
        )

    def add_mention(self, user_id: ObjectId):
        """Add user mention to message"""
        if user_id not in self.mentioned_users:
            self.mentioned_users.append(user_id)

    def remove_mention(self, user_id: ObjectId):
        """Remove user mention from message"""
        if user_id in self.mentioned_users:
            self.mentioned_users.remove(user_id)

    def add_hashtag(self, hashtag: str):
        """Add hashtag to message"""
        if hashtag not in self.hashtags:
            self.hashtags.append(hashtag)

    def remove_hashtag(self, hashtag: str):
        """Remove hashtag from message"""
        if hashtag in self.hashtags:
            self.hashtags.remove(hashtag)

    def edit_message(self, new_content: str, user_id: ObjectId):
        """Edit message content"""
        if not self.is_edited:
            self.original_content = self.content

        self.content = new_content
        self.is_edited = True
        self.edited_at = get_current_utc_datetime()
        self.edit_count += 1
        self.updated_by = user_id

    def delete_message(self, user_id: ObjectId, reason: str | None = None):
        """Delete message"""
        self.is_deleted = True
        self.deleted_at = get_current_utc_datetime()
        self.deleted_by = user_id
        self.deletion_reason = reason
        self.status = MessageStatus.DELETED

    def restore_message(self, user_id: ObjectId):
        """Restore deleted message"""
        self.is_deleted = False
        self.deleted_at = None
        self.deleted_by = None
        self.deletion_reason = None
        self.status = MessageStatus.SENT

    def forward_message(
        self,
        from_conversation_id: ObjectId,
        from_message_id: ObjectId,
        user_id: ObjectId,
    ):
        """Mark message as forwarded"""
        self.is_forwarded = True
        self.forwarded_from_conversation_id = from_conversation_id
        self.forwarded_from_message_id = from_message_id
        self.forwarded_by = user_id
        self.forwarded_at = get_current_utc_datetime()

    def flag_message(self, user_id: ObjectId, reason: str | None = None):
        """Flag message for moderation"""
        if user_id not in self.flagged_by:
            self.flagged_by.append(user_id)

        self.is_flagged = True
        if reason:
            self.moderation_flags.append(reason)

    def unflag_message(self, user_id: ObjectId):
        """Remove flag from message"""
        if user_id in self.flagged_by:
            self.flagged_by.remove(user_id)

        if not self.flagged_by:
            self.is_flagged = False

    def set_moderation_result(self, status: str, score: float, flags: list[str]):
        """Set content moderation result"""
        self.moderation_status = status
        self.moderation_score = score
        self.moderation_flags = flags

    def is_text_message(self) -> bool:
        """Check if message is text type"""
        return self.message_type == MessageType.TEXT

    def is_media_message(self) -> bool:
        """Check if message contains media"""
        return self.message_type in [
            MessageType.IMAGE,
            MessageType.VIDEO,
            MessageType.AUDIO,
            MessageType.FILE,
        ]

    def is_system_message(self) -> bool:
        """Check if message is system message"""
        return self.message_type == MessageType.SYSTEM

    def is_reply(self) -> bool:
        """Check if message is a reply"""
        return self.reply_to_message_id is not None

    def check_is_thread_starter(self) -> bool:
        """Check if message starts a thread"""
        return self.is_thread_starter

    def is_in_thread(self) -> bool:
        """Check if message is in a thread"""
        return self.thread_id is not None

    def is_expired(self) -> bool:
        """Check if message has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def increment_view_count(self):
        """Increment view count"""
        self.view_count += 1

    def increment_share_count(self):
        """Increment share count"""
        self.share_count += 1

    def increment_copy_count(self):
        """Increment copy count"""
        self.copy_count += 1

    def set_analytics_data(self, key: str, value: Any):
        """Set analytics data"""
        if not self.analytics_data:
            self.analytics_data = {}
        self.analytics_data[key] = value

    def get_analytics_data(self, key: str, default: Any = None) -> Any:
        """Get analytics data"""
        return self.analytics_data.get(key, default) if self.analytics_data else default

    def to_public_dict(self) -> dict[str, Any]:
        """Convert to public dictionary, excluding sensitive information"""
        data = self.to_dict(
            exclude_fields=[
                'encrypted_content',
                'encryption_key_id',
                'analytics_data',
                'moderation_flags',
                'flagged_by',
                'deletion_reason',
            ]
        )

        # Add computed fields
        data['is_expired'] = self.is_expired()
        data['is_text_message'] = self.is_text_message()
        data['is_media_message'] = self.is_media_message()
        data['is_system_message'] = self.is_system_message()
        data['is_reply'] = self.is_reply()
        data['is_thread_starter'] = self.check_is_thread_starter()
        data['is_in_thread'] = self.is_in_thread()

        return data
