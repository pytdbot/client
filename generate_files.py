import json
import keyword

indent = "    "
bound_methods_class = {
    "Message": "MessageBoundMethods",
    "File": "FileBoundMethods",
    "RemoteFile": "FileBoundMethods",
    "InlineMessageId": "InlineMessageIdBoundMethods",
    "UpdateNewCallbackQuery": "CallbackQueryBoundMethods",
    "UpdateNewInlineCallbackQuery": "CallbackQueryBoundMethods",
    "UpdateNewInlineQuery": "InlineQueryBoundMethods",
    "UpdateNewGuestQuery": "GuestQueryBoundMethods",
    "UpdateNewInlineWidgetQuery": "WidgetQueryBoundMethods",
    "UpdateNewWidgetCopyQuery": "WidgetQueryBoundMethods",
    "UpdateNewWidgetQuery": "WidgetQueryBoundMethods",
    "MessageSender": "MessageSenderBoundMethods",
}


def escape_quotes(text: str):
    return "".join(
        "\\" + c if c in r"\_*[]()~`>#+-=|{}.!" else c for c in text
    ).replace('"', '\\"')


def to_camel_case(input_str: str, delimiter: str = ".", is_class: bool = True) -> str:
    if not input_str:
        return ""

    parts = input_str.split(delimiter)
    camel_case_str = ""

    for i, part in enumerate(parts):
        if i > 0:
            camel_case_str += part[0].upper() + part[1:]
        else:
            camel_case_str += part

    if camel_case_str:
        camel_case_str = (
            camel_case_str[0].upper() if is_class else camel_case_str[0].lower()
        ) + camel_case_str[1:]

    return camel_case_str


arg_types = {
    "double": "float",
    "string": "str",
    "secureString": "str",
    "int32": "int",
    "int53": "int",
    "int64": "int",
    "int256": "int",
    "bytes": "bytes",
    "secureBytes": "bytes",
    "Bool": "bool",
    "Object": "dict",
    "Function": "dict",
    "#": "int",
}


def getArgTypePython(
    type_name: str, is_function: bool = False, is_docstring: bool = False
):
    if type_name in arg_types:
        if is_docstring:
            return f":class:`{arg_types[type_name]}`"

        return arg_types[type_name]

    if "?" in type_name:
        return getArgTypePython(type_name.split("?")[-1], is_function, is_docstring)

    if type_name.startswith("("):
        type_name = type_name.strip("()")
        kind, inner = type_name.split(" ", 1)
        if kind == "vector":
            return f"list[{getArgTypePython(inner, is_function, is_docstring)}]"
        raise ValueError(f"Unknown data type: {kind}/{inner}")

    if type_name.startswith("vector<") and type_name.endswith(">"):
        inner = type_name[7:-1]
        return f"list[{getArgTypePython(inner, is_function, is_docstring)}]"

    class_name = to_camel_case(type_name, is_class=True)

    if is_function:
        if is_docstring:
            return f":class:`~pytdbot.types.{class_name}`"
        return f"pytdbot.types.{class_name}"

    return class_name


def generate_arg_value(arg_type, arg_name):
    if arg_type == "int":
        arg_value = f"{arg_name}"
    elif arg_type == "float":
        arg_value = f"{arg_name}"
    elif arg_type == "bool":
        arg_value = f"{arg_name}"
    elif arg_type.startswith("list[") or arg_type == "list":
        arg_value = f"{arg_name} or []"
    else:
        arg_value = arg_name

    return arg_value


def generate_arg_default(arg_type):
    if arg_type == "int":
        arg_value = "0"
    elif arg_type == "str":
        arg_value = '""'
    elif arg_type == "float":
        arg_value = "0.0"
    elif arg_type == "bytes":
        arg_value = 'b""'
    elif arg_type == "bool":
        arg_value = "False"
    else:
        arg_value = "None"

    return arg_value


def generate_args_def(args, classes, is_function: bool = False):
    args_list = ["self"]
    for arg_name, arg_data in args.items():
        if arg_name in keyword.kwlist:
            arg_name += "_"

        arg_type = getArgTypePython(arg_data["type"], is_function)
        arg_default = generate_arg_default(arg_type)
        arg_type = generate_union_types(
            arg_type, arg_data["type"], classes, is_function=is_function
        )

        args_list.append(f"{arg_name}: {arg_type} = {arg_default}")

    if len(args_list) > 1:
        args_list.insert(1, "*")

    return ", ".join(args_list)


def generate_union_types(
    arg_type, arg_type_name, classes, noneable=True, is_function=False
):
    unions = [arg_type]

    if (
        arg_type_name in classes
    ):  # The arg type is a class which has subclasses and we need to include them
        unions.pop(0)

        for type_name in classes[arg_type_name]["types"]:
            if is_function:
                unions.append(
                    f"pytdbot.types.{to_camel_case(type_name, is_class=True)}"
                )
            else:
                unions.append(to_camel_case(type_name, is_class=True))

    if noneable:
        unions.append("None")

    return f"{' | '.join(unions)}"


