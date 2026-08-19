from dataclasses import dataclass

from app.models.enums import ValidationSeverity


@dataclass
class RowError:
    row_number: int
    rule_code: str
    severity: ValidationSeverity
    message: str
    field: str | None = None
    raw_value: str | None = None
    normalized_value: str | None = None
