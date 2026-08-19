import csv
import io
import json

REQUIRED_COLUMNS = [
    "order_number",
    "customer_email",
    "product_sku",
    "region_name",
    "order_date",
    "status",
    "quantity",
    "unit_price",
]


class FileParseError(Exception):
    def __init__(self, rule_code: str, message: str):
        self.rule_code = rule_code
        self.message = message


def decode_bytes(raw: bytes) -> str:
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise FileParseError("FILE_ENCODING_INVALID", "File is not valid UTF-8 text") from exc


def parse_csv(text: str) -> list[dict[str, str]]:
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise FileParseError("MISSING_REQUIRED_COLUMN", "CSV file has no header row")
    missing = [c for c in REQUIRED_COLUMNS if c not in reader.fieldnames]
    if missing:
        raise FileParseError(
            "MISSING_REQUIRED_COLUMN", f"Missing required column(s): {', '.join(missing)}"
        )
    return list(reader)


def parse_json(text: str) -> list[dict[str, str]]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise FileParseError("FILE_TYPE_INVALID", f"Invalid JSON: {exc.msg}") from exc

    if isinstance(data, dict) and "records" in data:
        data = data["records"]
    if not isinstance(data, list):
        raise FileParseError(
            "FILE_TYPE_INVALID", "JSON payload must be a list of records or {\"records\": [...]}"
        )

    rows = []
    for item in data:
        if not isinstance(item, dict):
            raise FileParseError("FILE_TYPE_INVALID", "Each JSON record must be an object")
        rows.append({k: ("" if v is None else str(v)) for k, v in item.items()})

    if rows:
        missing = [c for c in REQUIRED_COLUMNS if c not in rows[0]]
        if missing:
            raise FileParseError(
                "MISSING_REQUIRED_COLUMN", f"Missing required field(s): {', '.join(missing)}"
            )
    return rows


def parse_upload(filename: str, raw: bytes) -> tuple[list[dict[str, str]], str]:
    """Returns (rows, format) or raises FileParseError."""
    text = decode_bytes(raw)
    lower = filename.lower()
    if lower.endswith(".json"):
        return parse_json(text), "JSON"
    if lower.endswith(".csv"):
        return parse_csv(text), "CSV"
    raise FileParseError("FILE_TYPE_INVALID", "Only .csv and .json files are supported")
