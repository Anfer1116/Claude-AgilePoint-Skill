import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Optional


def normalized_header(value):
    return "".join(character for character in str(value or "").lower() if character.isalnum())


def as_bool(value, default=False):
    if value is None or value == "":
        return default
    text = normalized_header(value)
    if text in {"true", "yes", "y", "1", "required", "visible", "show", "必填", "顯示"}:
        return True
    if text in {"false", "no", "n", "0", "optional", "hidden", "hide", "選填", "隱藏"}:
        return False
    return default


def as_int(value, default):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


@dataclass
class DesignItem:
    control_type: str
    label: str
    data_name: str
    required: bool = False
    section: str = "Section 1"
    eform_section: str = "Section 1"
    row: int = 1
    cell_start: int = 1
    cell_end: int = 1
    options: list = field(default_factory=list)
    width_percentage: Optional[float] = None
    visible: bool = True
    remarks: str = ""
    parent: str = ""


HEADER_ALIASES = {
    "control_type": {"controltype", "type", "控制項類型", "項目類別"},
    "label": {"label", "fieldlabel", "項目名稱", "顯示名稱"},
    "data_name": {"dataname", "internalname", "內部名稱"},
    "required": {"required", "mandatory", "必填"},
    "section": {"section", "區段"},
    "eform_section": {"eformsection", "formsection", "tabsection", "eform區段", "表單區段", "頁籤區段"},
    "row": {"row", "列"},
    "cell_start": {"cellstart", "cellstartsat", "起始欄"},
    "cell_end": {"cellend", "cellendsat", "結束欄"},
    "options": {"options", "option", "選項"},
    "width_percentage": {"widthpercentage", "width", "欄寬", "寬度"},
    "visible": {"visiblehidden", "visible", "visibility", "顯示隱藏"},
    "remarks": {"remarks", "notes", "note", "備註"},
    "parent": {"parent", "parentdataname", "container", "父項"},
}


def _column_map(headers):
    result = {}
    for index, header in enumerate(headers):
        normalized = normalized_header(header)
        for target, aliases in HEADER_ALIASES.items():
            if normalized in {normalized_header(alias) for alias in aliases}:
                result[target] = index
                break
    return result


def read_excel(path):
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise RuntimeError("openpyxl is required: pip install openpyxl") from exc

    workbook = load_workbook(path, data_only=True, read_only=True)
    best = None
    for sheet in workbook.worksheets:
        rows = list(sheet.iter_rows(values_only=True))
        for header_index, row in enumerate(rows[:20]):
            mapping = _column_map(row)
            if "control_type" in mapping and "data_name" in mapping:
                score = len(mapping)
                if best is None or score > best[0]:
                    best = (score, sheet.title, rows, header_index, mapping)
    if best is None:
        raise ValueError("No sheet contains Control Type and DataName headers")

    _, sheet_name, rows, header_index, mapping = best
    items = []
    warnings = []
    for excel_row, row in enumerate(rows[header_index + 1 :], start=header_index + 2):
        def cell(name, default=""):
            index = mapping.get(name)
            return row[index] if index is not None and index < len(row) and row[index] is not None else default

        control_type = str(cell("control_type")).strip()
        data_name = str(cell("data_name")).strip()
        if not control_type and not data_name:
            continue
        if not control_type or not data_name:
            warnings.append(f"Row {excel_row}: Control Type or DataName is missing")
            continue
        remarks = str(cell("remarks")).strip()
        parent = str(cell("parent")).strip()
        if not parent:
            match = re.search(r"(?:^|[;,\s])Parent\s*=\s*([^;,\s]+)", remarks, re.I)
            parent = match.group(1) if match else ""
        start = max(1, min(10, as_int(cell("cell_start"), 1)))
        end_raw = cell("cell_end", None)
        if end_raw in (None, ""):
            end = start
            warnings.append(f"Row {excel_row}: CellEnd is missing; defaulted to CellStart ({start})")
        else:
            end = max(start, min(10, as_int(end_raw, start)))
        width_raw = cell("width_percentage", None)
        try:
            width = float(width_raw) if width_raw not in (None, "") else None
        except (TypeError, ValueError):
            width = None
            warnings.append(f"Row {excel_row}: invalid Width Percentage {width_raw!r}")
        options = [part.strip() for part in re.split(r"[;；]", str(cell("options"))) if part.strip()]
        items.append(DesignItem(
            control_type=control_type,
            label=str(cell("label", data_name)).strip() or data_name,
            data_name=data_name,
            required=as_bool(cell("required"), False),
            section=str(cell("section", "Section 1")).strip() or "Section 1",
            eform_section=str(cell("eform_section", "Section 1")).strip() or "Section 1",
            row=max(1, as_int(cell("row"), 1)),
            cell_start=start,
            cell_end=end,
            options=options,
            width_percentage=width,
            visible=as_bool(cell("visible", "Visible"), True),
            remarks=remarks,
            parent=parent,
        ))
    return items, warnings, sheet_name


RAWHTML_TOKEN = re.compile(r"html_[A-Za-z0-9_]+")


def read_rawhtml_content(path):
    """Read the human-readable 'RawHtml 內容' sheet and map each RawHtml DataName
    (html_*) to its inline HTML body. Each data row pairs a cell containing the
    html_* DataName token with the cell that contains the actual markup ('<')."""
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise RuntimeError("openpyxl is required: pip install openpyxl") from exc

    workbook = load_workbook(path, data_only=True, read_only=True)
    sheet = next((ws for ws in workbook.worksheets if "rawhtml" in normalized_header(ws.title)), None)
    if sheet is None:
        return {}
    mapping = {}
    for row in sheet.iter_rows(min_row=2, values_only=True):
        cells = [str(value).strip() for value in row if value not in (None, "")]
        if not cells:
            continue
        name = next((match.group(0) for cell in cells for match in [RAWHTML_TOKEN.search(cell)] if match), None)
        html = next((cell for cell in cells if "<" in cell), None)
        if name and html:
            mapping[name] = html
    return mapping


def read_override_css(path):
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise RuntimeError("openpyxl is required: pip install openpyxl") from exc

    workbook = load_workbook(path, data_only=True, read_only=True)
    sheet = next((ws for ws in workbook.worksheets if normalized_header(ws.title) == normalized_header("override CSS")), None)
    if sheet is None:
        return ""
    blocks = []
    for row in sheet.iter_rows(min_row=2, values_only=True):
        values = [str(value).strip() for value in row if value not in (None, "")]
        if values:
            blocks.append(values[-1])
    return "\n\n".join(blocks)


def read_form_js(path):
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise RuntimeError("openpyxl is required: pip install openpyxl") from exc

    workbook = load_workbook(path, data_only=True, read_only=True)
    sheet = next((ws for ws in workbook.worksheets if "javascript" in normalized_header(ws.title)), None)
    if sheet is None:
        return ""
    blocks = []
    for row in sheet.iter_rows(min_row=2, values_only=True):
        values = [str(value).strip() for value in row if value not in (None, "")]
        if values:
            blocks.append(values[-1])
    return "\n\n".join(blocks)


class MockupParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hints = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        data_name = values.get("data-name") or values.get("data-dataname") or values.get("name")
        if data_name and tag in {"input", "select", "textarea", "button"}:
            self.hints.append({"tag": tag, "dataName": data_name, "type": values.get("type", "")})


def read_html(path):
    parser = MockupParser()
    parser.feed(Path(path).read_text(encoding="utf-8-sig"))
    return parser.hints
