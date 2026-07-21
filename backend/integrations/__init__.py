"""
integrations/

Third-party service integrations that are NOT Firebase (Auth/Firestore
integration lives in `firebase/`, which stays untouched by this
package's existence). Currently holds only the Cloudinary client used
to replace Firebase Storage for image hosting.

This package name is deliberately generic rather than `cloudinary/` —
naming a local package exactly `cloudinary` would shadow the real
`cloudinary` PyPI package on import and break `cloudinary_client.py`'s
own `import cloudinary` line.
"""