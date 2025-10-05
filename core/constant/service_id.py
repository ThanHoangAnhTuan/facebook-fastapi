from enum import Enum


class ServiceIdentity(Enum):
    """Unique two-digit identifiers for each microservice in the system."""

    API_GATEWAY = "00"
    AUTH_SERVICE = "01"
    USER_SERVICE = "02"
    POST_SERVICE = "03"
    COMMENT_SERVICE = "04"
    REACTION_SERVICE = "05"
    FRIEND_SERVICE = "06"
    CHAT_SERVICE = "07"
    MEDIA_SERVICE = "08"
    NOTIFICATION_SERVICE = "09"
    FEED_SERVICE = "10"
    SEARCH_SERVICE = "11"
