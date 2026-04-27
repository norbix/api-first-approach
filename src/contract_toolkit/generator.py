import json
import sys
from typing import Any, Dict, List, Union

from genson import SchemaBuilder


class SchemaGenerator:
    def __init__(self) -> None:
        self._builder = SchemaBuilder()

    def add(self, data: Union[Dict[str, Any], List[Any]]) -> None:
        """
        Accepts dict or list and recursively feeds builder.
        """
        if isinstance(data, dict):
            self._builder.add_object(data)
        elif isinstance(data, list):
            for item in data:
                self.add(item)
        else:
            raise ValueError("Unsupported JSON root type. Expected dict or list.")

    def build(self) -> Dict[str, Any]:
        schema = self._builder.to_schema()

        if not schema.get("properties"):
            raise ValueError("Cannot build schema: no valid objects were provided.")

        # Fix schema URI (no trailing #)
        schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
        schema["additionalProperties"] = False

        return schema

    def reset(self) -> None:
        self._builder = SchemaBuilder()


def _load_input(source: str) -> Any:
    """
    Load JSON from:
    - file path
    - raw JSON string
    - stdin ("-")
    """
    if source == "-":
        return json.load(sys.stdin)

    try:
        with open(source, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        # assume raw JSON string
        return json.loads(source)


def generate_schema(data: Any) -> Dict[str, Any]:
    generator = SchemaGenerator()
    generator.add(data)
    return generator.build()


def main() -> None:
    if len(sys.argv) not in (2, 3):
        print("Usage:")
        print("python generator.py <jsonInput> [outputSchemaFile]")
        sys.exit(1)

    data = _load_input(sys.argv[1])
    schema = generate_schema(data)

    if len(sys.argv) == 3:
        # write to file
        with open(sys.argv[2], "w", encoding="utf-8") as f:
            json.dump(schema, f, indent=2)
    else:
        # print to stdout
        print(json.dumps(schema, indent=2))

if __name__ == "__main__":
    main()