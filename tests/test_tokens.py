from datetime import datetime, timedelta, timezone

import jwt

from gen_m.core.config import settings
from gen_m.core.security import create_access_token, decode_access_token


def test_token_round_trip() -> None:
    payload = decode_access_token(create_access_token(42))
    assert payload is not None
    assert payload["sub"] == "42"


def test_expired_token_is_rejected() -> None:
    assert decode_access_token(create_access_token(1, timedelta(seconds=-5))) is None


def test_token_signed_with_other_key_is_rejected() -> None:
    forged = jwt.encode(
        {"sub": "1", "exp": datetime.now(timezone.utc) + timedelta(minutes=5)},
        "some-other-key",
        algorithm=settings.algorithm,
    )
    assert decode_access_token(forged) is None


def test_garbage_token_is_rejected() -> None:
    assert decode_access_token("not-a-token") is None
