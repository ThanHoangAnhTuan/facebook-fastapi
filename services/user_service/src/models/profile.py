"""
User profile model for extended user information
"""

from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class UserProfile(BaseDocument):
    """
    Extended user profile information
    """

    user_id = fields.ObjectIdField(required=True, unique=True)

    # Location information
    location = fields.StrField(allow_none=True)
    city = fields.StrField(allow_none=True)
    country = fields.StrField(allow_none=True)
    timezone = fields.StrField(default="UTC")

    # Professional information
    website = fields.StrField(allow_none=True)
    work_place = fields.StrField(allow_none=True)
    job_title = fields.StrField(allow_none=True)
    company = fields.StrField(allow_none=True)

    # Education (format: [{"school": "University Name", "degree": "Bachelor's", "field": "Computer Science", "year": 2020}])
    education = fields.ListField(fields.DictField(), default=list)

    # Personal information
    interests = fields.ListField(fields.StrField(), default=list)
    languages = fields.ListField(fields.StrField(), default=list)
    relationship_status = fields.StrField(allow_none=True)
    political_views = fields.StrField(allow_none=True)
    religious_views = fields.StrField(allow_none=True)

    # Contact preferences
    contact_email = fields.StrField(allow_none=True)
    contact_phone = fields.StrField(allow_none=True)

    # Social links (format: {"facebook": "url", "twitter": "url", "instagram": "url", "linkedin": "url"})
    social_links = fields.DictField(default=dict)

    # Additional information
    about_me = fields.StrField(max_length=2000, allow_none=True)
    favorite_quotes = fields.ListField(fields.StrField(), default=list)
    favorite_books = fields.ListField(fields.StrField(), default=list)
    favorite_movies = fields.ListField(fields.StrField(), default=list)
    favorite_music = fields.ListField(fields.StrField(), default=list)

    # Profile completion
    profile_completion_percentage = fields.IntField(default=0)
    last_profile_update = fields.DateTimeField(allow_none=True)

    class Meta:
        collection_name = "user_profiles"
        indexes = ["user_id", "location", "country", "work_place", "company"]

    def add_education(
        self,
        school: str,
        degree: str,
        field: str,
        year: int,
        description: str | None = None,
    ):
        """Add education entry"""
        education_entry = {
            "school": school,
            "degree": degree,
            "field": field,
            "year": year,
            "description": description,
        }
        self.education.append(education_entry)
        self._update_completion_percentage()

    def remove_education(self, index: int):
        """Remove education entry by index"""
        if 0 <= index < len(self.education):
            self.education.pop(index)
            self._update_completion_percentage()

    def add_interest(self, interest: str):
        """Add interest"""
        if interest not in self.interests:
            self.interests.append(interest)
            self._update_completion_percentage()

    def remove_interest(self, interest: str):
        """Remove interest"""
        if interest in self.interests:
            self.interests.remove(interest)
            self._update_completion_percentage()

    def add_language(self, language: str):
        """Add language"""
        if language not in self.languages:
            self.languages.append(language)

    def remove_language(self, language: str):
        """Remove language"""
        if language in self.languages:
            self.languages.remove(language)

    def add_social_link(self, platform: str, url: str):
        """Add social media link"""
        self.social_links[platform] = url
        self._update_completion_percentage()

    def remove_social_link(self, platform: str):
        """Remove social media link"""
        if platform in self.social_links:
            del self.social_links[platform]
            self._update_completion_percentage()

    def add_favorite(self, category: str, item: str):
        """Add favorite item to category"""
        if category == "quotes" and item not in self.favorite_quotes:
            self.favorite_quotes.append(item)
        elif category == "books" and item not in self.favorite_books:
            self.favorite_books.append(item)
        elif category == "movies" and item not in self.favorite_movies:
            self.favorite_movies.append(item)
        elif category == "music" and item not in self.favorite_music:
            self.favorite_music.append(item)

    def remove_favorite(self, category: str, item: str):
        """Remove favorite item from category"""
        if category == "quotes" and item in self.favorite_quotes:
            self.favorite_quotes.remove(item)
        elif category == "books" and item in self.favorite_books:
            self.favorite_books.remove(item)
        elif category == "movies" and item in self.favorite_movies:
            self.favorite_movies.remove(item)
        elif category == "music" and item in self.favorite_music:
            self.favorite_music.remove(item)

    def _update_completion_percentage(self):
        """Calculate and update profile completion percentage"""
        fields = [
            self.location,
            self.website,
            self.work_place,
            self.education,
            self.interests,
            self.languages,
            self.relationship_status,
            self.about_me,
            self.social_links,
            self.favorite_quotes,
            self.favorite_books,
            self.favorite_movies,
            self.favorite_music,
            self.contact_email or self.contact_phone,
            self.political_views or self.religious_views,
        ]
        completed_fields = sum(1 for field in fields if field)
        self.profile_completion_percentage = int((completed_fields / len(fields)) * 100)

    async def save(self, *args, **kwargs):
        """Override save to update completion percentage and timestamp"""
        self._update_completion_percentage()
        self.last_profile_update = get_current_utc_datetime()
        return await super().save(*args, **kwargs)

    def to_dict(self) -> dict[str, Any]:
        """Convert profile to dictionary"""
        return {
            'user_id': str(self.user_id),
            'location': self.location,
            'city': self.city,
            'country': self.country,
            'timezone': self.timezone,
            'website': self.website,
            'work_place': self.work_place,
            'job_title': self.job_title,
            'company': self.company,
            'education': self.education,
            'interests': self.interests,
            'languages': self.languages,
            'relationship_status': self.relationship_status,
            'political_views': self.political_views,
            'religious_views': self.religious_views,
            'contact_email': self.contact_email,
            'contact_phone': self.contact_phone,
            'social_links': self.social_links,
            'about_me': self.about_me,
            'favorite_quotes': self.favorite_quotes,
            'favorite_books': self.favorite_books,
            'favorite_movies': self.favorite_movies,
            'favorite_music': self.favorite_music,
            'profile_completion_percentage': self.profile_completion_percentage,
            'last_profile_update': (
                self.last_profile_update.isoformat()
                if self.last_profile_update
                else None
            ),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