def generate_self_args(args, classes):
    args_list = []
    for arg_name, arg_data in args.items():
        if arg_name in keyword.kwlist:
            arg_name += "_"

        arg_type = getArgTypePython(arg_data["type"])
        arg_value = generate_arg_value(arg_type, arg_name)

        args_list.append(
            f'self.{arg_name} = {arg_value}\n{indent * 2}r"""{escape_quotes(arg_data["description"])}"""'
        )
    if not args_list:
        return "pass"
    return f"\n{indent * 2}".join(args_list)


def generate_to_dict_return(args):
    args_list = ['"@type": self.getType()']
    for arg_name, _ in args.items():
        if arg_name in keyword.kwlist:
            arg_name += "_"
        args_list.append(f'"{arg_name}": self.{arg_name}')

    return ", ".join(args_list)


def generate_fields(args):
    """Generate the table used by ``TlObject`` to decode fields on first access.

    Each entry is ``attribute: (key in the received data, default, decoder)``
    """

    fields = []
    for arg_name, arg_data in args.items():
        name = arg_name + "_" if arg_name in keyword.kwlist else arg_name
        arg_type = getArgTypePython(arg_data["type"])
        default = generate_arg_default(arg_type)

        if arg_type == "int":  # int64 fields arrive as JSON strings
            decoder = "_decode_int"
        elif arg_type == "bytes":
            decoder = "_decode_bytes"
        elif arg_type.startswith("list[") or arg_type == "list":
            if arg_data["type"] in ("vector<int64>", "(vector int64)"):
                decoder = "_decode_int_list"
            elif arg_type == "list[bytes]":
                decoder = "_decode_bytes_list"
            else:
                decoder = "_decode"
        elif arg_type in ("bool", "str", "float"):
            decoder = "None"
        else:  # nested TlObject
            decoder = "_decode"

        fields.append(f'"{name}": ("{arg_name}", {default}, {decoder})')

    return ", ".join(fields)


def generate_function_invoke_args(args):
    args_list = []
    for arg_name, _ in args.items():
        if arg_name in keyword.kwlist:
            arg_name += "_"
        args_list.append(f'"{arg_name}": {arg_name}')

    return ", ".join(args_list)


def generate_function_docstring_args(function_data):
    if not function_data["args"]:
        return ""
    args_list = []
    for arg_name, arg_data in function_data["args"].items():
        args_list.append(
            f"{indent * 3}{arg_name} ({getArgTypePython(arg_data['type'], True, True)}):\n{indent * 4 + escape_quotes(arg_data['description'])}"
        )
    return f"\n{indent * 2}Parameters:\n" + "\n\n".join(args_list) + "\n"


def generate_inherited_class(class_name, type_data, classes):
    inherited = ["TlObject"]
    if type_data["type"] in classes:
        inherited.append(to_camel_case(type_data["type"], is_class=True))

    if class_name in bound_methods_class:
        inherited.append(bound_methods_class[class_name])
    return ", ".join(inherited)


class_template = """class {class_name}{inherited_class}:
    r\"\"\"{docstring}\"\"\"

    pass"""


def generate_classes(f, classes):
    for class_name in classes.keys():
        class_name = to_camel_case(class_name, is_class=True)

        f.write(
            class_template.format(
                class_name=class_name,
                inherited_class=""
                if class_name not in bound_methods_class
                else f"({bound_methods_class[class_name]})",
                docstring=escape_quotes(classes[class_name]["description"]),
            )
            + "\n\n"
        )


# With the exact values, type checkers know the type after "if not result:"
error_bool = """
    def __bool__(self) -> Literal[False]:
        return False
"""

types_template = """class {class_name}({inherited_class}):
    r\"\"\"{docstring}
{docstring_args}
    \"\"\"

    def __init__({init_args}) -> None:
        {self_args}
{bool}
    def __str__(self):
        return str(pytdbot.utils.obj_to_json(self, indent=4))

    def __repr__(self):
        return self.__str__()

    @classmethod
    def getType(self) -> Literal["{type_name}"]:
        return "{type_name}"

    @classmethod
    def getClass(self) -> Literal["{class_type_name}"]:
        return "{class_type_name}"

    def to_dict(self) -> dict:
        if "_raw" in get_dict(self):
            self._decode_fields()
        return {{{to_dict_return}}}

    _fields = {{{fields}}}"""


