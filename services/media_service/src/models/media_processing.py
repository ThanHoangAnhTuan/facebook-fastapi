from datetime import datetime
from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp, get_current_utc_datetime


class ProcessingJobType(str, Enum):
    """Processing job types"""

    IMAGE_RESIZE = "image_resize"
    IMAGE_OPTIMIZE = "image_optimize"
    IMAGE_THUMBNAIL = "image_thumbnail"
    VIDEO_TRANSCODE = "video_transcode"
    VIDEO_THUMBNAIL = "video_thumbnail"
    AUDIO_TRANSCODE = "audio_transcode"
    DOCUMENT_CONVERT = "document_convert"
    CONTENT_MODERATION = "content_moderation"
    FACE_DETECTION = "face_detection"
    OCR_EXTRACTION = "ocr_extraction"


class ProcessingJobStatus(str, Enum):
    """Processing job status"""

    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"


class ProcessingPriority(str, Enum):
    """Processing priority levels"""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class MediaProcessing(BaseDocument):
    """
    Media processing job model for tracking file processing tasks
    """

    # Job identification
    job_id = fields.StrField(
        required=True, unique=True, help_text="Unique job identifier"
    )
    job_type = fields.StrField(
        required=True, choices=ProcessingJobType, help_text="Type of processing job"
    )
    job_name = fields.StrField(help_text="Human-readable job name")

    # Media file reference
    media_file_id = fields.ObjectIdField(
        required=True, help_text="Media file being processed"
    )
    input_file_path = fields.StrField(required=True, help_text="Input file path")
    output_file_path = fields.StrField(help_text="Output file path")

    # Job configuration
    priority = fields.StrField(
        choices=ProcessingPriority,
        default=ProcessingPriority.NORMAL,
        help_text="Job priority",
    )
    status = fields.StrField(
        choices=ProcessingJobStatus,
        default=ProcessingJobStatus.PENDING,
        help_text="Job status",
    )

    # Processing parameters
    parameters = fields.DictField(
        default=dict, help_text="Processing parameters and options"
    )
    target_format = fields.StrField(help_text="Target output format")
    target_quality = fields.IntField(help_text="Target quality (1-100)")
    target_resolution = fields.StrField(help_text="Target resolution (e.g., 1920x1080)")

    # Progress tracking
    progress_percentage = fields.FloatField(
        default=0.0, help_text="Processing progress percentage"
    )
    current_step = fields.StrField(help_text="Current processing step")
    total_steps = fields.IntField(default=1, help_text="Total number of steps")
    completed_steps = fields.IntField(default=0, help_text="Number of completed steps")

    # Timing information
    started_at = fields.DateTimeField(help_text="Job start timestamp")
    completed_at = fields.DateTimeField(help_text="Job completion timestamp")
    estimated_duration = fields.IntField(help_text="Estimated duration in seconds")
    actual_duration = fields.IntField(help_text="Actual duration in seconds")

    # Worker information
    worker_id = fields.StrField(help_text="Worker node identifier")
    worker_type = fields.StrField(help_text="Worker type (cpu, gpu, etc.)")
    queue_name = fields.StrField(help_text="Processing queue name")

    # Error handling
    error_message = fields.StrField(help_text="Error message if job failed")
    error_code = fields.StrField(help_text="Error code if job failed")
    error_details = fields.DictField(
        default=dict, help_text="Detailed error information"
    )
    retry_count = fields.IntField(default=0, help_text="Number of retry attempts")
    max_retries = fields.IntField(default=3, help_text="Maximum retry attempts")

    # Results and outputs
    output_files = fields.ListField(
        fields.StrField(), default=list, help_text="Generated output files"
    )
    output_metadata = fields.DictField(
        default=dict, help_text="Output metadata and statistics"
    )
    processing_logs = fields.ListField(
        fields.StrField(), default=list, help_text="Processing log messages"
    )

    # Resource usage
    cpu_usage = fields.FloatField(help_text="CPU usage percentage")
    memory_usage = fields.IntField(help_text="Memory usage in MB")
    disk_usage = fields.IntField(help_text="Disk usage in MB")
    network_usage = fields.IntField(help_text="Network usage in MB")

    # Dependencies
    depends_on = fields.ListField(
        fields.StrField(), default=list, help_text="Job IDs this job depends on"
    )
    dependents = fields.ListField(
        fields.StrField(), default=list, help_text="Job IDs that depend on this job"
    )

    # Notifications
    notify_on_completion = fields.BoolField(
        default=True, help_text="Whether to notify on completion"
    )
    notify_on_failure = fields.BoolField(
        default=True, help_text="Whether to notify on failure"
    )
    notification_recipients = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Users to notify"
    )

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and performance data"
    )

    class Meta:
        collection = "media_processing_jobs"
        indexes = [
            "job_id",
            "media_file_id",
            "job_type",
            "status",
            "priority",
            "worker_id",
            "queue_name",
            "started_at",
            "completed_at",
            ("status", "priority"),
            ("job_type", "status"),
            ("media_file_id", "status"),
            ("worker_id", "status"),
            ("queue_name", "status"),
        ]

    def start_processing(self, worker_id: str, worker_type: str = "cpu"):
        """Start processing the job"""
        self.status = ProcessingJobStatus.PROCESSING
        self.started_at = get_current_utc_datetime()
        self.worker_id = worker_id
        self.worker_type = worker_type
        self.progress_percentage = 0.0
        self.completed_steps = 0

    def update_progress(self, percentage: float, current_step: str | None = None):
        """Update processing progress"""
        self.progress_percentage = min(100.0, max(0.0, percentage))
        if current_step:
            self.current_step = current_step

        # Calculate completed steps based on progress
        if self.total_steps > 0:
            self.completed_steps = int((percentage / 100.0) * self.total_steps)

    def complete_processing(
        self,
        output_files: list[str] | None = None,
        output_metadata: dict[str, Any] | None = None,
    ):
        """Mark job as completed"""
        self.status = ProcessingJobStatus.COMPLETED
        self.completed_at = get_current_utc_datetime()
        self.progress_percentage = 100.0
        self.completed_steps = self.total_steps

        if output_files:
            self.output_files = output_files
        if output_metadata:
            self.output_metadata = output_metadata

        # Calculate actual duration
        if self.started_at:
            duration = self.completed_at - self.started_at
            self.actual_duration = int(duration.total_seconds())

    def fail_processing(
        self,
        error_message: str,
        error_code: str | None = None,
        error_details: dict[str, Any] | None = None,
    ):
        """Mark job as failed"""
        self.status = ProcessingJobStatus.FAILED
        self.completed_at = get_current_utc_datetime()
        self.error_message = error_message
        self.error_code = error_code
        if error_details:
            self.error_details = error_details

    def cancel_processing(self, reason: str | None = None):
        """Cancel the processing job"""
        self.status = ProcessingJobStatus.CANCELLED
        self.completed_at = get_current_utc_datetime()
        if reason:
            self.error_message = reason

    def retry_processing(self):
        """Retry the processing job"""
        if self.retry_count < self.max_retries:
            self.retry_count += 1
            self.status = ProcessingJobStatus.RETRYING
            self.error_message = None
            self.error_code = None
            self.error_details = {}
            self.progress_percentage = 0.0
            self.completed_steps = 0
            self.started_at = None
            self.completed_at = None
            return True
        return False

    def add_log_message(self, message: str):
        """Add log message to processing logs"""
        timestamp = get_current_timestamp()
        self.processing_logs.append(f"[{timestamp}] {message}")

    def add_dependency(self, job_id: str):
        """Add job dependency"""
        if job_id not in self.depends_on:
            self.depends_on.append(job_id)

    def remove_dependency(self, job_id: str):
        """Remove job dependency"""
        if job_id in self.depends_on:
            self.depends_on.remove(job_id)

    def add_dependent(self, job_id: str):
        """Add dependent job"""
        if job_id not in self.dependents:
            self.dependents.append(job_id)

    def remove_dependent(self, job_id: str):
        """Remove dependent job"""
        if job_id in self.dependents:
            self.dependents.remove(job_id)

    def is_ready_to_process(self) -> bool:
        """Check if job is ready to process (dependencies met)"""
        return self.status == ProcessingJobStatus.PENDING and len(self.depends_on) == 0

    def is_completed(self) -> bool:
        """Check if job is completed"""
        return self.status == ProcessingJobStatus.COMPLETED

    def is_failed(self) -> bool:
        """Check if job failed"""
        return self.status == ProcessingJobStatus.FAILED

    def is_cancelled(self) -> bool:
        """Check if job is cancelled"""
        return self.status == ProcessingJobStatus.CANCELLED

    def is_processing(self) -> bool:
        """Check if job is currently processing"""
        return self.status == ProcessingJobStatus.PROCESSING

    def can_retry(self) -> bool:
        """Check if job can be retried"""
        return self.retry_count < self.max_retries and self.status in [
            ProcessingJobStatus.FAILED,
            ProcessingJobStatus.CANCELLED,
        ]

    def get_estimated_completion_time(self) -> datetime | None:
        """Get estimated completion time"""
        if self.started_at and self.estimated_duration:
            return self.started_at + datetime.timedelta(seconds=self.estimated_duration)
        return None

    def get_processing_duration(self) -> int | None:
        """Get actual processing duration in seconds"""
        if self.started_at and self.completed_at:
            duration = self.completed_at - self.started_at
            return int(duration.total_seconds())
        return None

    def get_efficiency_score(self) -> float | None:
        """Get processing efficiency score (0-1)"""
        if self.estimated_duration and self.actual_duration:
            return min(1.0, self.estimated_duration / self.actual_duration)
        return None

    def set_resource_usage(self, cpu: float, memory: int, disk: int, network: int):
        """Set resource usage statistics"""
        self.cpu_usage = cpu
        self.memory_usage = memory
        self.disk_usage = disk
        self.network_usage = network

    def add_notification_recipient(self, user_id: ObjectId):
        """Add notification recipient"""
        if user_id not in self.notification_recipients:
            self.notification_recipients.append(user_id)

    def remove_notification_recipient(self, user_id: ObjectId):
        """Remove notification recipient"""
        if user_id in self.notification_recipients:
            self.notification_recipients.remove(user_id)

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
                'error_details',
                'processing_logs',
                'analytics_data',
                'notification_recipients',
                'input_file_path',
                'output_file_path',
            ]
        )

        # Add computed fields
        data['processing_duration'] = self.get_processing_duration()
        data['efficiency_score'] = self.get_efficiency_score()
        data['estimated_completion_time'] = (
            self.get_estimated_completion_time().isoformat()
            if self.get_estimated_completion_time()
            else None
        )

        return data
