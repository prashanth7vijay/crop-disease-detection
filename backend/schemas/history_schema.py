from marshmallow import Schema, fields, validate


class HistoryQuerySchema(Schema):

    page = fields.Int(required=False, load_default=1, validate=validate.Range(min=1))
    limit = fields.Int(
        required=False, load_default=10, validate=validate.Range(min=1, max=100)
    )


class HistorySearchQuerySchema(Schema):
   
    page = fields.Int(required=False, load_default=1, validate=validate.Range(min=1))
    limit = fields.Int(
        required=False, load_default=10, validate=validate.Range(min=1, max=100)
    )
    diseaseName = fields.Str(required=False, allow_none=True, load_default=None)
    cropType = fields.Str(required=False, allow_none=True, load_default=None)