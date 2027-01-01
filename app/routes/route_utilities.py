from datetime import datetime
import os
import boto3
from botocore.exceptions import ClientError
from flask import abort, make_response, request, current_app
from sqlalchemy import Boolean, DateTime, Float, Integer, String, inspect

from ..constants import ALLOWED_IMAGE_EXTENSIONS, USER_EMAIL_HEADER
from ..db import db
from ..models.user import User

def quiet_success_response():
    return make_response(status=204, mimetype="application/json")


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


def validate_max_length(text, max_length, field):
    """Abort with 400 if text is longer than max_length characters."""
    if len(text) > max_length:
        error_response(
            400,
            "invalid_data",
            f"{field.capitalize()} must be {max_length} characters or fewer.",
        )

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS

def validate_image_file(file):
    if not file or file.filename == "":
        error_response(400, "bad_request", "No image file provided.")

    if not allowed_file(file.filename):
        error_response(400, "bad_request", "Unsupported image file type.")

s3_client = boto3.client(
        "s3", 
        region_name=os.environ.get("AWS_REGION"), 
        aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID"), 
        aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY"),
    )

def upload_image_to_s3(file, new_key, old_key, bucket):
    # Delete the old image from S3 if it exists
    delete_image_from_s3(old_key, bucket)

    s3_client.upload_fileobj(
            Fileobj=file,
            Bucket=bucket,
            Key=new_key,
            ExtraArgs={
                "ContentType": file.mimetype or "application/octet-stream",
            },
        )

def delete_image_from_s3(old_key, bucket):
    if old_key:
        try:
            s3_client.delete_object(Bucket=bucket, Key=old_key)
        except ClientError as exc:
            error_code = exc.response.get("Error", {}).get("Code")
            if error_code not in {"NoSuchKey", "404"}:
                current_app.logger.error(f"Failed to delete image from S3: {old_key}, {exc}")
                return error_response(502, "bad_request", "Failed to delete image from storage.")

def build_s3_url(bucket, region, key):
    return f"https://{bucket}.s3.{region}.amazonaws.com/{key}"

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


def create_model(cls, model_data):
    try:
        new_model = cls.from_dict(model_data)
    except KeyError as error:
        # response = {"message": f"Invalid request: missing {error.args[0]}"}
        response = {"details": "Invalid data"}
        abort(make_response(response, 400))
    
    db.session.add(new_model)
    db.session.commit()

    return new_model.to_dict(), 201

def update_model(model, updated_data):
    attributes = [attr.key for attr in inspect(model.__class__).mapper.column_attrs]

    model_mapper = inspect(model.__class__)
    
    for attr in attributes:
        if attr in updated_data and attr != "id":
            column = model_mapper.columns[attr]
            value = updated_data[attr]

            try:
                if value is None:
                    if column.nullable:
                        setattr(model, attr, None)
                        continue
                    raise ValueError

                if isinstance(column.type, String):
                    if not isinstance(value, str):
                        raise ValueError
                    data = str(value)

                elif isinstance(column.type, Integer):
                    data = int(value)

                elif isinstance(column.type, Float):
                    data = float(value)

                elif isinstance(column.type, Boolean):
                    if not isinstance(value, bool):
                        raise ValueError
                    data = bool(value)
                    
                elif isinstance(column.type, DateTime):
                    if isinstance(value, str):
                        data = datetime.fromisoformat(value)
                    elif isinstance(value, datetime):
                        data = value
                    else:
                        raise ValueError

                else:
                    raise ValueError

                setattr(model, attr, data)
            except ValueError:
                response = {"message": f"Invalid request: datatype mismatch for {attr}"}
                # response = {"details": "Invalid data"}
                abort(make_response(response, 400))

    db.session.commit()
    return quiet_success_response()
