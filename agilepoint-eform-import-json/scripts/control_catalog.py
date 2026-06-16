import copy
import re


FIELD_KEY = re.compile(r"^fields\[(\d+)\]\.(.+)$")


ALIASES = {
    "plaintext": ["PlainText"],
    "label": ["PlainText"],
    "heading": ["Heading"],
    "html": ["RawHtml"],
    "rawhtml": ["RawHtml"],
    "singlelinetext": ["SingleLineText"],
    "textbox": ["SingleLineText"],
    "text": ["SingleLineText"],
    "textarea": ["MultiLineText"],
    "multilinetext": ["MultiLineText"],
    "number": ["NumericBox"],
    "numericbox": ["NumericBox"],
    "currency": ["Money"],
    "money": ["Money"],
    "date": ["Date"],
    "dropdown": ["ComboBox"],
    "dropdownlist": ["ComboBox"],
    "combobox": ["ComboBox"],
    "radiobutton": ["RadioButton"],
    "radio": ["RadioButton"],
    "checkbox": ["CheckBox"],
    "switch": ["Switch"],
    "peoplepicker": ["PeoplePicker"],
    "lookup": ["ManualLookup", "LookupSingleSelect", "AutoLookup"],
    "attachment": ["MultiFile"],
    "file": ["MultiFile"],
    "button": ["Button"],
    "autoincrement": ["AutoIncrement"],
    "sequencenumber": ["AutoIncrement"],
    "formula": ["CalculatedField"],
    "calculatedfield": ["CalculatedField"],
    "datagrid": ["KendoGrid"],
    "datagrid1": ["KendoGrid"],
}


def normalize(value):
    return re.sub(r"[^a-z0-9]", "", str(value or "").lower())


def property_list(control):
    return control.get("settings", {}).get("en", {}).get("properties", {}).get("Property", [])


def property_value(control, name, default=None):
    for prop in property_list(control):
        if prop.get("Name") == name:
            return prop.get("DefaultValue", default)
    return default


def set_property(control, name, value):
    for prop in property_list(control):
        if prop.get("Name") == name:
            prop["DefaultValue"] = value
            prop["IsChanged"] = True
            return True
    return False


class ControlCatalog:
    def __init__(self, decoded):
        self.form = decoded["agileForm"]["form"]
        self.controls = self._extract()

    def _extract(self):
        controls = {}
        for key, value in self.form.items():
            match = FIELD_KEY.match(key)
            if match:
                controls.setdefault(int(match.group(1)), {})[match.group(2)] = value
        return [controls[index] for index in sorted(controls)]

    def describe(self):
        return [
            {
                "name": item.get("name"),
                "type": item.get("type"),
                "dataName": property_value(item, "DataName"),
                "legacy": item.get("type") == "SubForm",
            }
            for item in self.controls
        ]

    def clone(self, requested_type, required=False):
        key = normalize(requested_type)
        if key in {"subform", "subform1", "legacysubform"}:
            raise KeyError("Legacy SubForm1 is excluded")
        if key in {"subform11", "modernsubformrows", "subformrows"}:
            return self._clone_by_data_name("SubForm11")
        if key in {"subform12", "modernsubformcolumns", "subformcolumns", "modernsubform"}:
            return self._clone_by_data_name("SubForm12")
        if key in {"datagrid", "datagrid1"}:
            return self._clone_by_data_name("DataGrid1")
        if key in {"textbox", "singlelinetext", "text"}:
            preferred = "TextBox1" if required else "TextBox2"
            found = self._find_by_data_name(preferred)
            if found:
                return copy.deepcopy(found)
        types = ALIASES.get(key, [requested_type])
        for export_type in types:
            for control in self.controls:
                if control.get("type") == export_type and control.get("type") != "SubForm":
                    return copy.deepcopy(control)
        raise KeyError(f"No template Control found for {requested_type}")

    def clone_subcontrol(self, requested_type, column_layout=True):
        parent_data_name = "SubForm12" if column_layout else "SubForm11"
        parent = self._find_by_data_name(parent_data_name)
        if not parent:
            raise KeyError(f"Template {parent_data_name} was not found")
        child_ids = set(str(property_value(parent, "ChildControls", "")).strip(",").split(","))
        wanted = ALIASES.get(normalize(requested_type), [requested_type])
        for control in self.controls:
            if property_value(control, "System_ID") in child_ids and control.get("type") in wanted:
                return copy.deepcopy(control)
        return self.clone(requested_type)

    def _find_by_data_name(self, data_name):
        for control in self.controls:
            if property_value(control, "DataName") == data_name:
                return control
        return None

    def _clone_by_data_name(self, data_name):
        found = self._find_by_data_name(data_name)
        if not found:
            raise KeyError(f"Template Control {data_name} was not found")
        return copy.deepcopy(found)


def rebuild_fields(form, controls):
    clean = {key: value for key, value in form.items() if not FIELD_KEY.match(key)}
    ordered_suffixes = ("id", "name", "type", "settings", "sequence", "status", "parentId")
    for index, control in enumerate(controls):
        for suffix in ordered_suffixes:
            if suffix in control:
                clean[f"fields[{index}].{suffix}"] = control[suffix]
        for suffix, value in control.items():
            if suffix not in ordered_suffixes:
                clean[f"fields[{index}].{suffix}"] = value
    return clean
