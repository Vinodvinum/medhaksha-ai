import threading
import time
from collections import defaultdict, deque

from redis import Redis
from redis.exceptions import RedisError

from app.core.config import get_settings


class InMemoryRateLimiter:
    def __init__(self) -> None:
        self._store: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str, limit: int, period_seconds: int = 60) -> bool:
        now = time.time()
        boundary = now - period_seconds

        with self._lock:
            bucket = self._store[key]
            while bucket and bucket[0] <= boundary:
                bucket.popleft()

            if len(bucket) >= limit:
                return False

            bucket.append(now)
            return True


class RedisRateLimiter:
    _LUA = """
local current = redis.call('INCR', KEYS[1])
if current == 1 then
  redis.call('EXPIRE', KEYS[1], ARGV[1])
end
if current > tonumber(ARGV[2]) then
  return 0
end
return 1
"""

    def __init__(self, redis_url: str, prefix: str, fail_open: bool = False) -> None:
        self._redis = Redis.from_url(redis_url, decode_responses=True)
        self._prefix = prefix
        self._fail_open = fail_open

    def allow(self, key: str, limit: int, period_seconds: int = 60) -> bool:
        try:
            bucket = int(time.time() // period_seconds)
            redis_key = f'{self._prefix}:{key}:{bucket}'
            result = self._redis.eval(self._LUA, 1, redis_key, period_seconds, max(limit, 1))
            return bool(result == 1)
        except RedisError:
            return self._fail_open


assistant_rate_limiter = InMemoryRateLimiter()
api_rate_limiter = InMemoryRateLimiter()

settings = get_settings()
assistant_rate_limiter = RedisRateLimiter(
    redis_url=settings.redis_url,
    prefix=f'{settings.redis_rate_limit_prefix}:assistant',
    fail_open=settings.redis_rate_limit_fail_open,
)
api_rate_limiter = RedisRateLimiter(
    redis_url=settings.redis_url,
    prefix=f'{settings.redis_rate_limit_prefix}:api',
    fail_open=settings.redis_rate_limit_fail_open,
)
