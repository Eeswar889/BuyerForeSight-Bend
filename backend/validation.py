from __future__ import annotations

import re


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_user_payload(payload: dict) -> list[str]:
    errors: list[str] = []

    name = payload.get("name")
    email = payload.get("email")

    if not isinstance(name, str) or not name.strip():
        errors.append("name is required and must be a non-empty string")

    if not isinstance(email, str) or not email.strip():
        errors.append("email is required and must be a non-empty string")
    elif not EMAIL_PATTERN.match(email.strip()):
        errors.append("email must be a valid email address")

    return errors
