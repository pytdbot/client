from generate_json import parse_tl


def test_parse_tdlib_documentation_and_declarations():
    tl = """\
int32 = Int32;
vector {t:Type} # [ t ] = Vector t;

//@class Result @description A result
//@description Example result
//-with continued documentation @rows Matrix; may be empty
//@param_description Caption; pass null for no caption
example description:string rows:vector<vector<int64>> = Result;

//@class Update @description An update
//@description Something changed @previous Previous result; may be null
updateExample previous:Result = Update;

---functions---
//@description Returns a result @filter If non-empty, filters the result @limit Limit
updateResult filter:string limit:int32 = Result;
"""

    data = parse_tl(tl, "1.8.72", "schema-commit")

    assert data["version"] == "1.8.72"
    assert data["commit_hash"] == "schema-commit"
    assert data["classes"] == {
        "Result": {
            "description": "A result",
            "types": ["example"],
            "functions": ["updateResult"],
        },
        "Update": {
            "description": "An update",
            "types": ["updateExample"],
            "functions": [],
        },
    }
    assert list(data["types"]) == ["example"]
    assert list(data["updates"]) == ["updateExample"]
    assert list(data["functions"]) == ["updateResult"]

    result = data["types"]["example"]
    assert result["description"] == "Example result with continued documentation"
    assert list(result["args"]) == ["description", "rows"]
    assert result["args"] == {
        "description": {
            "description": "Caption; pass null for no caption",
            "is_optional": True,
            "type": "string",
        },
        "rows": {
            "description": "Matrix; may be empty",
            "is_optional": True,
            "type": "vector<vector<int64>>",
        },
    }
    assert data["updates"]["updateExample"]["args"]["previous"]["is_optional"]
    assert data["functions"]["updateResult"]["args"]["filter"]["is_optional"]
    assert not data["functions"]["updateResult"]["args"]["limit"]["is_optional"]
