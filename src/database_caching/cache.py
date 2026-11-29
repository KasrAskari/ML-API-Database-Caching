import redis
from redis.exceptions import RedisError

from database_caching.config import REDIS_URL, CACHE_TTL


redis_client = redis.Redis.from_url(
    REDIS_URL,
    decode_responses=True)


def check_redis_connection() -> bool:
    """Check whether the Redis connection is available."""
    try:
        return redis_client.ping()

    except RedisError:
        return False


def set_cache(
    key: str,
    value: str,
    ttl: int = CACHE_TTL) -> bool:
    
    """Store a value in Redis with an expiration time."""
    try:
        return bool(redis_client.set(key, value, ex=ttl))

    except RedisError:
        return False


def get_cache(key: str) -> str | None:
    """Retrieve a value from Redis."""
    try:
        return redis_client.get(key)

    except RedisError:
        return None


def delete_cache(key: str) -> bool:
    """Delete a value from Redis."""
    try:
        return bool(redis_client.delete(key))

    except RedisError:
        return False


def close_redis_connection() -> None:
    """Close the Redis connection."""
    redis_client.close()