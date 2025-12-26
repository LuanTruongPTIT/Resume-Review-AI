"""
Docstring for apps.backend.app.queues.publisher
"""
import logging
from ..core.rabbitmq import rabbitmq_manager

logger = logging.getLogger(__name__)
class BasePublisher:
    """Base class for message publishers."""
    async def publish(cls, message: dict, priority: int = 0) -> None:
        """Publish a message to the queue."""
        await rabbitmq_manager.publish(
            routing_key=cls.queue_name,
            message=message,
            priority=priority,
        )
        logger.info(f"Published message to {cls.queue_name}: {message.get('type', 'unknown')}")

class OTPPublisher(BasePublisher):
    """Publisher for OTP email tasks."""
    queue_name = "email.otp"
