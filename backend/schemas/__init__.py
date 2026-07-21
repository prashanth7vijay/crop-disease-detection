"""
schemas/

Marshmallow schemas validating incoming request data (JSON bodies and
query string parameters) before it ever reaches a service function.

Distinct from `models/`: schemas describe what's acceptable on the wire;
models describe the internal domain shape the application works with.
A schema's job ends the moment validated, clean data is handed to a
controller — it never touches Firestore, Storage, or the ML pipeline.
"""