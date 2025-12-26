"""
Queues Module

Provides RabbitMQ queue infrastructure for async message processing.
"""
from .constants import (
    EMAIL_QUEUE,
    EMAIL_OTP_QUEUE,
    RESUME_ANALYSIS_QUEUE,
    RESUME_IMPROVEMENT_QUEUE,
    NOTIFICATION_QUEUE,
    ALL_QUEUES,
)
from .publisher import (
    EmailPublisher,
    OTPPublisher,
    ResumeAnalysisPublisher,
)
from .consumer import (
    EmailConsumer,
    OTPConsumer,
    ResumeAnalysisConsumer,
    ALL_CONSUMERS,
    start_all_consumers,
    stop_all_consumers,
)

__all__ = [
    # Constants
    "EMAIL_QUEUE",
    "EMAIL_OTP_QUEUE",
    "RESUME_ANALYSIS_QUEUE",
    "RESUME_IMPROVEMENT_QUEUE",
    "NOTIFICATION_QUEUE",
    "ALL_QUEUES",
    # Publishers
    "EmailPublisher",
    "OTPPublisher",
    "ResumeAnalysisPublisher",
    # Consumers
    "EmailConsumer",
    "OTPConsumer",
    "ResumeAnalysisConsumer",
    "ALL_CONSUMERS",
    "start_all_consumers",
    "stop_all_consumers",
]
