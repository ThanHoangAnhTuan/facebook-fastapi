from datetime import datetime
from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class InsightType(str, Enum):
    """Insight types"""

    TREND = "trend"
    ANOMALY = "anomaly"
    PATTERN = "pattern"
    CORRELATION = "correlation"
    PREDICTION = "prediction"
    RECOMMENDATION = "recommendation"
    ALERT = "alert"
    SUMMARY = "summary"


class InsightCategory(str, Enum):
    """Insight categories"""

    PERFORMANCE = "performance"
    BUSINESS = "business"
    USER = "user"
    SYSTEM = "system"
    SECURITY = "security"
    QUALITY = "quality"
    REVENUE = "revenue"
    ENGAGEMENT = "engagement"
    CONVERSION = "conversion"
    RETENTION = "retention"


class InsightStatus(str, Enum):
    """Insight status"""

    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"
    ARCHIVED = "archived"


class InsightPriority(str, Enum):
    """Insight priority"""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AnalyticsInsight(BaseDocument):
    """
    Analytics insight model for managing data insights and recommendations
    """

    # Basic information
    title = fields.StrField(required=True, help_text="Insight title")
    description = fields.StrField(required=True, help_text="Insight description")
    insight_type = fields.StrField(
        required=True, choices=InsightType, help_text="Type of insight"
    )
    category = fields.StrField(
        required=True, choices=InsightCategory, help_text="Insight category"
    )
    status = fields.StrField(
        choices=InsightStatus, default=InsightStatus.ACTIVE, help_text="Insight status"
    )
    priority = fields.StrField(
        choices=InsightPriority,
        default=InsightPriority.MEDIUM,
        help_text="Insight priority",
    )

    # Insight content
    content = fields.DictField(default=dict, help_text="Insight content")
    summary = fields.StrField(help_text="Insight summary")
    key_findings = fields.ListField(
        fields.StrField(), default=list, help_text="Key findings"
    )
    recommendations = fields.ListField(
        fields.StrField(), default=list, help_text="Recommendations"
    )

    # Data source information
    data_sources = fields.ListField(
        fields.StrField(), default=list, help_text="Data sources"
    )
    metrics = fields.ListField(
        fields.StrField(), default=list, help_text="Related metrics"
    )
    dimensions = fields.ListField(
        fields.StrField(), default=list, help_text="Related dimensions"
    )
    time_range = fields.DictField(default=dict, help_text="Time range for insight")

    # Insight analysis
    analysis_data = fields.DictField(default=dict, help_text="Analysis data")
    statistical_data = fields.DictField(
        default=dict, help_text="Statistical analysis data"
    )
    confidence_score = fields.FloatField(
        default=0.0, help_text="Confidence score (0-1)"
    )
    significance_score = fields.FloatField(
        default=0.0, help_text="Significance score (0-1)"
    )
    impact_score = fields.FloatField(default=0.0, help_text="Impact score (0-1)")

    # Insight metadata
    tags = fields.ListField(fields.StrField(), default=list, help_text="Insight tags")
    labels = fields.DictField(default=dict, help_text="Insight labels")
    attributes = fields.DictField(default=dict, help_text="Insight attributes")

    # Related entities
    related_insights = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Related insight IDs"
    )
    related_dashboards = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Related dashboard IDs"
    )
    related_reports = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Related report IDs"
    )
    related_metrics = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Related metric IDs"
    )

    # User interaction
    created_by = fields.ObjectIdField(help_text="User who created the insight")
    assigned_to = fields.ObjectIdField(help_text="User assigned to the insight")
    acknowledged_by = fields.ObjectIdField(
        help_text="User who acknowledged the insight"
    )
    resolved_by = fields.ObjectIdField(help_text="User who resolved the insight")

    # Insight lifecycle
    discovered_at = fields.DateTimeField(
        default=get_current_utc_datetime(), help_text="Discovery timestamp"
    )
    acknowledged_at = fields.DateTimeField(help_text="Acknowledgment timestamp")
    resolved_at = fields.DateTimeField(help_text="Resolution timestamp")
    expires_at = fields.DateTimeField(help_text="Expiration timestamp")

    # Insight tracking
    view_count = fields.IntField(default=0, help_text="View count")
    action_count = fields.IntField(default=0, help_text="Action count")
    feedback_count = fields.IntField(default=0, help_text="Feedback count")
    last_viewed_at = fields.DateTimeField(help_text="Last view timestamp")

    # Insight validation
    is_validated = fields.BoolField(
        default=False, help_text="Whether insight is validated"
    )
    validation_score = fields.FloatField(help_text="Validation score")
    validation_notes = fields.StrField(help_text="Validation notes")
    validated_by = fields.ObjectIdField(help_text="User who validated the insight")
    validated_at = fields.DateTimeField(help_text="Validation timestamp")

    # Insight automation
    is_auto_generated = fields.BoolField(
        default=False, help_text="Whether insight is auto-generated"
    )
    generation_method = fields.StrField(help_text="Generation method")
    generation_config = fields.DictField(
        default=dict, help_text="Generation configuration"
    )

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "analytics_insights"
        indexes = [
            "title",
            "insight_type",
            "category",
            "status",
            "priority",
            "created_by",
            "assigned_to",
            "acknowledged_by",
            "resolved_by",
            "discovered_at",
            "acknowledged_at",
            "resolved_at",
            "expires_at",
            "is_validated",
            "is_auto_generated",
            ("insight_type", "category"),
            ("category", "status"),
            ("status", "priority"),
            ("created_by", "discovered_at"),
            ("assigned_to", "status"),
            ("is_auto_generated", "discovered_at"),
        ]

    def add_key_finding(self, finding: str):
        """Add key finding"""
        if finding not in self.key_findings:
            self.key_findings.append(finding)

    def remove_key_finding(self, finding: str):
        """Remove key finding"""
        if finding in self.key_findings:
            self.key_findings.remove(finding)

    def add_recommendation(self, recommendation: str):
        """Add recommendation"""
        if recommendation not in self.recommendations:
            self.recommendations.append(recommendation)

    def remove_recommendation(self, recommendation: str):
        """Remove recommendation"""
        if recommendation in self.recommendations:
            self.recommendations.remove(recommendation)

    def add_data_source(self, source: str):
        """Add data source"""
        if source not in self.data_sources:
            self.data_sources.append(source)

    def remove_data_source(self, source: str):
        """Remove data source"""
        if source in self.data_sources:
            self.data_sources.remove(source)

    def add_metric(self, metric: str):
        """Add metric"""
        if metric not in self.metrics:
            self.metrics.append(metric)

    def remove_metric(self, metric: str):
        """Remove metric"""
        if metric in self.metrics:
            self.metrics.remove(metric)

    def add_dimension(self, dimension: str):
        """Add dimension"""
        if dimension not in self.dimensions:
            self.dimensions.append(dimension)

    def remove_dimension(self, dimension: str):
        """Remove dimension"""
        if dimension in self.dimensions:
            self.dimensions.remove(dimension)

    def set_time_range(self, start_time: datetime, end_time: datetime):
        """Set time range"""
        self.time_range = {"start_time": start_time, "end_time": end_time}

    def get_time_range(self) -> dict[str, datetime]:
        """Get time range"""
        return self.time_range if self.time_range else {}

    def set_analysis_data(self, key: str, value: Any):
        """Set analysis data"""
        if not self.analysis_data:
            self.analysis_data = {}
        self.analysis_data[key] = value

    def get_analysis_data(self, key: str, default: Any = None) -> Any:
        """Get analysis data"""
        return self.analysis_data.get(key, default) if self.analysis_data else default

    def set_statistical_data(self, key: str, value: Any):
        """Set statistical data"""
        if not self.statistical_data:
            self.statistical_data = {}
        self.statistical_data[key] = value

    def get_statistical_data(self, key: str, default: Any = None) -> Any:
        """Get statistical data"""
        return (
            self.statistical_data.get(key, default)
            if self.statistical_data
            else default
        )

    def set_confidence_score(self, score: float):
        """Set confidence score"""
        self.confidence_score = max(0.0, min(1.0, score))

    def set_significance_score(self, score: float):
        """Set significance score"""
        self.significance_score = max(0.0, min(1.0, score))

    def set_impact_score(self, score: float):
        """Set impact score"""
        self.impact_score = max(0.0, min(1.0, score))

    def calculate_overall_score(self) -> float:
        """Calculate overall insight score"""
        # Weighted combination of confidence, significance, and impact
        weights = {'confidence': 0.4, 'significance': 0.3, 'impact': 0.3}

        return (
            self.confidence_score * weights['confidence']
            + self.significance_score * weights['significance']
            + self.impact_score * weights['impact']
        )

    def add_tag(self, tag: str):
        """Add insight tag"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str):
        """Remove insight tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def set_label(self, key: str, value: Any):
        """Set insight label"""
        if not self.labels:
            self.labels = {}
        self.labels[key] = value

    def get_label(self, key: str, default: Any = None) -> Any:
        """Get insight label"""
        return self.labels.get(key, default) if self.labels else default

    def set_attribute(self, key: str, value: Any):
        """Set insight attribute"""
        if not self.attributes:
            self.attributes = {}
        self.attributes[key] = value

    def get_attribute(self, key: str, default: Any = None) -> Any:
        """Get insight attribute"""
        return self.attributes.get(key, default) if self.attributes else default

    def add_related_insight(self, insight_id: ObjectId):
        """Add related insight"""
        if insight_id not in self.related_insights:
            self.related_insights.append(insight_id)

    def remove_related_insight(self, insight_id: ObjectId):
        """Remove related insight"""
        if insight_id in self.related_insights:
            self.related_insights.remove(insight_id)

    def add_related_dashboard(self, dashboard_id: ObjectId):
        """Add related dashboard"""
        if dashboard_id not in self.related_dashboards:
            self.related_dashboards.append(dashboard_id)

    def remove_related_dashboard(self, dashboard_id: ObjectId):
        """Remove related dashboard"""
        if dashboard_id in self.related_dashboards:
            self.related_dashboards.remove(dashboard_id)

    def add_related_report(self, report_id: ObjectId):
        """Add related report"""
        if report_id not in self.related_reports:
            self.related_reports.append(report_id)

    def remove_related_report(self, report_id: ObjectId):
        """Remove related report"""
        if report_id in self.related_reports:
            self.related_reports.remove(report_id)

    def add_related_metric(self, metric_id: ObjectId):
        """Add related metric"""
        if metric_id not in self.related_metrics:
            self.related_metrics.append(metric_id)

    def remove_related_metric(self, metric_id: ObjectId):
        """Remove related metric"""
        if metric_id in self.related_metrics:
            self.related_metrics.remove(metric_id)

    def assign_to_user(self, user_id: ObjectId):
        """Assign insight to user"""
        self.assigned_to = user_id

    def acknowledge(self, user_id: ObjectId):
        """Acknowledge insight"""
        self.status = InsightStatus.ACKNOWLEDGED
        self.acknowledged_by = user_id
        self.acknowledged_at = get_current_utc_datetime()

    def resolve(self, user_id: ObjectId):
        """Resolve insight"""
        self.status = InsightStatus.RESOLVED
        self.resolved_by = user_id
        self.resolved_at = get_current_utc_datetime()

    def dismiss(self):
        """Dismiss insight"""
        self.status = InsightStatus.DISMISSED

    def archive(self):
        """Archive insight"""
        self.status = InsightStatus.ARCHIVED

    def validate(self, user_id: ObjectId, score: float, notes: str | None = None):
        """Validate insight"""
        self.is_validated = True
        self.validation_score = score
        self.validation_notes = notes
        self.validated_by = user_id
        self.validated_at = get_current_utc_datetime()

    def increment_view_count(self):
        """Increment view count"""
        self.view_count += 1
        self.last_viewed_at = get_current_utc_datetime()

    def increment_action_count(self):
        """Increment action count"""
        self.action_count += 1

    def increment_feedback_count(self):
        """Increment feedback count"""
        self.feedback_count += 1

    def is_active(self) -> bool:
        """Check if insight is active"""
        return self.status == InsightStatus.ACTIVE

    def is_acknowledged(self) -> bool:
        """Check if insight is acknowledged"""
        return self.status == InsightStatus.ACKNOWLEDGED

    def is_resolved(self) -> bool:
        """Check if insight is resolved"""
        return self.status == InsightStatus.RESOLVED

    def is_dismissed(self) -> bool:
        """Check if insight is dismissed"""
        return self.status == InsightStatus.DISMISSED

    def is_archived(self) -> bool:
        """Check if insight is archived"""
        return self.status == InsightStatus.ARCHIVED

    def is_expired(self) -> bool:
        """Check if insight has expired"""
        if not self.expires_at:
            return False
        return get_current_utc_datetime() > self.expires_at

    def is_high_priority(self) -> bool:
        """Check if insight is high priority"""
        return self.priority in [InsightPriority.HIGH, InsightPriority.CRITICAL]

    def is_critical(self) -> bool:
        """Check if insight is critical"""
        return self.priority == InsightPriority.CRITICAL

    def is_trend_insight(self) -> bool:
        """Check if insight is trend type"""
        return self.insight_type == InsightType.TREND

    def is_anomaly_insight(self) -> bool:
        """Check if insight is anomaly type"""
        return self.insight_type == InsightType.ANOMALY

    def is_pattern_insight(self) -> bool:
        """Check if insight is pattern type"""
        return self.insight_type == InsightType.PATTERN

    def is_correlation_insight(self) -> bool:
        """Check if insight is correlation type"""
        return self.insight_type == InsightType.CORRELATION

    def is_prediction_insight(self) -> bool:
        """Check if insight is prediction type"""
        return self.insight_type == InsightType.PREDICTION

    def is_recommendation_insight(self) -> bool:
        """Check if insight is recommendation type"""
        return self.insight_type == InsightType.RECOMMENDATION

    def is_alert_insight(self) -> bool:
        """Check if insight is alert type"""
        return self.insight_type == InsightType.ALERT

    def is_summary_insight(self) -> bool:
        """Check if insight is summary type"""
        return self.insight_type == InsightType.SUMMARY

    def get_age_days(self) -> int:
        """Get insight age in days"""
        return int(
            (get_current_utc_datetime() - self.discovered_at).total_seconds() / 86400
        )

    def get_age_hours(self) -> int:
        """Get insight age in hours"""
        return int(
            (get_current_utc_datetime() - self.discovered_at).total_seconds() / 3600
        )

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
                'analysis_data',
                'statistical_data',
                'generation_config',
            ]
        )

        # Add computed fields
        data['is_active'] = self.is_active()
        data['is_acknowledged'] = self.is_acknowledged()
        data['is_resolved'] = self.is_resolved()
        data['is_dismissed'] = self.is_dismissed()
        data['is_archived'] = self.is_archived()
        data['is_expired'] = self.is_expired()
        data['is_high_priority'] = self.is_high_priority()
        data['is_critical'] = self.is_critical()
        data['is_trend_insight'] = self.is_trend_insight()
        data['is_anomaly_insight'] = self.is_anomaly_insight()
        data['is_pattern_insight'] = self.is_pattern_insight()
        data['is_correlation_insight'] = self.is_correlation_insight()
        data['is_prediction_insight'] = self.is_prediction_insight()
        data['is_recommendation_insight'] = self.is_recommendation_insight()
        data['is_alert_insight'] = self.is_alert_insight()
        data['is_summary_insight'] = self.is_summary_insight()
        data['age_days'] = self.get_age_days()
        data['age_hours'] = self.get_age_hours()
        data['overall_score'] = self.calculate_overall_score()

        return data
