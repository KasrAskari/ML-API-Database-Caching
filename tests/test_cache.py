from unittest.mock import MagicMock

import pytest
from redis.exceptions import RedisError

import database_caching.cache as cache


def test_check_redis_connection_success(monkeypatch):
    mock_client = MagicMock()
    mock_client.ping.return_value = True

    monkeypatch.setattr(cache, "redis_client", mock_client)

    assert cache.check_redis_connection() is True


def test_check_redis_connection_failure(monkeypatch):
    mock_client = MagicMock()
    mock_client.ping.side_effect = RedisError("Connection failed")

    monkeypatch.setattr(cache, "redis_client", mock_client)

    assert cache.check_redis_connection() is False


def test_set_cache_success(monkeypatch):
    mock_client = MagicMock()
    mock_client.set.return_value = True

    monkeypatch.setattr(cache, "redis_client", mock_client)

    result = cache.set_cache("test:key", "Hello Redis")

    assert result is True
    mock_client.set.assert_called_once_with(
        "test:key",
        "Hello Redis",
        ex=cache.CACHE_TTL)


def test_set_cache_failure(monkeypatch):
    mock_client = MagicMock()
    mock_client.set.side_effect = RedisError("Write failed")

    monkeypatch.setattr(cache, "redis_client", mock_client)

    assert cache.set_cache("test:key", "Hello Redis") is False


def test_set_cache_custom_ttl(monkeypatch):
    mock_client = MagicMock()
    mock_client.set.return_value = True

    monkeypatch.setattr(cache, "redis_client", mock_client)

    cache.set_cache("test:ttl", "temporary data", ttl=10)

    mock_client.set.assert_called_once_with(
        "test:ttl",
        "temporary data",
        ex=10)


def test_get_cache_success(monkeypatch):
    mock_client = MagicMock()
    mock_client.get.return_value = "Hello Redis"

    monkeypatch.setattr(cache, "redis_client", mock_client)

    assert cache.get_cache("test:key") == "Hello Redis"


def test_get_cache_failure(monkeypatch):
    mock_client = MagicMock()
    mock_client.get.side_effect = RedisError("Read failed")

    monkeypatch.setattr(cache, "redis_client", mock_client)

    assert cache.get_cache("test:key") is None


def test_delete_cache_success(monkeypatch):
    mock_client = MagicMock()
    mock_client.delete.return_value = 1

    monkeypatch.setattr(cache, "redis_client", mock_client)

    assert cache.delete_cache("test:key") is True


def test_delete_cache_failure(monkeypatch):
    mock_client = MagicMock()
    mock_client.delete.side_effect = RedisError("Delete failed")

    monkeypatch.setattr(cache, "redis_client", mock_client)

    assert cache.delete_cache("test:key") is False


def test_close_redis_connection(monkeypatch):
    mock_client = MagicMock()

    monkeypatch.setattr(cache, "redis_client", mock_client)

    cache.close_redis_connection()

    mock_client.close.assert_called_once()