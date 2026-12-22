from gen_m.core.security import get_password_hash, verify_password

# Created with passlib before it was removed.
LEGACY_HASH = "$2b$12$4o8wE1Ed9/3lWXAipksCDuqMP8Bk9YKfxs7NkEjm40ZZxBhJCSH72"


def test_legacy_passlib_hash_still_verifies() -> None:
    assert verify_password("legacy-test-password", LEGACY_HASH)
    assert not verify_password("wrong-password", LEGACY_HASH)


def test_new_hash_round_trip() -> None:
    hashed = get_password_hash("new-test-password")
    assert verify_password("new-test-password", hashed)
    assert not verify_password("wrong-password", hashed)


def test_long_password_does_not_raise() -> None:
    password = "x" * 100
    assert verify_password(password, get_password_hash(password))
