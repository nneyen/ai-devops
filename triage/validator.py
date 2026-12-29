import json


def validate_order(raw, size):
    if not isinstance(raw, str) or len(raw) > 512:
        raise ValueError("Invalid response")
    data = json.loads(raw)
    if not isinstance(data, dict) or set(data) != {"order"}:
        raise ValueError("Unexpected fields")
    order = data["order"]
    if (not isinstance(order, list) or len(order) != size
            or any(type(i) is not int for i in order)
            or sorted(order) != list(range(size))):
        raise ValueError("Invalid check order")
    return order
