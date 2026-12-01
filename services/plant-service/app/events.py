import redis
import json
import os

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

class EventBus:
    def __init__(self):
        self.redis_client = redis.from_url(REDIS_URL, decode_responses=True)
    
    def publish(self, channel: str, message: dict):
        self.redis_client.publish(channel, json.dumps(message))

event_bus = EventBus()