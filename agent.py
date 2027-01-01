"""Stateless text harness. The runtime supplies the agentbox SDK."""


def _has_text(value: object) -> bool:
    if not isinstance(value, str) or not value.replace("\ufeff", "").strip():
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def invoke(request: dict) -> dict:
    """Handle one structured turn, forwarding only its text to the model."""
    if (not isinstance(request, dict)
            or request.keys() != {"session_id", "turn_id", "input"}
            or not _has_text(request["session_id"])
            or not _has_text(request["turn_id"])):
        raise ValueError("expected a session, turn and input")
    payload = request["input"]
    if not isinstance(payload, dict) or payload.keys() != {"text"} or not _has_text(payload["text"]):
        raise ValueError("expected non-empty input.text only")

    from agentbox_sdk import llm

    reply = llm.chat(payload["text"])
    if not _has_text(reply):
        raise ValueError("expected a non-empty text answer")
    return {"output": {"text": reply}}
