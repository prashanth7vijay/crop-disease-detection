"""
middleware/

Cross-cutting request concerns that apply across many/all routes:
Firebase ID token verification (auth_middleware.py) and centralized
exception-to-JSON translation (error_handler.py), plus the custom
exception hierarchy (exceptions.py) that both middleware and services
raise to communicate specific, typed failure conditions.
"""