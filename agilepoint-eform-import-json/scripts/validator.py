import base64
import json

from control_catalog import ControlCatalog, FIELD_KEY, property_value


def _duplicates(values):
    seen = set()
    return sorted({value for value in values if value and (value in seen or seen.add(value))})


def validate(decoded, encoded):
    errors = []
    warnings = []
    try:
        round_trip = json.loads(base64.b64decode(encoded, validate=True).decode("utf-8"))
        if round_trip != decoded:
            errors.append("Base64 round-trip JSON differs from decoded output")
    except Exception as exc:
        errors.append(f"Base64 round-trip failed: {exc}")

    try:
        json.loads(json.dumps(decoded, ensure_ascii=False))
    except Exception as exc:
        errors.append(f"Decoded JSON cannot be parsed: {exc}")

    catalog = ControlCatalog(decoded)
    form = decoded["agileForm"]["form"]
    indexes = sorted({int(match.group(1)) for key in form for match in [FIELD_KEY.match(key)] if match})
    if indexes != list(range(len(indexes))):
        errors.append(f"fields[n] indexes are not contiguous: {indexes}")

    ids = [control.get("id") for control in catalog.controls]
    names = [control.get("name") for control in catalog.controls]
    field_ids = [property_value(control, "FieldId") for control in catalog.controls]
    system_ids = [property_value(control, "System_ID") for control in catalog.controls]
    data_names = [property_value(control, "DataName") for control in catalog.controls]
    for label, values in (("id", ids), ("name", names), ("FieldId", field_ids), ("System_ID", system_ids), ("DataName", data_names)):
        duplicates = _duplicates(values)
        if duplicates:
            errors.append(f"Duplicate {label}: {duplicates}")

    legacy = [property_value(control, "DataName") for control in catalog.controls if control.get("type") == "SubForm"]
    if legacy:
        errors.append(f"Legacy SubForm is present: {legacy}")

    for control in catalog.controls:
        if control.get("type") == "MultiFile" and str(property_value(control, "Width", "")) != "100":
            errors.append(f"{property_value(control, 'DataName')}: Attachment Width must be 100")

    enabled_only_types = {"Date", "DateTime", "Time", "CheckBox", "Switch", "RadioButton", "ComboBox"}
    for control in catalog.controls:
        if control.get("type") not in enabled_only_types:
            continue
        property_names = {prop.get("Name") for prop in control.get("settings", {}).get("en", {}).get("properties", {}).get("Property", [])}
        if "ReadOnly" in property_names:
            errors.append(f"{property_value(control, 'DataName')}: {control.get('type')} must use Enabled instead of ReadOnly")

    column_child_ids = set()
    excluded_column_child_ids = set()
    for control in catalog.controls:
        if control.get("type") != "SubFormV2" or property_value(control, "DisplayStyle") != "Columns":
            continue
        child_ids = str(property_value(control, "ChildControls", "")).strip(",")
        column_child_ids.update(value for value in child_ids.split(",") if value)
        exclude_fields = property_value(control, "ExcludeFields", {})
        if isinstance(exclude_fields, dict):
            for info in exclude_fields.get("ExcludeFieldsInfo", []):
                if info.get("excludeInColumnLayout") is True and info.get("systemId"):
                    excluded_column_child_ids.add(info["systemId"])
    for control in catalog.controls:
        system_id = property_value(control, "System_ID")
        if system_id in column_child_ids and system_id not in excluded_column_child_ids and str(property_value(control, "Width", "")) != "100":
            errors.append(f"{property_value(control, 'DataName')}: SubForm Columns child Width must be 100")

    sections = form.get("settings", {}).get("formSection", {}).get("sections", [])
    column_count = form.get("settings", {}).get("noOfColumns")
    if not isinstance(column_count, int) or not 1 <= column_count <= 10:
        errors.append(f"noOfColumns must be an integer from 1 to 10: {column_count!r}")
    section_ids = {section.get("id") for section in sections}
    for control in catalog.controls:
        sequence = control.get("sequence", {})
        wizard_id = sequence.get("wizardId") if sequence.get("isSubCtrl") else sequence.get("pc", {}).get("wizardId")
        if wizard_id and wizard_id not in section_ids:
            errors.append(f"{property_value(control, 'DataName')}: wizardId {wizard_id} does not reference a Section")
        if not sequence.get("isSubCtrl"):
            end = sequence.get("pc", {}).get("cellEndsAt")
            if isinstance(end, int) and isinstance(column_count, int) and end > column_count:
                errors.append(f"{property_value(control, 'DataName')}: cellEndsAt {end} exceeds noOfColumns {column_count}")

    return {"valid": not errors, "errors": errors, "warnings": warnings, "counts": {"controls": len(catalog.controls), "sections": len(sections)}}
