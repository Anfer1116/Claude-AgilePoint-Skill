import argparse
import json
from pathlib import Path

from design_reader import read_excel, read_html, read_override_css, read_rawhtml_content, read_form_js
from eform_generator import generate
from naming_validator import find_naming_standard, validate_data_names
from template_loader import encode_template, load_template
from validator import validate


def parse_args():
    parser = argparse.ArgumentParser(description="Generate AgilePoint eForm Import Base64 JSON from an exported template")
    parser.add_argument("--template", required=True)
    parser.add_argument("--html", required=True)
    parser.add_argument("--spec", required=True)
    parser.add_argument("--naming-standard")
    parser.add_argument("--out-base64", required=True)
    parser.add_argument("--out-decoded", required=True)
    parser.add_argument("--out-log", required=True)
    return parser.parse_args()


def write_text(path, content):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def main():
    args = parse_args()
    decoded, _ = load_template(args.template)
    items, reader_warnings, sheet_name = read_excel(args.spec)
    naming_standard = find_naming_standard(args.naming_standard, args.spec)
    naming_errors, naming_warnings = validate_data_names(items, naming_standard)
    if naming_errors:
        log = {
            "input": {"template": args.template, "html": args.html, "spec": args.spec, "specSheet": sheet_name},
            "namingStandard": str(naming_standard) if naming_standard else None,
            "warnings": reader_warnings + naming_warnings,
            "validation": {"valid": False, "errors": naming_errors, "warnings": naming_warnings},
        }
        write_text(args.out_log, json.dumps(log, ensure_ascii=False, indent=2))
        raise SystemExit("DataName validation failed. Import JSON was not generated. See generation log.")
    html_hints = read_html(args.html)
    form_css = read_override_css(args.spec)
    rawhtml_map = read_rawhtml_content(args.spec)
    form_js = read_form_js(args.spec)
    generated, log = generate(decoded, items, html_hints, form_css, rawhtml_map, form_js)
    encoded = encode_template(generated)
    validation = validate(generated, encoded)
    log["warnings"] = reader_warnings + naming_warnings + log["warnings"]
    log["namingStandard"] = str(naming_standard) if naming_standard else None
    log["input"] = {"template": args.template, "html": args.html, "spec": args.spec, "specSheet": sheet_name}
    log["validation"] = validation

    write_text(args.out_decoded, json.dumps(generated, ensure_ascii=False, indent=2))
    write_text(args.out_base64, encoded)
    write_text(args.out_log, json.dumps(log, ensure_ascii=False, indent=2))
    if not validation["valid"]:
        raise SystemExit("Generation completed but validation failed. See generation log.")
    print(f"Generated {validation['counts']['controls']} controls; validation passed")


if __name__ == "__main__":
    main()
