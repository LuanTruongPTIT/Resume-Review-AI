"""
Message Consumers

Provides consumer classes for processing different message types.
"""
from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any, Callable

from ..core.rabbitmq import rabbitmq_manager
from .constants import EMAIL_QUEUE, EMAIL_OTP_QUEUE, RESUME_ANALYSIS_QUEUE

logger = logging.getLogger(__name__)


class BaseConsumer(ABC):
    """Base class for message consumers."""
    
    queue_name: str = ""
    
    @classmethod
    @abstractmethod
    async def process(cls, message: dict) -> None:
        """Process a message from the queue."""
        pass
    
    @classmethod
    async def start(cls) -> None:
        """Start consuming messages from the queue."""
        logger.info(f"Starting consumer for {cls.queue_name}")
        await rabbitmq_manager.consume(
            queue_name=cls.queue_name,
            callback=cls.process,
        )
    
    @classmethod
    async def stop(cls) -> None:
        """Stop consuming messages."""
        await rabbitmq_manager.stop_consuming(cls.queue_name)


class EmailConsumer(BaseConsumer):
    """Consumer for email sending tasks."""
    
    queue_name = EMAIL_QUEUE
    
    @classmethod
    async def process(cls, message: dict) -> None:
        """
        Process an email sending task.
        
        Args:
            message: Message containing email details
        """
        logger.info(f"Processing email task: {message}")
        
        msg_type = message.get("type")
        if msg_type != "send_email":
            logger.warning(f"Unknown email message type: {msg_type}")
            return
        
        to = message.get("to")
        subject = message.get("subject")
        body = message.get("body")
        html = message.get("html")
        
        # TODO: Implement actual email sending using SMTP or email service
        # Example: await email_service.send(to, subject, body, html)
        
        logger.info(f"Email sent to {to}: {subject}")


class OTPConsumer(BaseConsumer):
    """Consumer for OTP email tasks."""
    
    queue_name = EMAIL_OTP_QUEUE
    
    @classmethod
    async def process(cls, message: dict) -> None:
        """
        Process an OTP email task.
        
        Args:
            message: Message containing OTP details
        """
        logger.info(f"Processing OTP task: {message}")
        
        msg_type = message.get("type")
        if msg_type != "send_otp":
            logger.warning(f"Unknown OTP message type: {msg_type}")
            return
        
        email = message.get("email")
        otp_code = message.get("otp_code")
        user_name = message.get("user_name", "User")
        expires_in = message.get("expires_in_minutes", 10)
        
        # Build OTP email content
        subject = f"Your verification code: {otp_code}"
        body = f"""
Hello {user_name},

Your verification code is: {otp_code}

This code will expire in {expires_in} minutes.

If you didn't request this code, please ignore this email.

Best regards,
ResumeAI Team
"""
        
        html = f"""
<html>
<body style="font-family: Arial, sans-serif; padding: 20px;">
    <h2>Email Verification</h2>
    <p>Hello {user_name},</p>
    <p>Your verification code is:</p>
    <div style="background: #f0f0f0; padding: 15px 25px; font-size: 24px; font-weight: bold; letter-spacing: 5px; text-align: center; margin: 20px 0;">
        {otp_code}
    </div>
    <p>This code will expire in <strong>{expires_in} minutes</strong>.</p>
    <p style="color: #666; font-size: 12px;">
        If you didn't request this code, please ignore this email.
    </p>
    <br>
    <p>Best regards,<br>ResumeAI Team</p>
</body>
</html>
"""
        
        # TODO: Implement actual email sending
        # await email_service.send(email, subject, body, html)
        
        logger.info(f"OTP email sent to {email}")


class ResumeAnalysisConsumer(BaseConsumer):
    """Consumer for resume analysis tasks."""
    
    queue_name = RESUME_ANALYSIS_QUEUE
    
    @classmethod
    async def process(cls, message: dict) -> None:
        """
        Process a resume analysis task.
        
        Args:
            message: Message containing resume details
        """
        logger.info(f"Processing resume analysis task: {message}")
        
        msg_type = message.get("type")
        if msg_type != "analyze_resume":
            logger.warning(f"Unknown resume message type: {msg_type}")
            return
        
        resume_id = message.get("resume_id")
        user_id = message.get("user_id")
        file_path = message.get("file_path")
        job_description = message.get("job_description")
        
        # TODO: Implement actual resume analysis
        # 1. Load resume file
        # 2. Run AI analysis
        # 3. Save results to database
        
        logger.info(f"Resume {resume_id} analyzed for user {user_id}")


# Registry of all consumers for easy startup
ALL_CONSUMERS = [
    EmailConsumer,
    OTPConsumer,
    ResumeAnalysisConsumer,
]


async def start_all_consumers() -> None:
    """Start all message consumers."""
    for consumer in ALL_CONSUMERS:
        await consumer.start()
    logger.info(f"Started {len(ALL_CONSUMERS)} consumers")


async def stop_all_consumers() -> None:
    """Stop all message consumers."""
    for consumer in ALL_CONSUMERS:
        await consumer.stop()
    logger.info("Stopped all consumers")