def generate_types(f, types, updates, classes):
    def gen(t):
        for type_name, type_data in t.items():
            args_def = generate_args_def(type_data["args"], classes)
            self_args = generate_self_args(type_data["args"], classes)
            to_return_dict = generate_to_dict_return(type_data["args"])
            fields = generate_fields(type_data["args"])
            class_name = to_camel_case(type_name, is_class=True)

            f.write(
                types_template.format(
                    class_name=class_name,
                    inherited_class=generate_inherited_class(
                        class_name, type_data, classes
                    ),
                    class_type_name=type_data["type"],
                    docstring=escape_quotes(type_data["description"]),
                    docstring_args=generate_function_docstring_args(type_data),
                    init_args=args_def,
                    self_args=self_args,
                    bool=error_bool if class_name == "Error" else "",
                    type_name=type_name,
                    to_dict_return=to_return_dict,
                    fields=fields,
                )
                + "\n\n"
            )

    gen(types)
    gen(updates)


functions_template = """async def {function_name}({function_args}) -> pytdbot.types.Error | pytdbot.types.{return_type}:
        r\"\"\"{docstring}
{docstring_args}
        Returns:
            :class:`~pytdbot.types.{return_type}`
        \"\"\"

        return await self.invoke({{'@type': '{method_name}', {function_invoke_args}}})"""


def generate_functions(f, types, classes):
    for function_name, function_data in types.items():
        args_def = generate_args_def(function_data["args"], classes, True)
        invoke_args = generate_function_invoke_args(function_data["args"])

        f.write(
            indent
            + functions_template.format(
                function_name=to_camel_case(function_name, is_class=False),
                function_args=args_def,
                return_type=to_camel_case(function_data["type"], is_class=True),
                docstring=escape_quotes(function_data["description"]),
                docstring_args=generate_function_docstring_args(function_data),
                method_name=function_name,
                function_invoke_args=invoke_args,
            )
            + "\n\n"
        )


updates_template = """    def on_{update_name}(
        self: pytdbot.Client | None = None,
        filters: pytdbot.filters.Filter | None = None,
        position: int | None = None,
        timeout: float | None = None,
    ) -> Callable:
        r\"\"\"{description}

        Parameters:
            filters (:class:`pytdbot.filters.Filter`, *optional*):
                An update filter

            position (``int``, *optional*):
                The function position in handlers list. Default is ``None`` (append)

            timeout (``float``, *optional*):
                Max execution time for the handler before it timeout. Default is ``None``

        Raises:
            :py:class:`TypeError`
        \"\"\"

        def decorator(func: Callable) -> Callable:
            if hasattr(func, "_handler"):
                return func
            elif isinstance(self, pytdbot.Client):
                if iscoroutinefunction(func):
                    self.add_handler(update_type="{update_name}", func=func, filters=filters, position=position, inner_object=False, timeout=timeout)
                else:
                    raise TypeError("Handler must be async")
            elif isinstance(self, pytdbot.filters.Filter):
                func._handler = Handler(func=func, update_type="{update_name}", filter=self, position=position, inner_object=False, timeout=timeout)
            else:
                func._handler = Handler(func=func, update_type="{update_name}", filter=filters, position=position, inner_object=False, timeout=timeout)
            return func

        return decorator

"""


def generate_updates(f, updates):
    for k, v in updates.items():
        f.write(
            updates_template.format(
                update_name=k,
                description=escape_quotes(v["description"]),
            )
        )


