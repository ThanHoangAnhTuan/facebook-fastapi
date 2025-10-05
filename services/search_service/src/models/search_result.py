from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class ResultType(str, Enum):
    """Result types"""

    POST = "post"
    USER = "user"
    COMMENT = "comment"
    GROUP = "group"
    PAGE = "page"
    EVENT = "event"
    MEDIA = "media"
    HASHTAG = "hashtag"
    LOCATION = "location"
    ARTICLE = "article"
    PRODUCT = "product"
    SERVICE = "service"
    CUSTOM = "custom"


class ResultStatus(str, Enum):
    """Result status"""

    ACTIVE = "active"
    HIDDEN = "hidden"
    DELETED = "deleted"
    ARCHIVED = "archived"
    MODERATED = "moderated"
    FLAGGED = "flagged"
    SPAM = "spam"


class ResultRelevance(str, Enum):
    """Result relevance levels"""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    EXACT = "exact"


class SearchResult(BaseDocument):
    """
    Search result model for managing search results and their metadata
    """

    # Basic information
    query_id = fields.ObjectIdField(required=True, help_text="Search query ID")
    result_type = fields.StrField(
        required=True, choices=ResultType, help_text="Type of result"
    )
    status = fields.StrField(
        choices=ResultStatus, default=ResultStatus.ACTIVE, help_text="Result status"
    )
    relevance = fields.StrField(
        choices=ResultRelevance,
        default=ResultRelevance.MEDIUM,
        help_text="Result relevance",
    )

    # Source information
    source_id = fields.ObjectIdField(required=True, help_text="Source document ID")
    source_type = fields.StrField(required=True, help_text="Source document type")
    source_collection = fields.StrField(
        required=True, help_text="Source collection name"
    )

    # Result content
    title = fields.StrField(help_text="Result title")
    content = fields.StrField(help_text="Result content")
    summary = fields.StrField(help_text="Result summary")
    description = fields.StrField(help_text="Result description")

    # Scoring and ranking
    relevance_score = fields.FloatField(default=0.0, help_text="Relevance score")
    quality_score = fields.FloatField(default=0.0, help_text="Quality score")
    popularity_score = fields.FloatField(default=0.0, help_text="Popularity score")
    freshness_score = fields.FloatField(default=0.0, help_text="Freshness score")
    final_score = fields.FloatField(default=0.0, help_text="Final ranking score")
    position = fields.IntField(help_text="Result position in search results")

    # Content metadata
    content_metadata = fields.DictField(default=dict, help_text="Content metadata")
    tags = fields.ListField(fields.StrField(), default=list, help_text="Content tags")
    categories = fields.ListField(
        fields.StrField(), default=list, help_text="Content categories"
    )
    keywords = fields.ListField(
        fields.StrField(), default=list, help_text="Content keywords"
    )

    # Media and attachments
    media_urls = fields.ListField(
        fields.StrField(), default=list, help_text="Media URLs"
    )
    thumbnail_url = fields.StrField(help_text="Thumbnail URL")
    preview_url = fields.StrField(help_text="Preview URL")

    # User and author information
    author_id = fields.ObjectIdField(help_text="Content author ID")
    author_name = fields.StrField(help_text="Author name")
    author_avatar_url = fields.StrField(help_text="Author avatar URL")

    # Engagement metrics
    view_count = fields.IntField(default=0, help_text="View count")
    like_count = fields.IntField(default=0, help_text="Like count")
    share_count = fields.IntField(default=0, help_text="Share count")
    comment_count = fields.IntField(default=0, help_text="Comment count")
    engagement_score = fields.FloatField(default=0.0, help_text="Engagement score")

    # Timing information
    created_at = fields.DateTimeField(help_text="Content creation timestamp")
    updated_at = fields.DateTimeField(help_text="Content update timestamp")
    published_at = fields.DateTimeField(help_text="Content publication timestamp")
    indexed_at = fields.DateTimeField(
        default=get_current_utc_datetime(), help_text="Indexing timestamp"
    )

    # Geographic information
    location = fields.DictField(default=dict, help_text="Geographic location")
    country = fields.StrField(help_text="Country")
    region = fields.StrField(help_text="Region")
    city = fields.StrField(help_text="City")

    # Language and localization
    language = fields.StrField(default="en", help_text="Content language")
    locale = fields.StrField(default="en_US", help_text="Content locale")

    # Access and permissions
    visibility = fields.StrField(default="public", help_text="Content visibility")
    access_level = fields.StrField(default="public", help_text="Access level")
    permissions = fields.DictField(default=dict, help_text="Access permissions")

    # User interaction
    user_interactions = fields.DictField(
        default=dict, help_text="User interaction data"
    )
    is_liked_by_user = fields.BoolField(
        default=False, help_text="Whether user liked this result"
    )
    is_bookmarked_by_user = fields.BoolField(
        default=False, help_text="Whether user bookmarked this result"
    )
    is_shared_by_user = fields.BoolField(
        default=False, help_text="Whether user shared this result"
    )

    # Result analytics
    click_count = fields.IntField(default=0, help_text="Click count")
    impression_count = fields.IntField(default=0, help_text="Impression count")
    conversion_count = fields.IntField(default=0, help_text="Conversion count")
    analytics_data = fields.DictField(default=dict, help_text="Analytics data")

    # Related results
    related_results = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Related result IDs"
    )
    similar_results = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Similar result IDs"
    )

    # Moderation and quality
    moderation_status = fields.StrField(
        default="approved", help_text="Content moderation status"
    )
    quality_flags = fields.ListField(
        fields.StrField(), default=list, help_text="Quality flags"
    )
    is_verified = fields.BoolField(
        default=False, help_text="Whether content is verified"
    )
    is_featured = fields.BoolField(
        default=False, help_text="Whether result is featured"
    )

    class Meta:
        collection = "search_results"
        indexes = [
            "query_id",
            "result_type",
            "status",
            "relevance",
            "source_id",
            "source_type",
            "source_collection",
            "author_id",
            "created_at",
            "updated_at",
            "published_at",
            "indexed_at",
            "language",
            "country",
            "moderation_status",
            ("query_id", "position"),
            ("result_type", "status"),
            ("source_type", "source_id"),
            ("author_id", "created_at"),
            ("status", "relevance"),
            ("final_score", "position"),
        ]

    def set_relevance_score(self, score: float):
        """Set relevance score"""
        self.relevance_score = max(0.0, min(1.0, score))

    def set_quality_score(self, score: float):
        """Set quality score"""
        self.quality_score = max(0.0, min(1.0, score))

    def set_popularity_score(self, score: float):
        """Set popularity score"""
        self.popularity_score = max(0.0, min(1.0, score))

    def set_freshness_score(self, score: float):
        """Set freshness score"""
        self.freshness_score = max(0.0, min(1.0, score))

    def calculate_final_score(self, weights: dict[str, float] | None = None):
        """Calculate final ranking score"""
        if weights is None:
            weights = {
                'relevance': 0.4,
                'quality': 0.3,
                'popularity': 0.2,
                'freshness': 0.1,
            }

        self.final_score = (
            self.relevance_score * weights.get('relevance', 0.4)
            + self.quality_score * weights.get('quality', 0.3)
            + self.popularity_score * weights.get('popularity', 0.2)
            + self.freshness_score * weights.get('freshness', 0.1)
        )

    def set_position(self, position: int):
        """Set result position"""
        self.position = position

    def increment_view_count(self):
        """Increment view count"""
        self.view_count += 1

    def increment_like_count(self):
        """Increment like count"""
        self.like_count += 1

    def increment_share_count(self):
        """Increment share count"""
        self.share_count += 1

    def increment_comment_count(self):
        """Increment comment count"""
        self.comment_count += 1

    def update_engagement_score(self):
        """Update engagement score"""
        total_engagement = self.like_count + self.share_count + self.comment_count
        if self.view_count > 0:
            self.engagement_score = total_engagement / self.view_count
        else:
            self.engagement_score = total_engagement

    def increment_click_count(self):
        """Increment click count"""
        self.click_count += 1

    def increment_impression_count(self):
        """Increment impression count"""
        self.impression_count += 1

    def increment_conversion_count(self):
        """Increment conversion count"""
        self.conversion_count += 1

    def add_tag(self, tag: str):
        """Add content tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove content tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def add_category(self, category: str):
        """Add content category"""
        if category not in self.categories:
            self.categories.append(category)

    def remove_category(self, category: str):
        """Remove content category"""
        if category in self.categories:
            self.categories.remove(category)

    def add_keyword(self, keyword: str):
        """Add content keyword"""
        if keyword not in self.keywords:
            self.keywords.append(keyword)

    def remove_keyword(self, keyword: str):
        """Remove content keyword"""
        if keyword in self.keywords:
            self.keywords.remove(keyword)

    def add_media_url(self, url: str):
        """Add media URL"""
        if url not in self.media_urls:
            self.media_urls.append(url)

    def remove_media_url(self, url: str):
        """Remove media URL"""
        if url in self.media_urls:
            self.media_urls.remove(url)

    def set_content_metadata(self, key: str, value: Any):
        """Set content metadata"""
        if not self.content_metadata:
            self.content_metadata = {}
        self.content_metadata[key] = value

    def get_content_metadata(self, key: str, default: Any = None) -> Any:
        """Get content metadata"""
        return (
            self.content_metadata.get(key, default)
            if self.content_metadata
            else default
        )

    def set_user_interaction(self, user_id: ObjectId, action: str, value: Any):
        """Set user interaction data"""
        user_key = str(user_id)
        if user_key not in self.user_interactions:
            self.user_interactions[user_key] = {}
        self.user_interactions[user_key][action] = value

    def get_user_interaction(
        self, user_id: ObjectId, action: str, default: Any = None
    ) -> Any:
        """Get user interaction data"""
        user_key = str(user_id)
        if user_key in self.user_interactions:
            return self.user_interactions[user_key].get(action, default)
        return default

    def set_location(
        self,
        latitude: float,
        longitude: float,
        address: str | None = None,
        country: str | None = None,
        region: str | None = None,
        city: str | None = None,
    ):
        """Set geographic location"""
        self.location = {
            "latitude": latitude,
            "longitude": longitude,
            "address": address,
        }
        self.country = country
        self.region = region
        self.city = city

    def add_related_result(self, result_id: ObjectId):
        """Add related result"""
        if result_id not in self.related_results:
            self.related_results.append(result_id)

    def remove_related_result(self, result_id: ObjectId):
        """Remove related result"""
        if result_id in self.related_results:
            self.related_results.remove(result_id)

    def add_similar_result(self, result_id: ObjectId):
        """Add similar result"""
        if result_id not in self.similar_results:
            self.similar_results.append(result_id)

    def remove_similar_result(self, result_id: ObjectId):
        """Remove similar result"""
        if result_id in self.similar_results:
            self.similar_results.remove(result_id)

    def add_quality_flag(self, flag: str):
        """Add quality flag"""
        if flag not in self.quality_flags:
            self.quality_flags.append(flag)

    def remove_quality_flag(self, flag: str):
        """Remove quality flag"""
        if flag in self.quality_flags:
            self.quality_flags.remove(flag)

    def set_moderation_status(self, status: str):
        """Set moderation status"""
        self.moderation_status = status

    def verify_content(self):
        """Mark content as verified"""
        self.is_verified = True

    def unverify_content(self):
        """Unmark content as verified"""
        self.is_verified = False

    def feature_result(self):
        """Feature the result"""
        self.is_featured = True

    def unfeature_result(self):
        """Unfeature the result"""
        self.is_featured = False

    def hide_result(self):
        """Hide the result"""
        self.status = ResultStatus.HIDDEN

    def show_result(self):
        """Show the result"""
        self.status = ResultStatus.ACTIVE

    def archive_result(self):
        """Archive the result"""
        self.status = ResultStatus.ARCHIVED

    def delete_result(self):
        """Delete the result"""
        self.status = ResultStatus.DELETED

    def is_active(self) -> bool:
        """Check if result is active"""
        return self.status == ResultStatus.ACTIVE

    def is_hidden(self) -> bool:
        """Check if result is hidden"""
        return self.status == ResultStatus.HIDDEN

    def is_deleted(self) -> bool:
        """Check if result is deleted"""
        return self.status == ResultStatus.DELETED

    def is_archived(self) -> bool:
        """Check if result is archived"""
        return self.status == ResultStatus.ARCHIVED

    def is_moderated(self) -> bool:
        """Check if result is moderated"""
        return self.status == ResultStatus.MODERATED

    def is_flagged(self) -> bool:
        """Check if result is flagged"""
        return self.status == ResultStatus.FLAGGED

    def is_spam(self) -> bool:
        """Check if result is spam"""
        return self.status == ResultStatus.SPAM

    def get_age_days(self) -> int:
        """Get content age in days"""
        if self.created_at:
            return int(
                (get_current_utc_datetime() - self.created_at).total_seconds() / 86400
            )
        return 0

    def get_age_hours(self) -> int:
        """Get content age in hours"""
        if self.created_at:
            return int(
                (get_current_utc_datetime() - self.created_at).total_seconds() / 3600
            )
        return 0

    def get_click_through_rate(self) -> float:
        """Get click-through rate"""
        if self.impression_count == 0:
            return 0.0
        return (self.click_count / self.impression_count) * 100

    def get_conversion_rate(self) -> float:
        """Get conversion rate"""
        if self.click_count == 0:
            return 0.0
        return (self.conversion_count / self.click_count) * 100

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
                'analytics_data',
                'user_interactions',
                'quality_flags',
                'content_metadata',
                'permissions',
            ]
        )

        # Add computed fields
        data['is_active'] = self.is_active()
        data['is_hidden'] = self.is_hidden()
        data['is_deleted'] = self.is_deleted()
        data['is_archived'] = self.is_archived()
        data['is_moderated'] = self.is_moderated()
        data['is_flagged'] = self.is_flagged()
        data['is_spam'] = self.is_spam()
        data['age_days'] = self.get_age_days()
        data['age_hours'] = self.get_age_hours()
        data['click_through_rate'] = self.get_click_through_rate()
        data['conversion_rate'] = self.get_conversion_rate()

        return data
