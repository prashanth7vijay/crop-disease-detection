"""
src/

The ML training pipeline package. Fully independent of the Flask
backend and React frontend — this package's only contract with the rest
of the system is the artifact it produces (a `.keras` file matching the
input/output/class-order contract documented in config.py) and the JSON
metadata files alongside it. Nothing here imports from, or is imported
by, the backend's `ml/` package.
"""