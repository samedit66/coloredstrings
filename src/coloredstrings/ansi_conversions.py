from . import _native


def rgb_to_ansi_256(r: int, g: int, b: int) -> int:
    return _native.palette(
        max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))
    )


def ansi_256_to_ansi_16(code: int, eps: float = 1e-9) -> int:
    return _native.ansi16(code, eps)


def rgb_to_ansi_16(r: int, g: int, b: int) -> int:
    return ansi_256_to_ansi_16(rgb_to_ansi_256(r, g, b))
