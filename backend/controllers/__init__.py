"""
controllers/

HTTP-facing layer: parses `flask.request` (JSON body, query params,
`g.current_user`), validates it via `schemas/`, calls the appropriate
`services/` function, and returns a `(body_dict, status_code)` tuple
built via `utils.response_builder`.

Controllers contain NO business logic and NO direct Firebase/Firestore/ML
calls — if a controller needs to do more than "parse -> call one service
function -> format response," that logic belongs in a service instead.
"""