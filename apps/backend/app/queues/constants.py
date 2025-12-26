"""
Queue Constants

Defines all queue names and routing keys used in the application.
"""

# Email related queues
EMAIL_QUEUE = "email.send"
EMAIL_OTP_QUEUE = "email.otp"

# Resume processing queues
RESUME_ANALYSIS_QUEUE = "resume.analysis"
RESUME_IMPROVEMENT_QUEUE = "resume.improvement"

# Notification queues
NOTIFICATION_QUEUE = "notification.send"

# All queues for initialization
ALL_QUEUES = [
    EMAIL_QUEUE,
    EMAIL_OTP_QUEUE,
    RESUME_ANALYSIS_QUEUE,
    RESUME_IMPROVEMENT_QUEUE,
    NOTIFICATION_QUEUE,
]
