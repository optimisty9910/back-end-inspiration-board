from flask import abort, make_response, request

from ..constants import USER_EMAIL_HEADER
from ..db import db
from ..models.user import User


def error_response(status, code, message):
    abort(make_response({"code": code, "message": message}, status))


def validate_model(cls, model_id):
    try:
        model_id = int(model_id)
    except (TypeError, ValueError):
        error_response(400, "invalid_id", f"{cls.__name__} id {model_id} is invalid.")

    model = db.session.get(cls, model_id)
    if model is None:
        error_response(404, "not_found", f"{cls.__name__} {model_id} not found.")

    return model


def validate_required_strings(data, fields):
    """Abort with 400 if any field is missing, not a string, or blank."""
    if not isinstance(data, dict):
        error_response(400, "invalid_body", "Request body must be a JSON object.")

    missing = [
        field
        for field in fields
        if not isinstance(data.get(field), str) or not data[field].strip()
    ]
    if missing:
        error_response(
            400,
            "invalid_data",
            f"Missing or blank required field(s): {', '.join(missing)}.",
        )


def get_current_user():
    """Return the user for the email in the X-User-Email header, creating them if new.

    Temporary until real login exists: only the helpers in this file will need to change.
    """
    email = get_header_email()
    if not email:
        error_response(401, "not_logged_in", "You are not logged in.")
    if "@" not in email:
        error_response(400, "invalid_email", f"{email} is not a valid email.")

    user = db.session.scalar(db.select(User).where(User.email == email))
    if user is None:
        user = User.from_email(email)
        db.session.add(user)
        db.session.commit()

    return user


def find_current_user():
    """For read routes: return the user from the header, or None.

    Unlike get_current_user, it never fails and never creates a user.
    """
    email = get_header_email()
    if not email:
        return None
    return db.session.scalar(db.select(User).where(User.email == email))


def get_header_email():
    return request.headers.get(USER_EMAIL_HEADER, "").strip().lower()
