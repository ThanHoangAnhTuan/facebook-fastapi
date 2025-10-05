from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class AlgorithmType(str, Enum):
    """Algorithm types"""

    CHRONOLOGICAL = "chronological"
    RELEVANCE = "relevance"
    POPULARITY = "popularity"
    PERSONALIZED = "personalized"
    MACHINE_LEARNING = "machine_learning"
    HYBRID = "hybrid"
    CUSTOM = "custom"


class AlgorithmStatus(str, Enum):
    """Algorithm status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    TESTING = "testing"
    DEPRECATED = "deprecated"
    MAINTENANCE = "maintenance"


class AlgorithmCategory(str, Enum):
    """Algorithm categories"""

    CONTENT_RANKING = "content_ranking"
    RECOMMENDATION = "recommendation"
    FILTERING = "filtering"
    PERSONALIZATION = "personalization"
    TRENDING = "trending"
    DISCOVERY = "discovery"


class FeedAlgorithm(BaseDocument):
    """
    Feed algorithm model for managing feed ranking and recommendation algorithms
    """

    # Basic information
    name = fields.StrField(required=True, help_text="Algorithm name")
    description = fields.StrField(help_text="Algorithm description")
    algorithm_type = fields.StrField(
        required=True, choices=AlgorithmType, help_text="Type of algorithm"
    )
    category = fields.StrField(
        choices=AlgorithmCategory, help_text="Algorithm category"
    )
    status = fields.StrField(
        choices=AlgorithmStatus,
        default=AlgorithmStatus.ACTIVE,
        help_text="Algorithm status",
    )
    version = fields.StrField(default="1.0", help_text="Algorithm version")

    # Algorithm configuration
    config = fields.DictField(default=dict, help_text="Algorithm configuration")
    parameters = fields.DictField(default=dict, help_text="Algorithm parameters")
    weights = fields.DictField(default=dict, help_text="Feature weights")
    thresholds = fields.DictField(default=dict, help_text="Algorithm thresholds")

    # Feature configuration
    features = fields.ListField(
        fields.StrField(), default=list, help_text="Algorithm features"
    )
    feature_weights = fields.DictField(default=dict, help_text="Feature weights")
    feature_importance = fields.DictField(
        default=dict, help_text="Feature importance scores"
    )

    # Scoring configuration
    scoring_rules = fields.ListField(
        fields.DictField(), default=list, help_text="Scoring rules"
    )
    ranking_factors = fields.ListField(
        fields.StrField(), default=list, help_text="Ranking factors"
    )
    boost_factors = fields.DictField(default=dict, help_text="Boost factors")
    penalty_factors = fields.DictField(default=dict, help_text="Penalty factors")

    # Personalization settings
    personalization_enabled = fields.BoolField(
        default=True, help_text="Whether personalization is enabled"
    )
    user_profiles_enabled = fields.BoolField(
        default=True, help_text="Whether user profiles are used"
    )
    behavioral_tracking_enabled = fields.BoolField(
        default=True, help_text="Whether behavioral tracking is enabled"
    )
    interest_modeling_enabled = fields.BoolField(
        default=True, help_text="Whether interest modeling is enabled"
    )

    # Machine learning settings
    ml_model_id = fields.StrField(help_text="Machine learning model ID")
    ml_model_version = fields.StrField(help_text="Machine learning model version")
    training_data_source = fields.StrField(help_text="Training data source")
    model_parameters = fields.DictField(default=dict, help_text="ML model parameters")
    feature_engineering = fields.DictField(
        default=dict, help_text="Feature engineering config"
    )

    # Performance settings
    cache_enabled = fields.BoolField(
        default=True, help_text="Whether caching is enabled"
    )
    cache_ttl = fields.IntField(default=3600, help_text="Cache TTL in seconds")
    batch_processing_enabled = fields.BoolField(
        default=False, help_text="Whether batch processing is enabled"
    )
    real_time_processing = fields.BoolField(
        default=True, help_text="Whether real-time processing is enabled"
    )

    # Quality and safety
    quality_filters = fields.DictField(
        default=dict, help_text="Quality filtering rules"
    )
    safety_filters = fields.DictField(default=dict, help_text="Safety filtering rules")
    diversity_requirements = fields.DictField(
        default=dict, help_text="Diversity requirements"
    )
    fairness_constraints = fields.DictField(
        default=dict, help_text="Fairness constraints"
    )

    # A/B testing
    ab_test_enabled = fields.BoolField(
        default=False, help_text="Whether A/B testing is enabled"
    )
    ab_test_id = fields.StrField(help_text="A/B test ID")
    ab_test_variant = fields.StrField(help_text="A/B test variant")
    ab_test_traffic_percentage = fields.FloatField(
        default=0.0, help_text="Traffic percentage for A/B test"
    )

    # Performance metrics
    accuracy_score = fields.FloatField(help_text="Algorithm accuracy score")
    precision_score = fields.FloatField(help_text="Algorithm precision score")
    recall_score = fields.FloatField(help_text="Algorithm recall score")
    f1_score = fields.FloatField(help_text="Algorithm F1 score")
    engagement_lift = fields.FloatField(help_text="Engagement lift percentage")
    click_through_rate = fields.FloatField(help_text="Click-through rate")

    # Usage statistics
    total_requests = fields.IntField(default=0, help_text="Total algorithm requests")
    successful_requests = fields.IntField(default=0, help_text="Successful requests")
    failed_requests = fields.IntField(default=0, help_text="Failed requests")
    average_response_time = fields.FloatField(
        help_text="Average response time in seconds"
    )
    last_used_at = fields.DateTimeField(help_text="Last usage timestamp")

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "feed_algorithms"
        indexes = [
            "name",
            "algorithm_type",
            "category",
            "status",
            "version",
            "ml_model_id",
            "ab_test_id",
            "last_used_at",
            ("algorithm_type", "status"),
            ("category", "status"),
            ("status", "version"),
            ("ml_model_id", "version"),
        ]

    def activate(self):
        """Activate the algorithm"""
        self.status = AlgorithmStatus.ACTIVE

    def deactivate(self):
        """Deactivate the algorithm"""
        self.status = AlgorithmStatus.INACTIVE

    def set_testing(self):
        """Set algorithm to testing mode"""
        self.status = AlgorithmStatus.TESTING

    def deprecate(self):
        """Deprecate the algorithm"""
        self.status = AlgorithmStatus.DEPRECATED

    def set_maintenance(self):
        """Set algorithm to maintenance mode"""
        self.status = AlgorithmStatus.MAINTENANCE

    def add_feature(self, feature: str, weight: float = 1.0, importance: float = 1.0):
        """Add feature to algorithm"""
        if feature not in self.features:
            self.features.append(feature)
        self.feature_weights[feature] = weight
        self.feature_importance[feature] = importance

    def remove_feature(self, feature: str):
        """Remove feature from algorithm"""
        if feature in self.features:
            self.features.remove(feature)
        if feature in self.feature_weights:
            del self.feature_weights[feature]
        if feature in self.feature_importance:
            del self.feature_importance[feature]

    def set_feature_weight(self, feature: str, weight: float):
        """Set feature weight"""
        self.feature_weights[feature] = weight

    def get_feature_weight(self, feature: str, default: float = 1.0) -> float:
        """Get feature weight"""
        return self.feature_weights.get(feature, default)

    def set_feature_importance(self, feature: str, importance: float):
        """Set feature importance"""
        self.feature_importance[feature] = importance

    def get_feature_importance(self, feature: str, default: float = 1.0) -> float:
        """Get feature importance"""
        return self.feature_importance.get(feature, default)

    def add_scoring_rule(self, rule: dict[str, Any]):
        """Add scoring rule"""
        self.scoring_rules.append(rule)

    def remove_scoring_rule(self, rule_index: int):
        """Remove scoring rule"""
        if 0 <= rule_index < len(self.scoring_rules):
            del self.scoring_rules[rule_index]

    def add_ranking_factor(self, factor: str):
        """Add ranking factor"""
        if factor not in self.ranking_factors:
            self.ranking_factors.append(factor)

    def remove_ranking_factor(self, factor: str):
        """Remove ranking factor"""
        if factor in self.ranking_factors:
            self.ranking_factors.remove(factor)

    def set_boost_factor(self, factor: str, boost: float):
        """Set boost factor"""
        self.boost_factors[factor] = boost

    def get_boost_factor(self, factor: str, default: float = 1.0) -> float:
        """Get boost factor"""
        return self.boost_factors.get(factor, default)

    def set_penalty_factor(self, factor: str, penalty: float):
        """Set penalty factor"""
        self.penalty_factors[factor] = penalty

    def get_penalty_factor(self, factor: str, default: float = 1.0) -> float:
        """Get penalty factor"""
        return self.penalty_factors.get(factor, default)

    def set_config(self, key: str, value: Any):
        """Set algorithm configuration"""
        if not self.config:
            self.config = {}
        self.config[key] = value

    def get_config(self, key: str, default: Any = None) -> Any:
        """Get algorithm configuration"""
        return self.config.get(key, default) if self.config else default

    def set_parameter(self, key: str, value: Any):
        """Set algorithm parameter"""
        if not self.parameters:
            self.parameters = {}
        self.parameters[key] = value

    def get_parameter(self, key: str, default: Any = None) -> Any:
        """Get algorithm parameter"""
        return self.parameters.get(key, default) if self.parameters else default

    def set_threshold(self, key: str, value: float):
        """Set algorithm threshold"""
        if not self.thresholds:
            self.thresholds = {}
        self.thresholds[key] = value

    def get_threshold(self, key: str, default: float = 0.0) -> float:
        """Get algorithm threshold"""
        return self.thresholds.get(key, default) if self.thresholds else default

    def set_quality_filter(self, key: str, value: Any):
        """Set quality filter"""
        if not self.quality_filters:
            self.quality_filters = {}
        self.quality_filters[key] = value

    def get_quality_filter(self, key: str, default: Any = None) -> Any:
        """Get quality filter"""
        return (
            self.quality_filters.get(key, default) if self.quality_filters else default
        )

    def set_safety_filter(self, key: str, value: Any):
        """Set safety filter"""
        if not self.safety_filters:
            self.safety_filters = {}
        self.safety_filters[key] = value

    def get_safety_filter(self, key: str, default: Any = None) -> Any:
        """Get safety filter"""
        return self.safety_filters.get(key, default) if self.safety_filters else default

    def set_diversity_requirement(self, key: str, value: Any):
        """Set diversity requirement"""
        if not self.diversity_requirements:
            self.diversity_requirements = {}
        self.diversity_requirements[key] = value

    def get_diversity_requirement(self, key: str, default: Any = None) -> Any:
        """Get diversity requirement"""
        return (
            self.diversity_requirements.get(key, default)
            if self.diversity_requirements
            else default
        )

    def set_fairness_constraint(self, key: str, value: Any):
        """Set fairness constraint"""
        if not self.fairness_constraints:
            self.fairness_constraints = {}
        self.fairness_constraints[key] = value

    def get_fairness_constraint(self, key: str, default: Any = None) -> Any:
        """Get fairness constraint"""
        return (
            self.fairness_constraints.get(key, default)
            if self.fairness_constraints
            else default
        )

    def set_ml_model(
        self, model_id: str, version: str, parameters: dict[str, Any] | None = None
    ):
        """Set machine learning model"""
        self.ml_model_id = model_id
        self.ml_model_version = version
        if parameters:
            self.model_parameters = parameters

    def set_ab_test(self, test_id: str, variant: str, traffic_percentage: float):
        """Set A/B test configuration"""
        self.ab_test_enabled = True
        self.ab_test_id = test_id
        self.ab_test_variant = variant
        self.ab_test_traffic_percentage = traffic_percentage

    def disable_ab_test(self):
        """Disable A/B testing"""
        self.ab_test_enabled = False
        self.ab_test_id = None
        self.ab_test_variant = None
        self.ab_test_traffic_percentage = 0.0

    def increment_request_count(self, success: bool = True):
        """Increment request count"""
        self.total_requests += 1
        if success:
            self.successful_requests += 1
        else:
            self.failed_requests += 1
        self.last_used_at = get_current_utc_datetime()

    def update_response_time(self, response_time: float):
        """Update average response time"""
        if self.average_response_time is None:
            self.average_response_time = response_time
        else:
            # Simple moving average
            self.average_response_time = (
                self.average_response_time + response_time
            ) / 2

    def calculate_success_rate(self) -> float:
        """Calculate success rate"""
        if self.total_requests == 0:
            return 0.0
        return (self.successful_requests / self.total_requests) * 100

    def calculate_failure_rate(self) -> float:
        """Calculate failure rate"""
        if self.total_requests == 0:
            return 0.0
        return (self.failed_requests / self.total_requests) * 100

    def is_active(self) -> bool:
        """Check if algorithm is active"""
        return self.status == AlgorithmStatus.ACTIVE

    def is_testing(self) -> bool:
        """Check if algorithm is in testing mode"""
        return self.status == AlgorithmStatus.TESTING

    def is_deprecated(self) -> bool:
        """Check if algorithm is deprecated"""
        return self.status == AlgorithmStatus.DEPRECATED

    def is_in_maintenance(self) -> bool:
        """Check if algorithm is in maintenance mode"""
        return self.status == AlgorithmStatus.MAINTENANCE

    def is_ml_based(self) -> bool:
        """Check if algorithm is machine learning based"""
        return self.algorithm_type == AlgorithmType.MACHINE_LEARNING

    def is_personalized(self) -> bool:
        """Check if algorithm is personalized"""
        return self.personalization_enabled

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
                'model_parameters',
                'feature_engineering',
                'config',
                'parameters',
                'thresholds',
            ]
        )

        # Add computed fields
        data['is_active'] = self.is_active()
        data['is_testing'] = self.is_testing()
        data['is_deprecated'] = self.is_deprecated()
        data['is_in_maintenance'] = self.is_in_maintenance()
        data['is_ml_based'] = self.is_ml_based()
        data['is_personalized'] = self.is_personalized()
        data['success_rate'] = self.calculate_success_rate()
        data['failure_rate'] = self.calculate_failure_rate()

        return data
