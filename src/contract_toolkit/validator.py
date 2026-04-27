import json
import sys
from typing import Any, Dict, Optional
from enum import Enum

from json import JSONDecodeError
from jsonschema import Draft202012Validator, validators

CUSTOM_RULE_REGISTRY: Dict[str, Any] = {}


def register_custom_rule(keyword: str, func: Any) -> None:
    CUSTOM_RULE_REGISTRY[keyword] = func


class ErrorType(Enum):
    JSON_DECODE_ERROR = "JSONDecodeError"
    VALIDATION_ERROR = "ValidationError"
    SCHEMA_ERROR = "SchemaError"


class Validator:
    def __init__(self, schema: Dict[str, Any], rules: Optional[Dict[str, Any]] = None) -> None:
        if not isinstance(schema, dict) or not schema:
            raise ValueError("Schema must be a non-empty dictionary.")

        self.schema = schema

        if rules:
            for k, v in rules.items():
                register_custom_rule(k, v)

        if CUSTOM_RULE_REGISTRY:
            ValidatorCls = validators.extend(Draft202012Validator, CUSTOM_RULE_REGISTRY)
        else:
            ValidatorCls = Draft202012Validator

        self.validator = ValidatorCls(schema)

    def validate(self, data: Any) -> Dict[str, Any]:
        try:
            errors = [
                {
                    "path": list(e.absolute_path),
                    "message": e.message,
                    "validator": e.validator,
                    "validator_value": e.validator_value,
                }
                for e in self.validator.iter_errors(data)
            ]

            if errors:
                return self._error(ErrorType.VALIDATION_ERROR, errors)

            return {"is_valid": True, "errors": []}

        except Exception as e:
            return self._error(ErrorType.SCHEMA_ERROR, [{"message": str(e)}])

    def validate_json(self, raw: str) -> Dict[str, Any]:
        try:
            data = json.loads(raw)
        except JSONDecodeError as e:
            return self._error(
                ErrorType.JSON_DECODE_ERROR,
                [{"message": str(e), "line": e.lineno, "column": e.colno}],
            )

        return self.validate(data)

    @staticmethod
    def _error(error_type: ErrorType, errors: list) -> Dict[str, Any]:
        return {
            "is_valid": False,
            "error_type": error_type.value,
            "errors": errors,
        }


def _load_input(source: str) -> Any:
    if source == "-":
        return json.load(sys.stdin)

    with open(source, "r", encoding="utf-8") as f:
        return json.load(f)

def main() -> None:
    if len(sys.argv) != 3:
        print("Usage:")
        print("python validator.py data.json schema.json")
        print("cat data.json | python validator.py - schema.json")
        sys.exit(1)

    data = _load_input(sys.argv[1])
    schema = _load_input(sys.argv[2])

    validator = Validator(schema)
    result = validator.validate(data)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()