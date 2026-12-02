import redis
from fastapi import HTTPException

from app.config import get_settings

_client = redis.Redis.from_url(get_settings().redis_url)


def hit(key: str, limit: int, window: int) -> None:
    pipe = _client.pipeline()
    pipe.incr(key)
    pipe.expire(key, window, nx=True)
    count = pipe.execute()[0]
    if count > limit:
        raise HTTPException(
            429, "Too many requests. Try again later.", headers={"Retry-After": str(window)}
        )