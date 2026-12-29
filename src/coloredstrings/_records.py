"""Defer the standard frozen dataclass decorator until metadata is needed."""

from __future__ import annotations

import sys
from _thread import RLock

from . import _PURE_PYTHON
from ._checking import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Callable


if TYPE_CHECKING or _PURE_PYTHON:
    StyleBase = object
else:
    try:
        from ._native import StyleBase
        from ._native import Transition as Transition
        from ._native import builder_type as builder_type
    except ImportError:
        StyleBase = object

_lock = RLock()


class Factory:
    def __init__(self, factory: Callable[[], object]) -> None:
        self.factory = factory

    def __repr__(self) -> str:
        return "<factory>"


class _Metadata:
    def __init__(self, cls: type, name: str) -> None:
        self.cls = cls
        self.name = name

    def __get__(self, instance: object, owner: type) -> object:
        _finish(self.cls)
        return getattr(self.cls, self.name)


def _finish(cls: type) -> None:
    import dataclasses

    with _lock:
        if isinstance(vars(cls).get("__dataclass_fields__"), _Metadata):
            for name, factory in vars(cls)["_factories"].items():
                setattr(cls, name, dataclasses.field(default_factory=factory))
            dataclasses.dataclass(frozen=True)(cls)


class _Method:
    """Inherited defaults let dataclasses install its own methods on the type."""

    def __init__(self, name: str) -> None:
        self.name = name

    def __get__(self, instance: object, owner: type) -> object:
        cls = getattr(owner, "_record_type")
        _finish(cls)
        return vars(cls)[self.name].__get__(instance, owner)


class Record:
    __slots__ = ()


for _name in ("__repr__", "__eq__", "__hash__", "__setattr__", "__delattr__"):
    setattr(Record, _name, _Method(_name))
if sys.version_info >= (3, 13):
    setattr(Record, "__replace__", _Method("__replace__"))


def frozen(cls: type) -> type:
    setattr(cls, "_record_type", cls)
    factories = {}
    setattr(cls, "_factories", factories)
    for name in cls.__annotations__:
        field = vars(cls).get(name)
        if isinstance(field, Factory):
            factories[name] = field.factory
            delattr(cls, name)
    setattr(cls, "__match_args__", tuple(cls.__annotations__))
    for name in ("__dataclass_fields__", "__dataclass_params__"):
        setattr(cls, name, _Metadata(cls, name))
    return cls
