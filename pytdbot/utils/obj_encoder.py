import json
from base64 import b64encode
from typing import Any

from .. import types, utils

_type_cache: dict[str, type] = {}


def obj_to_json(obj: Any, **kwargs: Any) -> str:
    return json.dumps(obj_to_dict(obj), **kwargs)


def obj_to_dict(obj: Any) -> Any:
    obj_type = type(obj)
    if (
        obj is None
        or obj_type is str
        or obj_type is int
        or obj_type is bool
        or obj_type is float
    ):
        return obj

    if hasattr(obj, "to_dict"):
        return obj_to_dict(obj.to_dict())
    elif isinstance(obj, list):
        return [obj_to_dict(item) for item in obj]
    elif isinstance(obj, dict):
        return {key: obj_to_dict(value) for key, value in obj.items()}
    elif isinstance(obj, bytes):
        return b64encode(obj).decode("utf-8")
    else:
        return obj


def dict_to_obj(dict_obj: Any, client: Any = None) -> Any:
    if isinstance(dict_obj, dict):
        if td_type := dict_obj.get("@type"):
            obj_type = _type_cache.get(td_type)
            if obj_type is None:
                obj_type = getattr(types, utils.to_camel_case(td_type))
                _type_cache[td_type] = obj_type

            # from_dict performs the nested decoding itself and propagates
            # `client` to every child node (sets `_client` on each object)
            return obj_type.from_dict(dict_obj, client)
        else:
            return {key: dict_to_obj(value, client) for key, value in dict_obj.items()}
    elif isinstance(dict_obj, list):
        return [dict_to_obj(item, client) for item in dict_obj]
    else:
        return dict_obj
