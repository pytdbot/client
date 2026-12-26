---
description: Install Pytdbot and TDLib with pip, check that it works, and choose the optional extras you need.
---

# Installation

You need Python {{ python }} or newer. One command installs Pytdbot together with TDLib, the library that talks to Telegram:

```bash
{{ install }}
```

Check it:

```bash
python -m pytdbot.docs stats
```

This prints the TDLib version and how many methods, types and updates it has.

## Supported systems

The `tdjson` extra has ready builds of TDLib for CPython {{ python }} to {{ python_latest }}.

| System | Processors |
| --- | --- |
| Linux (glibc 2.17 or newer) | x86-64, ARM64 |
| Windows | x86-64 |
| macOS 11 or newer | Apple silicon |

On any other system, such as Alpine Linux or a Mac with an Intel processor, [build TDLib yourself](#build-tdlib-yourself).

## Extras

| Extra | Adds |
| --- | --- |
| `tdjson` | TDLib, already built. |
| `nats` | The client for [TDLib Server](../guides/tdlib-server.md). |

Pytdbot has no other required dependencies. It reads and writes JSON with [orjson](https://github.com/ijl/orjson) when it is installed, then [ujson](https://github.com/ultrajson/ultrajson), then Python's own `json`. Installing `orjson` is the easiest way to make a busy bot faster:

```bash
pip install orjson
```

## Build TDLib yourself

Install Pytdbot without the extra:

```bash
{{ pip }} pytdbot
```

Then [build TDLib](https://tdlib.github.io/td/build.html?language=Python) and pass the path of the library it produces:

```python
client = Client(
    token="TOKEN",
    api_id=0,
    api_hash="API_HASH",
    files_directory="bot",
    database_encryption_key="KEY",
    lib_path="/usr/local/lib/libtdjson.so",
)
```

Methods and types are generated for one TDLib version. Pytdbot logs a warning when the library it loads has another version. Most calls still work, but new methods may be missing and changed ones may return an error.

Next: [write your first bot](quickstart.md).
