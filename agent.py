"""A stateless, single-call harness. The runtime provides the agentbox SDK."""


def invoke(message: str) -> str:
    """Send only the current message and return the model's text unchanged."""
    if not isinstance(message, str) or not message.strip():
        raise ValueError("message must be a non-empty string")

    from agentbox import llm

    return llm.chat(message)
