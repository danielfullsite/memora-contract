"""Access the installed Memora JSON Schemas entirely offline."""
import json
from importlib.resources import files


def schema(name: str) -> dict:
    """Load a fresh copy of one named schema, such as 'project'."""
    if not isinstance(name, str) or not name.replace("-", "").isalnum():
        raise ValueError("Invalid schema name")
    data = files(__package__).joinpath(name + ".schema.json")
    if not data.is_file():
        raise ValueError("Unknown schema name")
    return json.loads(data.read_text(encoding="utf-8"))
