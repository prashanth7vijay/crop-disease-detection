from typing import Any, Dict, Type

from marshmallow import Schema
from marshmallow import ValidationError as MarshmallowValidationError

from middleware.exceptions import ValidationError


def validate_request_data(schema_class: Type[Schema], data: Dict[str, Any]) -> Dict[str, Any]:
    schema = schema_class()
    try:
        return schema.load(data)
    except MarshmallowValidationError as exc:
        raise ValidationError(
            "The request contains invalid or missing fields.",
            details=exc.messages,
        ) from exc