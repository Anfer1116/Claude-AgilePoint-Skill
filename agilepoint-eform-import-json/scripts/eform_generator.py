import copy
import re
import uuid

from control_catalog import ControlCatalog, normalize, property_list, property_value, rebuild_fields, set_property


CONTAINER_TYPES = {"subform11", "subform12", "modernsubform", "modernsubformrows", "modernsubformcolumns", "subformrows", "subformcolumns", "datagrid", "datagrid1"}


def _new_id():
    return str(uuid.uuid4())


def _safe_name(value, fallback):
    cleaned = re.sub(r"[^A-Za-z0-9_]", "", str(value or ""))
    return cleaned or fallback


def _set_label(control, value):
    for name in ("FieldLabel", "ButtonText", "HeadingText", "Text", "Value"):
        if set_property(control, name, value):
            return name
    return None


def _set_options(control, values):
    if not values:
        return True
    for prop in property_list(control):
        if prop.get("Name") == "Options" and isinstance(prop.get("Options", {}).get("Option"), list):
            template = prop["Options"]["Option"]
            seed = template[0] if template else {"Text": "", "Value": ""}
            options = []
            for index, value in enumerate(values):
                option = copy.deepcopy(template[index] if index < len(template) else seed)
                text, option_value = (value.split("=", 1) + [value])[:2] if "=" in value else (value, value)
                option["Text"] = text.strip()
                option["Value"] = option_value.strip()
                options.append(option)
            prop["Options"]["Option"] = options
            prop["IsChanged"] = True
            return True
    return False


def _identity(control, item, ordinal):
    field_id = f"ctrlField{ordinal}"
    system_id = _new_id()
    old = {
        "id": control.get("id"),
        "name": control.get("name"),
        "FieldId": property_value(control, "FieldId"),
        "System_ID": property_value(control, "System_ID"),
        "DataName": property_value(control, "DataName"),
    }
    control["id"] = field_id
    control["name"] = _safe_name(item.data_name, f"field{ordinal}")
    set_property(control, "FieldId", field_id)
    set_property(control, "System_ID", system_id)
    set_property(control, "DataName", item.data_name)
    return old, {"id": field_id, "name": control["name"], "FieldId": field_id, "System_ID": system_id, "DataName": item.data_name}


def _sequence(control, item, wizard_id, subcontrol=False):
    if subcontrol:
        control["sequence"] = {
            "isSubCtrl": True,
            "row": item.row,
            "cellStartsAt": item.cell_start,
            "cellEndsAt": item.cell_end,
            "wizardId": wizard_id,
        }
    else:
        original = control.get("sequence", {})
        control["sequence"] = copy.deepcopy(original)
        pc = control["sequence"].setdefault("pc", {})
        pc.update({"visible": item.visible, "row": item.row, "cellStartsAt": item.cell_start, "cellEndsAt": item.cell_end, "wizardId": wizard_id})


def _sections(settings, items):
    existing = settings.get("formSection", {}).get("sections", [])
    section_names = []
    container_names = {item.data_name for item in items if normalize(item.control_type) in CONTAINER_TYPES}
    for item in items:
        if item.parent or item.section in container_names:
            continue
        if item.eform_section not in section_names:
            section_names.append(item.eform_section)
    if not section_names:
        section_names = ["Section 1"]
    result = []
    for index, name in enumerate(section_names):
        section = copy.deepcopy(existing[min(index, len(existing) - 1)]) if existing else {}
        section["id"] = _new_id()
        section["DisplayText"] = name
        section["sequence"] = index + 1
        section["isValid"] = True
        result.append(section)
    form_section = settings.setdefault("formSection", {"configurations": {}, "sections": []})
    form_section["sections"] = result
    return {section["DisplayText"]: section["id"] for section in result}


