"""Keep type-only imports off the rendering path, including runtime annotations."""

TYPE_CHECKING = False


def __getattr__(name: str) -> object:
    if name == "TextIO":
        from typing import TextIO

        return TextIO
    raise AttributeError(name)
