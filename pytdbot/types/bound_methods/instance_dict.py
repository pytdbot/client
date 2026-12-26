from __future__ import annotations

from functools import cached_property as _cached_property
from typing import TYPE_CHECKING


class HasDict:
    pass


# TL objects decode every field when their __dict__ is read, this gives the
# real one, which may still have undecoded fields
get_dict = HasDict.__dict__["__dict__"].__get__


if TYPE_CHECKING:
    from functools import cached_property
else:

    class cached_property(_cached_property):
        """``functools.cached_property`` that doesn't decode the fields it doesn't need"""

        def __get__(self, instance, owner=None):
            if instance is None:
                return self

            d = get_dict(instance)
            name = self.attrname
            if name in d:
                return d[name]

            value = d[name] = self.func(instance)
            return value
