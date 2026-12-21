from datetime import datetime
from flask import abort, make_response
from sqlalchemy import inspect, String, Integer, Float, Boolean, DateTime

from ..db import db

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