if __name__ == "__main__":
    with open("pytdbot/td_api.json", encoding="utf-8") as f:
        tl_json = json.loads(f.read())

    with open("pytdbot/types/td_types.py", "w", encoding="utf-8") as types_file:
        types_file.write("from __future__ import annotations\n")
        types_file.write("from typing import TYPE_CHECKING, Literal\n")
        types_file.write("from base64 import b64decode\n")
        types_file.write(
            f"from .bound_methods import {', '.join(set(bound_methods_class.values()))}\n"
        )
        types_file.write("from .bound_methods.instance_dict import HasDict, get_dict\n")
        types_file.write("import pytdbot\n\n")
        types_file.write("if TYPE_CHECKING:\n    from typing import Self\n\n")
        types_file.write(
            """class TlObject(HasDict):
    \"\"\"Base class for TL Objects

    Objects created by ``from_dict`` keep the received data and decode each field the first time it is read.
    Reading ``__dict__`` decodes all of them, so it always has every field.
    \"\"\"

    _fields: dict = {}

    if not TYPE_CHECKING:  # type checkers know the fields from __init__

        @property
        def __dict__(self):
            self._decode_fields()
            return get_dict(self)

        def __getattr__(self, name):
            # Python calls this only after the normal lookup fails, so decoded
            # fields and objects created by __init__ never reach it.
            d = get_dict(self)
            if "_raw" in d:
                if name in self._fields:
                    key, default, decoder = self._fields[name]
                    value = d["_raw"].get(key, default)
                    if decoder is not None:
                        value = (
                            default
                            if value is None
                            else decoder(value, d.get("_client"))
                        )
                    d[name] = value
                    return value

                if name == "extra_id":
                    value = d[name] = d["_raw"].get("@extra")
                    return value

            # Raises the usual error, or the original one if a property raised it
            return object.__getattribute__(self, name)

    def _decode_fields(self):
        d = get_dict(self)
        raw = d.get("_raw")
        if raw is None:
            return

        client = d.get("_client")
        get = raw.get
        for name, (key, default, decoder) in self._fields.items():
            if name not in d:
                value = get(key, default)
                if decoder is not None and value.__class__ is not int:
                    value = default if value is None else decoder(value, client)
                d[name] = value
        if "extra_id" not in d:
            d["extra_id"] = get("@extra")
        d.pop("_raw", None)

    def __getitem__(self, item):
        if item == "@type":
            return self.getType()

        d = get_dict(self)
        return d[item] if item in d else self.__dict__[item]

    def __setitem__(self, item, value):
        get_dict(self)[item] = value

    def __bool__(self) -> Literal[True]:  # only Error is false
        return True

    @property
    def is_error(self): # for backward compatibility
        return isinstance(self, Error)

    @property
    def limited_seconds(self):
        if self.is_error and self.code == 429:
            return pytdbot.utils.get_retry_after_time(self.message)
        else:
            return 0

    @classmethod
    def getType(cls):
        raise NotImplementedError

    @classmethod
    def getClass(cls):
        raise NotImplementedError

    def to_dict(self) -> dict:
        raise NotImplementedError

    @classmethod
    def from_dict(
        cls, data: dict, client: pytdbot.Client | None = None
    ) -> Self | None:
        if not data:
            return None

        self = cls.__new__(cls)
        d = get_dict(self)
        d["_raw"] = data
        if client is not None:
            d["_client"] = client

        return self\n\n\n_type_lookup: dict = {}


def _decode(value, client):
    if value is None:
        return None

    value_class = value.__class__
    if value_class is dict:
        td_type = value.get("@type")
        if td_type is not None:
            obj_type = _type_lookup.get(td_type)
            if obj_type is None:
                obj_type = globals()[pytdbot.utils.to_camel_case(td_type)]
                _type_lookup[td_type] = obj_type
            return obj_type.from_dict(value, client)

        return {key: _decode(child, client) for key, child in value.items()}

    if value_class is list:
        return [_decode(item, client) for item in value]

    return value


def _decode_int(value, client):
    return value if value.__class__ is int else int(value)


def _decode_bytes(value, client):
    return b64decode(value) if value.__class__ is str else value


def _decode_int_list(value, client):
    return [int(x) if x.__class__ is str else x for x in value]


def _decode_bytes_list(value, client):
    return [b64decode(x) if x.__class__ is str else x for x in value]\n\n"""
        )

        generate_classes(types_file, tl_json["classes"])
        generate_types(
            types_file, tl_json["types"], tl_json["updates"], tl_json["classes"]
        )

    with open("pytdbot/types/__init__.py", "w", encoding="utf-8") as types_init_file:
        types_names = [
            to_camel_case(name, is_class=True)
            for section in ("classes", "types", "updates")
            for name in tl_json[section].keys()
        ]

        all_classes = (
            '__all__ = ["TlObject", "Plugins", "ServerStats", '
            + ", ".join(f'"{name}"' for name in types_names)
            + "]\n\n"
        )
        types_init_file.write(all_classes)

        classes_import = f"from .td_types import TlObject, {', '.join(types_names)}\nfrom .plugins import Plugins\nfrom .tdserver import ServerStats"
        types_init_file.write(classes_import)
        types_init_file.write('\n\nTDLIB_VERSION = "{}"'.format(tl_json["version"]))

    with open(
        "pytdbot/methods/td_functions.py", "w", encoding="utf-8"
    ) as functions_file:
        functions_file.write("from __future__ import annotations\n")
        functions_file.write("import pytdbot\n\n")

        functions_file.write("class TDLibFunctions:\n")
        functions_file.write(
            f'{indent}"""A class that include all TDLib functions"""\n\n'
        )

        generate_functions(functions_file, tl_json["functions"], tl_json["classes"])

    with open("pytdbot/handlers/td_updates.py", "w", encoding="utf-8") as updates_file:
        updates_file.write("from __future__ import annotations\n")
        updates_file.write(
            'import pytdbot\n\nfrom .handler import Handler\nfrom collections.abc import Callable\nfrom inspect import iscoroutinefunction\nfrom logging import getLogger\n\nlogger = getLogger(__name__)\n\n\nclass Updates:\n    """Auto generated TDLib updates"""\n\n'
        )

        generate_updates(updates_file, tl_json["updates"])
