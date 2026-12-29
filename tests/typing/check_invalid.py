import coloredstrings as cs


def check_invalid() -> None:
    style = cs.style
    cs.redd("x")  # ty: ignore[missing-attribute]
    cs.red.boldd("x")  # ty: ignore[missing-attribute]
    # Unused-ignore checking makes these fail if invalid calls stop being rejected.
    style.rgb(255)  # ty: ignore[no-matching-overload]
    style.rgb(255, 0)  # ty: ignore[invalid-argument-type]
    style.extend(accent=123)  # ty: ignore[invalid-argument-type]
    style.strikethrough.rgb(object())  # ty: ignore[no-matching-overload]
    style.extensions["bad"] = "red"  # ty: ignore[invalid-assignment]
