"""
utils/

Framework-agnostic helper modules: structured logging setup, the standard
JSON response envelope builder, image utilities, ID/timestamp generation,
and Firebase Storage image download helpers.

Nothing here imports Flask's `request` or `g` — these are pure functions
that could be reused in a script, a Celery task, or a test, independent of
the web framework.
"""