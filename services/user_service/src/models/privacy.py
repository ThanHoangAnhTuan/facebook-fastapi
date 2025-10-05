"""
Privacy settings model for user privacy controls
"""

from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class PrivacyLevel(str, Enum):
    """Privacy level options"""

    PUBLIC = "public"
    FRIENDS = "friends"
    FRIENDS_OF_FRIENDS = "friends_of_friends"
    ONLY_ME = "only_me"
    CUSTOM = "custom"


class PrivacySettings(BaseDocument):
    """
    User privacy settings and controls
    """

    user_id = fields.ObjectIdField(required=True, unique=True)

    # Profile visibility
    profile_visibility = fields.StrField(default=PrivacyLevel.PUBLIC)
    profile_picture_visibility = fields.StrField(default=PrivacyLevel.PUBLIC)
    cover_photo_visibility = fields.StrField(default=PrivacyLevel.PUBLIC)
    bio_visibility = fields.StrField(default=PrivacyLevel.PUBLIC)
    contact_info_visibility = fields.StrField(default=PrivacyLevel.FRIENDS)

    # Posts and content visibility
    posts_visibility = fields.StrField(default=PrivacyLevel.FRIENDS)
    posts_default_visibility = fields.StrField(default=PrivacyLevel.FRIENDS)
    allow_friends_to_post = fields.BoolField(default=True)
    allow_others_to_tag = fields.BoolField(default=True)
    review_tags_before_posting = fields.BoolField(default=False)

    # Friend list and connections
    friend_list_visibility = fields.StrField(default=PrivacyLevel.FRIENDS)
    followers_visibility = fields.StrField(default=PrivacyLevel.PUBLIC)
    following_visibility = fields.StrField(default=PrivacyLevel.PUBLIC)
    mutual_friends_visibility = fields.StrField(default=PrivacyLevel.FRIENDS)

    # Search and discovery
    search_visibility = fields.BoolField(default=True)
    search_engine_indexing = fields.BoolField(default=True)
    phone_number_search = fields.BoolField(default=False)
    email_search = fields.BoolField(default=False)

    # Activity and presence
    online_status_visibility = fields.StrField(default=PrivacyLevel.FRIENDS)
    last_seen_visibility = fields.StrField(default=PrivacyLevel.FRIENDS)
    activity_status_visibility = fields.StrField(default=PrivacyLevel.FRIENDS)
    typing_indicator = fields.BoolField(default=True)
    read_receipts = fields.BoolField(default=True)

    # Messages and communication
    message_requests = fields.StrField(
        default="friends"
    )  # "everyone", "friends", "none"
    message_filtering = fields.BoolField(default=True)
    allow_stranger_messages = fields.BoolField(default=False)
    message_forwarding = fields.BoolField(default=True)

    # Timeline and feed
    timeline_posts_allowed = fields.StrField(default=PrivacyLevel.FRIENDS)
    timeline_review_posts = fields.BoolField(default=False)
    timeline_review_tags = fields.BoolField(default=False)
    timeline_review_mentions = fields.BoolField(default=False)

    # Location and check-ins
    location_sharing = fields.BoolField(default=False)
    location_history = fields.BoolField(default=False)
    check_in_visibility = fields.StrField(default=PrivacyLevel.FRIENDS)
    nearby_friends = fields.BoolField(default=False)

    # Data and information sharing
    data_processing_consent = fields.BoolField(default=False)
    marketing_communications = fields.BoolField(default=False)
    personalized_ads = fields.BoolField(default=True)
    analytics_tracking = fields.BoolField(default=True)
    third_party_sharing = fields.BoolField(default=False)

    # Blocking and restrictions
    blocked_users = fields.ListField(fields.ObjectIdField(), default=list)
    restricted_users = fields.ListField(fields.ObjectIdField(), default=list)
    blocked_pages = fields.ListField(fields.ObjectIdField(), default=list)
    blocked_groups = fields.ListField(fields.ObjectIdField(), default=list)

    # Custom privacy rules
    custom_rules = fields.DictField(default=dict)

    # Privacy audit
    last_privacy_review = fields.DateTimeField(allow_none=True)
    privacy_score = fields.IntField(default=50)  # 0-100, higher is more private

    class Meta:
        collection_name = "privacy_settings"
        indexes = [
            "user_id",
            "profile_visibility",
            "posts_visibility",
            "search_visibility",
        ]

    def set_profile_visibility(self, level: PrivacyLevel):
        """Set profile visibility level"""
        self.profile_visibility = level
        self._update_privacy_score()

    def set_posts_visibility(self, level: PrivacyLevel):
        """Set posts visibility level"""
        self.posts_visibility = level
        self.posts_default_visibility = level
        self._update_privacy_score()

    def set_friend_list_visibility(self, level: PrivacyLevel):
        """Set friend list visibility level"""
        self.friend_list_visibility = level
        self._update_privacy_score()

    def enable_maximum_privacy(self):
        """Enable maximum privacy settings"""
        self.profile_visibility = PrivacyLevel.ONLY_ME
        self.profile_picture_visibility = PrivacyLevel.FRIENDS
        self.cover_photo_visibility = PrivacyLevel.FRIENDS
        self.bio_visibility = PrivacyLevel.FRIENDS
        self.contact_info_visibility = PrivacyLevel.ONLY_ME

        self.posts_visibility = PrivacyLevel.ONLY_ME
        self.posts_default_visibility = PrivacyLevel.ONLY_ME
        self.allow_friends_to_post = False
        self.allow_others_to_tag = False
        self.review_tags_before_posting = True

        self.friend_list_visibility = PrivacyLevel.ONLY_ME
        self.followers_visibility = PrivacyLevel.ONLY_ME
        self.following_visibility = PrivacyLevel.ONLY_ME
        self.mutual_friends_visibility = PrivacyLevel.ONLY_ME

        self.search_visibility = False
        self.search_engine_indexing = False
        self.phone_number_search = False
        self.email_search = False

        self.online_status_visibility = PrivacyLevel.ONLY_ME
        self.last_seen_visibility = PrivacyLevel.ONLY_ME
        self.activity_status_visibility = PrivacyLevel.ONLY_ME
        self.typing_indicator = False
        self.read_receipts = False

        self.message_requests = "none"
        self.message_filtering = True
        self.allow_stranger_messages = False
        self.message_forwarding = False

        self.timeline_posts_allowed = PrivacyLevel.ONLY_ME
        self.timeline_review_posts = True
        self.timeline_review_tags = True
        self.timeline_review_mentions = True

        self.location_sharing = False
        self.location_history = False
        self.check_in_visibility = PrivacyLevel.ONLY_ME
        self.nearby_friends = False

        self.data_processing_consent = False
        self.marketing_communications = False
        self.personalized_ads = False
        self.analytics_tracking = False
        self.third_party_sharing = False

        self._update_privacy_score()

    def enable_public_mode(self):
        """Enable public visibility settings"""
        self.profile_visibility = PrivacyLevel.PUBLIC
        self.profile_picture_visibility = PrivacyLevel.PUBLIC
        self.cover_photo_visibility = PrivacyLevel.PUBLIC
        self.bio_visibility = PrivacyLevel.PUBLIC
        self.contact_info_visibility = PrivacyLevel.PUBLIC

        self.posts_visibility = PrivacyLevel.PUBLIC
        self.posts_default_visibility = PrivacyLevel.PUBLIC
        self.allow_friends_to_post = True
        self.allow_others_to_tag = True
        self.review_tags_before_posting = False

        self.friend_list_visibility = PrivacyLevel.PUBLIC
        self.followers_visibility = PrivacyLevel.PUBLIC
        self.following_visibility = PrivacyLevel.PUBLIC
        self.mutual_friends_visibility = PrivacyLevel.PUBLIC

        self.search_visibility = True
        self.search_engine_indexing = True
        self.phone_number_search = True
        self.email_search = True

        self.online_status_visibility = PrivacyLevel.PUBLIC
        self.last_seen_visibility = PrivacyLevel.PUBLIC
        self.activity_status_visibility = PrivacyLevel.PUBLIC
        self.typing_indicator = True
        self.read_receipts = True

        self.message_requests = "everyone"
        self.message_filtering = False
        self.allow_stranger_messages = True
        self.message_forwarding = True

        self.timeline_posts_allowed = PrivacyLevel.PUBLIC
        self.timeline_review_posts = False
        self.timeline_review_tags = False
        self.timeline_review_mentions = False

        self.location_sharing = True
        self.location_history = True
        self.check_in_visibility = PrivacyLevel.PUBLIC
        self.nearby_friends = True

        self.data_processing_consent = True
        self.marketing_communications = True
        self.personalized_ads = True
        self.analytics_tracking = True
        self.third_party_sharing = True

        self._update_privacy_score()

    def block_user(self, user_id: str):
        """Block a user"""
        if user_id not in self.blocked_users:
            self.blocked_users.append(user_id)
        # Remove from restricted if present
        if user_id in self.restricted_users:
            self.restricted_users.remove(user_id)

    def unblock_user(self, user_id: str):
        """Unblock a user"""
        if user_id in self.blocked_users:
            self.blocked_users.remove(user_id)

    def restrict_user(self, user_id: str):
        """Restrict a user (limited interaction)"""
        if user_id not in self.restricted_users:
            self.restricted_users.append(user_id)
        # Remove from blocked if present
        if user_id in self.blocked_users:
            self.blocked_users.remove(user_id)

    def unrestrict_user(self, user_id: str):
        """Remove user restriction"""
        if user_id in self.restricted_users:
            self.restricted_users.remove(user_id)

    def is_user_blocked(self, user_id: str) -> bool:
        """Check if user is blocked"""
        return user_id in self.blocked_users

    def is_user_restricted(self, user_id: str) -> bool:
        """Check if user is restricted"""
        return user_id in self.restricted_users

    def add_custom_rule(self, rule_name: str, rule_config: dict[str, Any]):
        """Add custom privacy rule"""
        if not self.custom_rules:
            self.custom_rules = {}
        self.custom_rules[rule_name] = rule_config

    def remove_custom_rule(self, rule_name: str):
        """Remove custom privacy rule"""
        if self.custom_rules and rule_name in self.custom_rules:
            del self.custom_rules[rule_name]

    def _calculate_visibility_score(self, level: str, max_points: int) -> int:
        """Calculate score for a privacy level setting"""
        score_map = {
            PrivacyLevel.ONLY_ME: max_points,
            PrivacyLevel.FRIENDS: int(max_points * 0.75),
            PrivacyLevel.FRIENDS_OF_FRIENDS: int(max_points * 0.5),
            PrivacyLevel.PUBLIC: 0,
        }
        return score_map.get(level, 0)

    def _update_privacy_score(self):
        """Calculate privacy score based on current settings"""
        score = 0

        # Profile visibility (20 points)
        score += self._calculate_visibility_score(self.profile_visibility, 20)

        # Posts visibility (20 points)
        score += self._calculate_visibility_score(self.posts_visibility, 20)

        # Search visibility (15 points)
        if not self.search_visibility:
            score += 15
        elif not self.search_engine_indexing:
            score += 10

        # Activity visibility (15 points)
        score += self._calculate_visibility_score(self.online_status_visibility, 15)

        # Data sharing (15 points)
        if not self.data_processing_consent:
            score += 15
        elif not self.third_party_sharing:
            score += 10
        elif not self.personalized_ads:
            score += 5

        # Location sharing (10 points)
        if not self.location_sharing:
            score += 10
        elif not self.location_history:
            score += 5

        # Message settings (5 points)
        message_score = {"none": 5, "friends": 3}.get(self.message_requests, 0)
        score += message_score

        self.privacy_score = min(score, 100)

    async def save(self, *args, **kwargs):
        """Override save to update privacy score and review date"""
        self._update_privacy_score()
        self.last_privacy_review = get_current_utc_datetime()
        return await super().save(*args, **kwargs)

    def to_dict(self) -> dict[str, Any]:
        """Convert privacy settings to dictionary"""
        return {
            'user_id': str(self.user_id),
            'profile_visibility': self.profile_visibility,
            'profile_picture_visibility': self.profile_picture_visibility,
            'cover_photo_visibility': self.cover_photo_visibility,
            'bio_visibility': self.bio_visibility,
            'contact_info_visibility': self.contact_info_visibility,
            'posts_visibility': self.posts_visibility,
            'posts_default_visibility': self.posts_default_visibility,
            'allow_friends_to_post': self.allow_friends_to_post,
            'allow_others_to_tag': self.allow_others_to_tag,
            'review_tags_before_posting': self.review_tags_before_posting,
            'friend_list_visibility': self.friend_list_visibility,
            'followers_visibility': self.followers_visibility,
            'following_visibility': self.following_visibility,
            'mutual_friends_visibility': self.mutual_friends_visibility,
            'search_visibility': self.search_visibility,
            'search_engine_indexing': self.search_engine_indexing,
            'phone_number_search': self.phone_number_search,
            'email_search': self.email_search,
            'online_status_visibility': self.online_status_visibility,
            'last_seen_visibility': self.last_seen_visibility,
            'activity_status_visibility': self.activity_status_visibility,
            'typing_indicator': self.typing_indicator,
            'read_receipts': self.read_receipts,
            'message_requests': self.message_requests,
            'message_filtering': self.message_filtering,
            'allow_stranger_messages': self.allow_stranger_messages,
            'message_forwarding': self.message_forwarding,
            'timeline_posts_allowed': self.timeline_posts_allowed,
            'timeline_review_posts': self.timeline_review_posts,
            'timeline_review_tags': self.timeline_review_tags,
            'timeline_review_mentions': self.timeline_review_mentions,
            'location_sharing': self.location_sharing,
            'location_history': self.location_history,
            'check_in_visibility': self.check_in_visibility,
            'nearby_friends': self.nearby_friends,
            'data_processing_consent': self.data_processing_consent,
            'marketing_communications': self.marketing_communications,
            'personalized_ads': self.personalized_ads,
            'analytics_tracking': self.analytics_tracking,
            'third_party_sharing': self.third_party_sharing,
            'blocked_users': [str(user_id) for user_id in self.blocked_users],
            'restricted_users': [str(user_id) for user_id in self.restricted_users],
            'blocked_pages': [str(page_id) for page_id in self.blocked_pages],
            'blocked_groups': [str(group_id) for group_id in self.blocked_groups],
            'custom_rules': self.custom_rules,
            'last_privacy_review': (
                self.last_privacy_review.isoformat()
                if self.last_privacy_review
                else None
            ),
            'privacy_score': self.privacy_score,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
