from marshmallow import Schema, ValidationError, fields, validates_schema

class PredictRequestSchema(Schema):

    imageStoragePath = fields.Str(required=False, allow_none=True, load_default=None)
    imageUrl = fields.Str(required=False, allow_none=True, load_default=None)
    cropHint = fields.Str(required=False, allow_none=True, load_default=None)

    @validates_schema
    def validate_image_reference_present(self, data: dict, **kwargs) -> None:
        
        if not data.get("imageStoragePath") and not data.get("imageUrl"):
            raise ValidationError(
                "Either imageStoragePath or imageUrl must be provided.",
                field_name="imageStoragePath",
            )