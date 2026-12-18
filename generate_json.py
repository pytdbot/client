import json
import re
import sys
from pathlib import Path

CLASS_DOC = re.compile(r"//@class\s(.*)\s@description\s(.*)")
DOC_TAG = re.compile(r"@(.*?)\s+([^@]+)")
DECLARATION = re.compile(r"^(.*?)\s(.*)=\s(\w+);$")
FIELD = re.compile(r"(\w+):([<\w>]+)")


def is_optional(description):
    return (
        "; may be null" in description
        or "; pass null" in description
        or "; may be empty" in description
        or "If non-empty," in description
    )


def parse_tl(tl, version, commit_hash):
    classes = {}
    types = {}
    updates = {}
    functions = {}
    params = {}
    description = ""
    started = False
    in_functions = False

    # TDLib uses //- lines to continue documentation, including inline tags.
    for line in tl.replace("\n//-", " ").splitlines():
        if not line:
            continue
        if "--functions--" in line:
            in_functions = True
            continue
        if not started:
            if not line.startswith("//"):
                continue
            started = True

        if "@" in line:
            if line.startswith("//@class") and (class_doc := CLASS_DOC.match(line)):
                name, class_description = class_doc.groups()
                classes[name.strip()] = {
                    "description": class_description.strip(),
                    "types": [],
                    "functions": [],
                }
                continue

            if tags := DOC_TAG.findall(line):
                for name, value in tags:
                    if name.strip() == "description":
                        description = value.strip()
                    else:
                        params[name.replace("param_", "").strip()] = value.strip()
                continue

        if not (declaration := DECLARATION.match(line)):
            continue

        name, fields, result_type = declaration.groups()
        name = name.strip()
        args = {}
        for field_name, field_type in FIELD.findall(fields):
            field_description = params[field_name]
            args[field_name] = {
                "description": field_description,
                "is_optional": is_optional(field_description),
                "type": field_type,
            }

        if in_functions:
            entries = functions
        elif name.startswith("update"):
            entries = updates
        else:
            entries = types
        entries[name] = {"description": description, "args": args, "type": result_type}
        if result_class := classes.get(result_type):
            result_class["functions" if in_functions else "types"].append(name)

        params = {}
        description = ""

    return {
        "name": "Auto-generated JSON TDLib API for Pytdbot ~ https://github.com/pytdbot/client",
        "version": version,
        "commit_hash": commit_hash,
        "classes": classes,
        "types": types,
        "updates": updates,
        "functions": functions,
    }


def main():
    if len(sys.argv) != 3:
        print("Usage: generate_json.py <tdlib_version> <tdlib_commit_hash>")
        sys.exit(1)

    tl = Path("td_api.tl").read_text(encoding="utf-8")
    data = parse_tl(tl, sys.argv[1], sys.argv[2])

    out = Path("pytdbot/td_api.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    # The parser builds a tree of fresh containers with no circular references.
    out.write_text(json.dumps(data, indent=4, check_circular=False), encoding="utf-8")
    print(
        "Classes: {}\nTypes: {}\nFunctions: {}\nUpdates: {}".format(
            len(data["classes"]),
            len(data["types"]),
            len(data["functions"]),
            len(data["updates"]),
        )
    )
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
