


import asyncio
import logging

from typing import Any, Callable, Optional
from aio_pika import ExchangeType, Message
import aio_pika
from aio_pika.abc import AbstractChannel, AbstractConnection, AbstractExchange, AbstractQueue

from apps.backend.app.core.config import settings

logger = logging.getLogger(__name__)
class RabbitMQManager:
    """
    Manages RabbitMQ connections and provides publish/consume functionality.
    
    Usage:
        rabbitmq = RabbitMQManager()
        await rabbitmq.connect()
        await rabbitmq.publish("queue_name", {"key": "value"})
        await rabbitmq.disconnect()
    """
    
    _instance: Optional["RabbitMQManager"] = None
    
    def __new__(cls) -> "RabbitMQManager":
        """Singleton pattern to ensure single connection pool."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self) -> None:
        if self._initialized:
            return
            
        self._connection: Optional[AbstractConnection] = None
        self._channel: Optional[AbstractChannel] = None
        self._exchange: Optional[AbstractExchange] = None
        self._queues: dict[str, AbstractQueue] = {}
        self._consumers: dict[str, Any] = {}
        self._url = settings.RABBITMQ_URL
        self._exchange_name = settings.RABBITMQ_EXCHANGE
        self._prefetch_count = settings.RABBITMQ_PREFETCH_COUNT
        self._initialized = True
        self._lock = asyncio.Lock()
    
    @property
    def is_connected(self) -> bool:
        """Check if connection is active."""
        return self._connection is not None and not self._connection.is_closed
    
    async def connect(self) -> None:
        """Establish connection to RabbitMQ."""
        async with self._lock:
            if self.is_connected:
                logger.debug("RabbitMQ already connected")
                return
            
            try:
                logger.info(f"Connecting to RabbitMQ at {self._url}...")
                self._connection = await aio_pika.connect_robust(
                    self._url,
                    timeout=10,
                )
                self._channel = await self._connection.channel()
                await self._channel.set_qos(prefetch_count=self._prefetch_count)
                
                # Declare exchange
                self._exchange = await self._channel.declare_exchange(
                    self._exchange_name,
                    ExchangeType.TOPIC,
                    durable=True,
                )
                
                logger.info("RabbitMQ connected successfully")
                
            except Exception as e:
                logger.error(f"Failed to connect to RabbitMQ: {e}")
                raise
    
    async def disconnect(self) -> None:
        """Close RabbitMQ connection gracefully."""
        async with self._lock:
            if self._channel and not self._channel.is_closed:
                await self._channel.close()
                
            if self._connection and not self._connection.is_closed:
                await self._connection.close()
                
            self._connection = None
            self._channel = None
            self._exchange = None
            self._queues.clear()
            logger.info("RabbitMQ disconnected")
    
    async def declare_queue(
        self, 
        queue_name: str, 
        routing_key: Optional[str] = None,
        durable: bool = True,
    ) -> AbstractQueue:
        """
        Declare a queue and bind it to the exchange.
        
        Args:
            queue_name: Name of the queue
            routing_key: Routing key for binding (defaults to queue_name)
            durable: Whether queue survives broker restart
            
        Returns:
            The declared queue
        """
        if not self.is_connected:
            await self.connect()
            
        if queue_name in self._queues:
            return self._queues[queue_name]
        
        queue = await self._channel.declare_queue(
            queue_name,
            durable=durable,
        )
        
        # Bind queue to exchange with routing key
        await queue.bind(
            self._exchange,
            routing_key=routing_key or queue_name,
        )
        
        self._queues[queue_name] = queue
        logger.debug(f"Declared queue: {queue_name}")
        return queue
    
    async def publish(
        self,
        routing_key: str,
        message: dict | str | bytes,
        priority: int = 0,
        expiration: Optional[int] = None,
    ) -> None:
        """
        Publish a message to the exchange.
        
        Args: 3
            routing_key: Routing key for message delivery
            message: Message body (dict will be JSON serialized)
            priority: Message priority (0-9)
            expiration: Message TTL in milliseconds
        """
        if not self.is_connected:
            await self.connect()
        
        # Serialize message
        if isinstance(message, dict):
            import json
            body = json.dumps(message).encode()
        elif isinstance(message, str):
            body = message.encode()
        else:
            body = message
        
        msg = Message(
            body=body,
            priority=priority,
            expiration=expiration,
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )
        
        await self._exchange.publish(msg, routing_key=routing_key)
        logger.debug(f"Published message to {routing_key}")
    
    async def consume(
        self,
        queue_name: str,
        callback: Callable,
        routing_key: Optional[str] = None,
    ) -> None:
        """
        Start consuming messages from a queue.
        
        Args:
            queue_name: Name of the queue to consume
            callback: Async function to handle messages
            routing_key: Routing key for binding (defaults to queue_name)
        """
        queue = await self.declare_queue(queue_name, routing_key)
        
        async def wrapper(message: aio_pika.IncomingMessage) -> None:
            async with message.process():
                try:
                    import json
                    body = message.body.decode()
                    try:
                        data = json.loads(body)
                    except json.JSONDecodeError:
                        data = body
                    
                    await callback(data)
                    
                except Exception as e:
                    logger.error(f"Error processing message: {e}")
                    # Message will be requeued on exception
                    raise
        
        consumer_tag = await queue.consume(wrapper)
        self._consumers[queue_name] = consumer_tag
        logger.info(f"Started consuming from queue: {queue_name}")
    
    async def stop_consuming(self, queue_name: str) -> None:
        """Stop consuming from a specific queue."""
        if queue_name in self._consumers and queue_name in self._queues:
            await self._queues[queue_name].cancel(self._consumers[queue_name])
            del self._consumers[queue_name]
            logger.info(f"Stopped consuming from queue: {queue_name}")


# Global instance
rabbitmq_manager = RabbitMQManager()


async def get_rabbitmq() -> RabbitMQManager:
    """Dependency injection for RabbitMQ manager."""
    if not rabbitmq_manager.is_connected:
        await rabbitmq_manager.connect()
    return rabbitmq_manager
