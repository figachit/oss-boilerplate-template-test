"""Greeting logic for the dummy app."""


def greet(name: str) -> str:
    """Return a greeting for name, or for the world if name is empty."""
    return f"Hi, {name.strip() or 'World'}!"
