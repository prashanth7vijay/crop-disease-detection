"""
routes/

Flask Blueprints. Each file in this package does exactly two things:
    1. Defines a Blueprint and its URL rules.
    2. Wires each URL rule to a controller function, applying
       `@require_auth` where the endpoint needs an authenticated caller.

No parsing, validation, or business logic lives here — see
`controllers/` and `services/` for that.
"""