"""
models/

Typed domain data classes representing the internal shape of core
entities (the authenticated user, a prediction record). These describe
what the application logic works with internally — distinct from
`schemas/`, which describes what's acceptable on the wire (incoming
request JSON). The two often look similar but serve different purposes
and are allowed to diverge.
"""