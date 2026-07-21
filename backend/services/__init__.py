"""
services/

Business logic layer. Every function here is plain Python — no Flask
`request`/`jsonify`, no HTTP status codes — so it can be unit tested by
calling functions directly and asserting on return values/raised
exceptions, without spinning up a test HTTP client.

Services call into `firebase/` (Firestore/Storage primitives), `ml/`
(inference), and `utils/` (validation, downloading) to do their work, and
raise typed exceptions from `middleware.exceptions` when something goes
wrong — they never format an error response themselves.
"""