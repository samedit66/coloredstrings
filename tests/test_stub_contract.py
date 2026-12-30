import ast
import inspect
from pathlib import Path

import coloredstrings as cs

PACKAGE = Path(cs.__file__).parent


def module_body(filename: str) -> list[ast.stmt]:
    return ast.parse((PACKAGE / filename).read_text(encoding="utf-8")).body


def parameters(function: ast.FunctionDef) -> str:
    """Compare names, argument kinds and default values without annotations."""
    args = function.args
    for node in ast.walk(args):
        if isinstance(node, ast.arg):
            node.annotation = None
    return ast.unparse(args)


def test_package_exports_have_declarations() -> None:
    declared = set()
    for node in module_body("__init__.pyi"):
        if isinstance(node, ast.FunctionDef):
            declared.add(node.name)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            declared.add(node.target.id)
        elif isinstance(node, ast.ImportFrom):
            declared.update(alias.asname for alias in node.names if alias.asname)
    assert set(cs.__all__) <= declared


def test_package_function_signatures() -> None:
    for node in module_body("__init__.pyi") + module_body("utils.pyi"):
        if not isinstance(node, ast.FunctionDef) or node.name.startswith("_"):
            continue
        signature = inspect.signature(getattr(cs, node.name))
        actual = signature.replace(
            parameters=[
                p.replace(annotation=inspect.Parameter.empty)
                for p in signature.parameters.values()
            ],
            return_annotation=inspect.Signature.empty,
        )
        # The RGB overloads describe subsets of the same calling convention.
        if node.name == "rgb" and not node.args.defaults:
            actual.bind(**{arg.arg: 0 for arg in node.args.args})
        else:
            assert str(actual) == f"({parameters(node)})", node.name


def builder_signatures(filename: str) -> dict[str, tuple[tuple[str, ...], str]]:
    builder = next(
        node
        for node in module_body(filename)
        if isinstance(node, ast.ClassDef) and node.name == "StyleBuilder"
    )
    signatures = {}
    for method in builder.body:
        if not isinstance(method, ast.FunctionDef):
            continue
        # vectorcall forwards variadic calls and keyword arguments here.
        name = "__call__" if method.name == "_render_args" else method.name
        if name.startswith("_") and name not in ("__init__", "__call__"):
            continue
        decorators = tuple(ast.unparse(d) for d in method.decorator_list)
        signatures[name] = decorators, parameters(method)
    return signatures


def test_builder_signatures_match_stubs() -> None:
    runtime = builder_signatures("style_builder.py")
    stub = builder_signatures("style_builder.pyi")
    assert "__call__" in runtime
    for name, signature in runtime.items():
        assert stub.get(name) == signature, name
    for name, descriptor in inspect.getmembers_static(cs.StyleBuilder):
        if isinstance(descriptor, property) and not name.startswith("_"):
            assert stub.get(name) == (("property",), "self"), name