def _grid_columns(control, children, warnings):
    prop = next((p for p in property_list(control) if p.get("Name") == "Options"), None)
    seed_options = prop.get("Options", {}).get("Option", []) if prop else []
    if not prop or not seed_options:
        warnings.append(f"{property_value(control, 'DataName')}: DataGrid Options template was not found")
        return
    columns = []
    type_map = {
        "number": "number", "numericbox": "number", "currency": "number", "money": "number",
        "date": "date", "dropdown": "enum", "combobox": "enum", "radiobutton": "enum",
        "checkbox": "enum", "switch": "enum",
    }
    for index, item in enumerate(children):
        column = copy.deepcopy(seed_options[index] if index < len(seed_options) else seed_options[0])
        column["Header"] = item.data_name
        column["Title"] = item.label
        column["DataType"] = type_map.get(normalize(item.control_type), "string")
        column["Mandatory"] = "True" if item.required else "False"
        column["Rel"] = index
        column["Visible"] = item.visible
        if item.width_percentage is not None:
            column["Width"] = f"{item.width_percentage:g}"
        if item.options:
            column["ColumnOptions"] = ";".join(item.options)
        columns.append(column)
    prop["Options"]["Option"] = columns
    prop["IsChanged"] = True


def _remark_setting(remarks, key):
    match = re.search(rf"(?:^|[;,\s]){re.escape(key)}\s*=\s*([^;,\s]+)", remarks or "", re.I)
    return match.group(1) if match else None


def _remark_value(remarks, key):
    for segment in re.split(r"[;；]", remarks or ""):
        if "=" not in segment:
            continue
        name, value = [part.strip() for part in segment.split("=", 1)]
        if name.lower() == key.lower():
            return value
    return None


def _set_formula_target_rule(control, parent_data_name, formula_data_name, target_data_name):
    rule_property = next((prop for prop in property_list(control) if prop.get("Name") == "Rules"), None)
    if not rule_property:
        return False
    rules = {
        "executeRulesOnFormLoad": False,
        "executeRulesIndependently": False,
        "executeRulesOnSubFormRowCreation": False,
        "rules": [{
        "conditions": {"all": []},
        "actions": [{
            "name": "action-select",
            "value": "updateField",
            "fields": [{
                "name": "fieldId",
                "value": f"{parent_data_name}/{target_data_name}:[this]",
                "fields": [{
                    "name": "newValue",
                    "value": f"${{{parent_data_name}/{formula_data_name}:[this]}}",
                }],
            }],
        }],
        }],
    }
    rule_property["DefaultValue"] = rules
    rule_property["IsChanged"] = True
    return True


def _convert_property_value(current, value):
    text = str(value).strip()
    if isinstance(current, bool):
        return text.lower() in {"true", "yes", "1", "on"}
    if isinstance(current, int) and not isinstance(current, bool):
        try:
            return int(float(text))
        except ValueError:
            return current
    if isinstance(current, float):
        try:
            return float(text)
        except ValueError:
            return current
    return text


ENABLED_ONLY_TYPES = {"Date", "DateTime", "Time", "CheckBox", "Switch", "RadioButton", "ComboBox"}


def _is_chinese_form(items):
    text = " ".join(
        str(value or "")
        for item in items
        for value in (item.label, item.section, item.eform_section)
    )
    return bool(re.search(r"[\u3400-\u9fff]", text))


def _apply_numeric_defaults(control, kind, chinese_form):
    if kind in {"number", "numericbox", "currency", "money"}:
        set_property(control, "TextAlign", "right")
    if chinese_form and kind in {"currency", "money"}:
        set_property(control, "CurrencySymbol", "元")
        set_property(control, "CurrencySymbolPlacement", "suffix")


def _apply_remark_properties(control, remarks):
    properties = {prop.get("Name", "").lower(): prop for prop in property_list(control)}
    ignored = {"parent", "pagesize", "totalfields", "formulatarget", "excludeincolumnlayout"}
    for segment in re.split(r"[;；]", remarks or ""):
        if "=" not in segment:
            continue
        key, value = [part.strip() for part in segment.split("=", 1)]
        normalized_key = key.lower()
        if normalized_key.startswith("property."):
            normalized_key = normalized_key[len("property."):]
        if normalized_key in ignored:
            continue
        if normalized_key in {"readonly", "inputdisabled"} and control.get("type") in ENABLED_ONLY_TYPES:
            read_only = str(value).strip().lower() in {"true", "yes", "1", "on"}
            enabled = properties.get("enabled")
            if enabled:
                enabled["DefaultValue"] = not read_only
                enabled["IsChanged"] = True
            continue
        prop = properties.get(normalized_key)
        if prop:
            prop["DefaultValue"] = _convert_property_value(prop.get("DefaultValue"), value)
            prop["IsChanged"] = True


