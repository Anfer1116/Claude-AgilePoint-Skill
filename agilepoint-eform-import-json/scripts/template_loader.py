import base64
import json
from pathlib import Path


class TemplateError(ValueError):
    pass


def load_template(path):
    raw = Path(path).read_text(encoding="utf-8-sig").strip()
    if not raw:
        raise TemplateError("Template file is empty")

    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return parsed, raw
        if isinstance(parsed, str):
            raw = parsed.strip()
    except json.JSONDecodeError:
        pass

    try:
        decoded = base64.b64decode(raw, validate=True).decode("utf-8-sig")
        parsed = json.loads(decoded)
    except Exception as exc:
        raise TemplateError(f"Template is neither decoded JSON nor valid Base64 JSON: {exc}") from exc

    if not isinstance(parsed, dict) or "agileForm" not in parsed:
        raise TemplateError("Decoded template does not contain agileForm")
    return parsed, raw


def encode_template(data):
    compact = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return base64.b64encode(compact.encode("utf-8")).decode("ascii")

