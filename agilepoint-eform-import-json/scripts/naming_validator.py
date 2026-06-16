import re
from pathlib import Path

from control_catalog import normalize


CONTAINER_SUBFORM = {"subform11", "subform12", "modernsubform", "modernsubformrows", "modernsubformcolumns", "subformrows", "subformcolumns"}
CONTAINER_GRID = {"datagrid", "datagrid1"}
SAFE_NAME = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
FIELD_NAME = re.compile(r"^(?:s|n|f|b|d|dt|rt|file|uid)_[A-Za-z][A-Za-z0-9_]*$")
SECTION_NAME = re.compile(r"^sec_[A-Za-z][A-Za-z0-9_]*$")
HEADING_NAME = re.compile(r"^hdr_[A-Za-z][A-Za-z0-9_]*$")
LABEL_NAME = re.compile(r"^lbl_[A-Za-z][A-Za-z0-9_]*$")
BUTTON_NAME = re.compile(r"^btn_[A-Za-z][A-Za-z0-9_]*$")
IMAGE_NAME = re.compile(r"^img_[A-Za-z][A-Za-z0-9_]*$")
HTML_NAME = re.compile(r"^html_[A-Za-z][A-Za-z0-9_]*$")
SUBFORM_NAME = re.compile(r"^sf_[A-Za-z][A-Za-z0-9_]*$")
SUBFORM_FIELD = re.compile(r"^[A-Z]{2,}_(?:s|n|f|b|d|dt|rt|file|uid)_[A-Za-z][A-Za-z0-9_]*$")
GRID_NAME = re.compile(r"^dg_[A-Za-z][A-Za-z0-9_]*$")
GRID_COLUMN = re.compile(r"^DG[A-Z]{2,}[A-Za-z0-9]+$")


NAMING_STANDARD_FILENAME = "AgilePoint_Japan_Naming_Standards_v1.1.xlsx"


def find_naming_standard(explicit_path, spec_path):
    if explicit_path:
        path = Path(explicit_path).expanduser().resolve()
        return path if path.exists() else None
    spec = Path(spec_path).resolve()
    candidates = [Path.cwd() / "standards" / NAMING_STANDARD_FILENAME]
    candidates.extend(parent / "standards" / NAMING_STANDARD_FILENAME for parent in spec.parents)
    # Fallback: the standards bundled inside this skill (scripts/../standards),
    # so a packaged skill works regardless of the current working directory
    # on macOS or Windows / in Claude Chat or Claude Code.
    candidates.append(Path(__file__).resolve().parent.parent / "standards" / NAMING_STANDARD_FILENAME)
    return next((path for path in candidates if path.exists()), None)


def _reserved_names(path):
    if not path:
        return set()
    try:
        from openpyxl import load_workbook
        workbook = load_workbook(path, data_only=True, read_only=True)
        sheet = workbook["Reserved Names"]
        return {str(row[0]).strip() for row in sheet.iter_rows(min_row=2, values_only=True) if row and row[0]}
    except Exception:
        return set()


def validate_data_names(items, standard_path):
    errors = []
    warnings = []
    if not standard_path:
        return ["AgilePoint Japan naming standard was not found. Specify --naming-standard."], warnings

    reserved = _reserved_names(standard_path)
    item_by_name = {item.data_name: item for item in items}
    for item in items:
        name = item.data_name
        kind = normalize(item.control_type)
        parent = item.parent or (item.section if item.section in item_by_name else "")
        parent_kind = normalize(item_by_name[parent].control_type) if parent in item_by_name else ""

        if not SAFE_NAME.fullmatch(name):
            errors.append(f"{name}: DataName must start with a letter and contain only letters, digits, and underscores")
            continue
        if name in reserved:
            errors.append(f"{name}: reserved AgilePoint system variable names cannot be used as eForm Control DataName values")
            continue
        if parent_kind in CONTAINER_SUBFORM:
            valid = bool(SUBFORM_FIELD.fullmatch(name))
            expected = "[SFAbbr]_[datatype]_[field] (example: ED_f_Amount)"
        elif parent_kind in CONTAINER_GRID:
            valid = bool(GRID_COLUMN.fullmatch(name))
            expected = "DG[Abbr][Field] with alphanumeric characters only (example: DGEDAmount)"
        elif kind in CONTAINER_SUBFORM:
            valid = bool(SUBFORM_NAME.fullmatch(name))
            expected = "sf_[name]"
        elif kind in CONTAINER_GRID:
            valid = bool(GRID_NAME.fullmatch(name))
            expected = "dg_[name]"
        elif kind == "heading":
            valid = bool(HEADING_NAME.fullmatch(name))
            expected = "hdr_[name]"
        elif kind == "plaintext":
            valid = bool(LABEL_NAME.fullmatch(name))
            expected = "lbl_[name]"
        elif kind == "button":
            valid = bool(BUTTON_NAME.fullmatch(name))
            expected = "btn_[action]"
        elif kind == "rawhtml":
            valid = bool(HTML_NAME.fullmatch(name))
            expected = "html_[name]"
        elif kind == "image":
            valid = bool(IMAGE_NAME.fullmatch(name))
            expected = "img_[name]"
        else:
            valid = bool(FIELD_NAME.fullmatch(name))
            expected = "[datatype]_[field] (example: s_Request_Title)"
        if not valid:
            errors.append(f"{name}: expected {expected} for Control Type {item.control_type}")
    return errors, warnings