def _apply_form_block(result, content, key, marker):
    if not content:
        return
    encoded = str(content).replace("\r\n", "\n").replace("\r", "\n").replace("\n", "//EOL")
    existing = result.get("agileForm", {}).get(key, "")
    prefix = existing.split(marker, 1)[0] + marker if marker in existing else ""
    result["agileForm"][key] = prefix + encoded


def _apply_form_css(result, form_css):
    _apply_form_block(result, form_css, "formCSS",
                      "/* Add your CSS Here (Press Ctrl+Space keys for intellisense) *///EOL")


def _apply_form_js(result, form_js):
    _apply_form_block(result, form_js, "formJS",
                      "/* Add your JS code Here (Press Ctrl+Space keys for intellisense) *///EOL")


def generate(decoded, items, html_hints=None, form_css="", rawhtml_map=None, form_js=""):
    rawhtml_map = rawhtml_map or {}
    result = copy.deepcopy(decoded)
    _apply_form_css(result, form_css)
    _apply_form_js(result, form_js)
    catalog = ControlCatalog(result)
    form = result["agileForm"]["form"]
    settings = form["settings"]
    container_names_for_layout = {item.data_name for item in items if normalize(item.control_type) in CONTAINER_TYPES}
    top_level_items = [item for item in items if not item.parent and item.section not in container_names_for_layout]
    settings["noOfColumns"] = max((item.cell_end for item in top_level_items), default=settings.get("noOfColumns", 1))
    sections = _sections(settings, items)
    chinese_form = _is_chinese_form(items)
    default_section = next(iter(sections.values()))
    controls = []
    logs = []
    warnings = []
    containers = {item.data_name: item for item in items if normalize(item.control_type) in CONTAINER_TYPES}
    child_map = {name: [] for name in containers}
    top_level = []
    for item in items:
        parent = item.parent or (item.section if item.section in containers else "")
        if parent:
            if parent in child_map:
                child_map[parent].append(item)
            else:
                warnings.append(f"{item.data_name}: parent {parent!r} was not found; generated as top-level")
                top_level.append(item)
        else:
            top_level.append(item)

    for item in top_level:
        kind = normalize(item.control_type)
        if kind in {"dropdown", "dropdownlist", "combobox", "radiobutton", "radio", "checkbox", "switch"} and not item.options:
            warnings.append(f"{item.data_name}: Options are required; template sample options must not be retained")
        try:
            control = catalog.clone(item.control_type, item.required)
        except KeyError as exc:
            warnings.append(f"{item.data_name}: {exc}")
            continue
        wizard_id = sections.get(item.eform_section, default_section)
        old, new = _identity(control, item, len(controls))
        _set_label(control, item.label)
        set_property(control, "Required", item.required)
        if item.required:
            set_property(control, "RequiredMessage", f"請輸入{item.label}")
        set_property(control, "Visible", item.visible)
        _apply_numeric_defaults(control, kind, chinese_form)
        _apply_remark_properties(control, item.remarks)
        if kind in {"rawhtml", "html"}:
            html = rawhtml_map.get(item.data_name)
            if html is None:
                warnings.append(f"{item.data_name}: no RawHtml content found in 'RawHtml 內容' sheet; placeholder retained")
            elif not set_property(control, "FieldText", html):
                warnings.append(f"{item.data_name}: RawHtml FieldText property was not found in the template")
        if kind in {"attachment", "file", "multifile"}:
            set_property(control, "Width", "100")
        if item.options and not _set_options(control, item.options):
            warnings.append(f"{item.data_name}: template has no editable Options structure")
        _sequence(control, item, wizard_id)
        control["parentId"] = "null"
        controls.append(control)
        log_entry = {"dataName": item.data_name, "controlType": item.control_type, "template": old, "generated": new, "children": []}

        children = child_map.get(item.data_name, [])
        if kind in {"datagrid", "datagrid1"}:
            _grid_columns(control, children, warnings)
            for key in ("PageSize", "AllowAdding", "AllowDeleting"):
                value = _remark_setting(item.remarks, key)
                if value is not None:
                    set_property(control, key, value.lower() == "true" if key.startswith("Allow") else value)
        elif kind in {"subform11", "subform12", "modernsubform", "modernsubformrows", "modernsubformcolumns", "subformrows", "subformcolumns"}:
            column_layout = kind not in {"subform11", "modernsubformrows", "subformrows"}
            system_ids = []
            child_system_ids = {}
            summary_width_info = []
            exclude_width_info = []
            displayed_children = []
            for child in children:
                child_kind = normalize(child.control_type)
                exclude_in_column_layout = str(_remark_value(child.remarks, "ExcludeInColumnLayout") or "").lower() in {"true", "yes", "1", "on"}
                if child_kind in {"dropdown", "dropdownlist", "combobox", "radiobutton", "radio", "checkbox", "switch"} and not child.options:
                    warnings.append(f"{child.data_name}: Options are required; template sample options must not be retained")
                try:
                    child_control = catalog.clone_subcontrol(child.control_type, column_layout)
                except KeyError as exc:
                    warnings.append(f"{child.data_name}: {exc}")
                    continue
                child_old, child_new = _identity(child_control, child, len(controls))
                _set_label(child_control, child.label)
                set_property(child_control, "Required", child.required)
                if child.required:
                    set_property(child_control, "RequiredMessage", f"請輸入{child.label}")
                set_property(child_control, "Visible", child.visible)
                _apply_numeric_defaults(child_control, child_kind, chinese_form)
                _apply_remark_properties(child_control, child.remarks)
                if column_layout and not exclude_in_column_layout:
                    set_property(child_control, "Width", "100")
                if child_kind in {"formula", "calculatedfield"}:
                    target = _remark_value(child.remarks, "FormulaTarget")
                    if target and not _set_formula_target_rule(child_control, item.data_name, child.data_name, target):
                        warnings.append(f"{child.data_name}: template Formula Rules property was not found")
                if child.options and not _set_options(child_control, child.options):
                    warnings.append(f"{child.data_name}: template has no editable Options structure")
                _sequence(child_control, child, wizard_id, subcontrol=True)
                child_control["parentId"] = "SubFormV2"
                controls.append(child_control)
                system_ids.append(child_new["System_ID"])
                child_system_ids[child.data_name] = child_new["System_ID"]
                info = {"systemId": child_new["System_ID"], "excludeInColumnLayout": exclude_in_column_layout or not child.visible}
                if child.width_percentage is not None and child.visible and not exclude_in_column_layout:
                    info["columnLayoutWidth"] = child.width_percentage
                exclude_width_info.append(info)
                if not info["excludeInColumnLayout"]:
                    summary_width_info.append(copy.deepcopy(info))
                    displayed_children.append(child)
                log_entry["children"].append({"template": child_old, "generated": child_new})
            set_property(control, "ChildControls", ",".join(system_ids))
            set_property(control, "NumberOfColumns", max([child.cell_end for child in displayed_children], default=1))
            total_fields = _remark_setting(item.remarks, "TotalFields")
            if total_fields:
                requested = [name.strip() for name in re.split(r"[|,+]", total_fields) if name.strip()]
                resolved = [child_system_ids[name] for name in requested if name in child_system_ids]
                missing = [name for name in requested if name not in child_system_ids]
                if missing:
                    warnings.append(f"{item.data_name}: TotalFields children not found: {missing}")
                if resolved:
                    set_property(control, "TotalFields", ",".join(resolved) + ",")
            if column_layout:
                for name in ("SummaryFields", "ExcludeFields"):
                    value = property_value(control, name)
                    if isinstance(value, dict):
                        value["AcceptWidthInPixels"] = False
                        value["ExcludeFieldsInfo"] = copy.deepcopy(summary_width_info if name == "SummaryFields" else exclude_width_info)
        logs.append(log_entry)

    form_rebuilt = rebuild_fields(form, controls)
    result["agileForm"]["form"] = form_rebuilt
    if html_hints:
        excel_names = {item.data_name for item in items}
        for hint in html_hints:
            if hint["dataName"] not in excel_names:
                warnings.append(f"HTML field {hint['dataName']!r} is not present in the eForm settings workbook")
    return result, {"generatedControls": logs, "warnings": warnings, "catalog": catalog.describe()}
