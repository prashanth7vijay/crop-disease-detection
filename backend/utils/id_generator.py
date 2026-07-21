import uuid

def generate_request_id() -> str:
    return str(uuid.uuid4())

def generate_prediction_id() -> str:
    return f"pred_{uuid.uuid4().hex[:16]}"