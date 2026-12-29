"""Check the wheels from all CI runners before publishing them."""

import argparse
import tomllib
from email.parser import BytesParser
from pathlib import Path
from zipfile import ZipFile

BRANCH_PLATFORMS = (
    "manylinux_2_28_x86_64",
    "manylinux_2_28_aarch64",
    "win_amd64",
)
PLATFORMS = (*BRANCH_PLATFORMS, "macosx_11_0_arm64")


def check_dist(dist: Path, platforms: tuple[str, ...] = PLATFORMS) -> None:
    project = tomllib.loads(Path("pyproject.toml").read_text())["project"]
    prefix = f"{project['name']}-{project['version']}"
    expected = {f"{prefix}.tar.gz"}
    expected.update(
        f"{prefix}-cp3{minor}-cp3{minor}-{platform}.whl"
        for minor in range(11, 16)
        for platform in platforms
    )
    files = {path.name for path in dist.glob("*") if not path.name.startswith(".")}
    if files != expected:
        raise ValueError(f"Missing: {expected - files}. Unexpected: {files - expected}")

    package = Path("src/coloredstrings")
    markers = [package / "py.typed", *package.glob("*.pyi")]
    for path in dist.glob("*.whl"):
        with ZipFile(path) as wheel:
            for marker in markers:
                if wheel.read(marker.relative_to("src").as_posix()).replace(
                    b"\r\n", b"\n"
                ) != marker.read_bytes().replace(b"\r\n", b"\n"):
                    raise ValueError(f"{path}: stale {marker}")
            metadata = wheel.read(f"{prefix}.dist-info/METADATA")
            if "Requires-Dist" in BytesParser().parsebytes(metadata, headersonly=True):
                raise ValueError(f"{path}: unexpected runtime dependency")
            native = any(
                name.startswith("coloredstrings/_native.")
                and name.endswith((".so", ".pyd"))
                for name in wheel.namelist()
            )
            if not native:
                raise ValueError(f"{path}: native extension does not match wheel tag")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--without-macos",
        action="store_true",
        help="Expect only Linux and Windows wheels for branch and PR checks.",
    )
    args = parser.parse_args()
    check_dist(Path("dist"), BRANCH_PLATFORMS if args.without_macos else PLATFORMS)
