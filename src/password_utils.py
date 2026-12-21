
import hashlib
import secrets
import base64
import hmac


ITERATIONS = 600_000


def hash_password(password: str) -> str:
    """Create a salted PBKDF2 password hash."""

    if not isinstance(password, str) or not password:
        raise ValueError("Password cannot be empty.")

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )

    salt_encoded = base64.b64encode(salt).decode("utf-8")
    hash_encoded = base64.b64encode(password_hash).decode("utf-8")

    return (
        f"pbkdf2_sha256${ITERATIONS}"
        f"${salt_encoded}${hash_encoded}"
    )


def verify_password(password: str, stored_hash: str) -> bool:
    """Check a password against its stored PBKDF2 hash."""

    try:
        if not isinstance(password, str):
            return False

        algorithm, iterations, salt_encoded, hash_encoded = (
            stored_hash.split("$")
        )

        if algorithm != "pbkdf2_sha256":
            return False

        iterations = int(iterations)

        if not 1 <= iterations <= 2_000_000:
            return False

        salt = base64.b64decode(salt_encoded, validate=True)
        expected_hash = base64.b64decode(
            hash_encoded, validate=True
        )

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            iterations
        )

        return hmac.compare_digest(actual_hash, expected_hash)

    except (ValueError, TypeError, AttributeError):
        return False
