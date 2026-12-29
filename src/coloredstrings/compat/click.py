"""Click-style string formatting without a CLI context."""

from .._native import click_style as style
from ..utils import strip_ansi as unstyle

__all__ = ["style", "unstyle"]
