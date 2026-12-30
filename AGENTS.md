# Developing coloredstrings

## Philosophy

Good design shouldn't cost you speed.

coloredstrings aims to be the fastest terminal styling library while providing an expressive, intuitive Python API.

Users give us strings. We give them styled strings. Everything else is an implementation detail.

## Design principles

### 1. Design the API first

Start with the code a user would want to write.

```python
import coloredstrings as cs

error = cs.white.on.red.bold
print(error(" FAIL "))
```

- Favor readable, chainable expressions.
- Make common operations obvious and short.
- Keep equivalent operations consistent.
- Avoid exposing implementation details, configuration objects and unnecessary abstractions.
- Require no initialization for ordinary usage.
- Return ordinary Python strings.

### 2. Make performance a feature

Performance is a primary product requirement.

- Optimize for real terminal styling workloads.
- Keep the rendering path short and allocation-efficient.
- Minimize Python-to-Rust transitions.
- Avoid repeated parsing, unnecessary conversions and intermediate objects.
- Keep imports and first-use initialization lightweight.
- Prefer lazy initialization and reusable compiled styles where measurements justify them.
- Avoid unbounded caches.

Measure before optimizing. Benchmark again after every performance-sensitive change.

Never claim a performance improvement without reproducible measurements.

### 3. Keep styles immutable and composable

Every style must be safe to reuse.

```python
warning = cs.yellow
critical = warning.bold

warning("Warning")
critical("Critical")
```

Deriving a style must preserve the original.

- Preserve outer styles across nested expressions.
- Handle multiline text correctly.
- Preserve Unicode without lossy conversions.
- Keep foreground, background and text attributes independently composable.
- Avoid leaking terminal state.

### 4. Ship with zero runtime dependencies

A single installation should provide the complete library.

- Maintain zero Python runtime dependencies.
- Bundle the native extension in prebuilt wheels.
- Prefer native platform capabilities over third-party compatibility layers.
- Keep experimental compatibility adapters in the standard package.
- Evaluate Rust dependencies against implementation complexity, binary size and maintenance cost.
- Keep development and benchmark dependencies isolated.

### 5. Treat typing as part of the API

Autocomplete is part of the user experience.

- Maintain **100% Pyright type completeness**.
- Preserve useful autocomplete throughout style chains.
- Keep public signatures precise and discoverable.
- Avoid `Any`, unnecessary casts and type-checker suppressions.
- Keep runtime behavior and type stubs synchronized.
- Generate repetitive declarations from a single source of truth.
- Avoid runtime overhead introduced solely for static typing.

### 6. Work across terminals

Terminal behavior is part of correctness.

- Respect color detection, explicit overrides and environment variables.
- Support ANSI 16, ANSI 256, True Color and plain text.
- Handle redirected output, pipes, logging and non-interactive environments.
- Keep stdout and stderr independent.
- Use native Windows ANSI support without replacing Python streams.
- Never modify console settings merely by importing the package.
- Keep platform-specific code isolated.

## Architecture

Maintain clear responsibilities between layers.

| Location | Responsibility |
| --- | --- |
| `crates/core` | ANSI rendering, color conversions, palette and text processing |
| `crates/python` | CPython integration, native style state, vectorcall and platform bindings |
| `src/coloredstrings` | Public Python API, terminal detection, logging and type stubs |
| `src/coloredstrings/compat` | Familiar third-party styling interfaces |
| `tests` | Behavioral contracts, regression tests and reference implementations |
| `benchmarks` | Reproducible performance comparisons |

- Keep the Rust core independent of Python.
- Keep Python wrappers lightweight.
- Implement performance-sensitive operations in Rust.
- Maintain one production rendering engine.
- Keep reference implementations in tests.
- Prefer straightforward functions and small modules over deep abstraction layers.
- Use `unsafe` only when necessary. Document the safety invariants and test boundary conditions.

Do not introduce a Python fallback or a second production renderer without an explicit architectural decision.

## Compatibility

Preserve the public coloredstrings API across minor and patch releases.

- Treat documented behavior as a contract.
- Avoid breaking changes for marginal performance gains.
- Document intentional breaking changes in major releases.
- Preserve ordinary Python string interoperability.

Compatibility adapters should make migration easy.

- Support familiar imports and common styling expressions.
- Reuse the native rendering engine.
- Prioritize visual correctness and performance.
- Preserve byte-level behavior where applications depend on it.
- Document differences in semantics and supported features.
- Avoid reproducing unrelated features of third-party libraries.

## Testing

Every bug fix should include a regression test.

Cover relevant combinations of the following cases.

- Empty, short and long strings.
- ASCII and Unicode.
- Nested styles and ANSI resets.
- Multiline text and mixed line endings.
- RGB, named colors and palette conversions.
- Disabled colors and redirected output.
- Invalid inputs and boundary values.
- Platform-specific behavior.

Use differential tests where independent implementations provide useful reference behavior.

Never weaken a test or static check merely to make CI pass.

## Benchmarking

The goal is to outperform competing styling libraries across representative workloads.

Measure relevant scenarios independently.

- Cold imports and first calls.
- Style creation and chaining.
- Repeated calls with prepared styles.
- Dynamic RGB colors.
- Short and long strings.
- Nested and multiline rendering.
- Rust owned strings and reusable buffers.

Compare release builds under equivalent conditions. Report regressions alongside improvements.

Keep published benchmark results reproducible. Update charts and README claims together.

## Development workflow

Use `uv`, `just` and Cargo.

| Command | Purpose |
| --- | --- |
| `just format` | Format Python and Rust and regenerate type stubs |
| `just check` | Run static checks, type verification and tests |
| `just test` | Run Python and Rust tests |
| `just bench` | Run Python and Rust benchmarks |
| `uv build --no-sources` | Verify distributable builds |

Rebuild the native extension after editing Rust code.

```sh
uv sync --frozen --reinstall-package coloredstrings
```

Keep the development toolchain small. Prefer improving an existing command over adding a new one.

## Documentation

- Write documentation, comments and commit messages in English.
- Always spell `coloredstrings` in lowercase.
- Give readers a taste of coloredstrings in the root README. Lead with a few short, runnable examples that show what the API feels like to use.
- Highlight only the key features and benefits. Keep the page easy to scan and link to the guide for details.
- Keep Python wrapper internals, architecture and development workflows in contributor documentation. Put benchmark methodology in `benchmarks/README.md`.
- Preserve the Spectrum visual identity.
- Use concrete, measurable performance claims.
- Avoid generic marketing filler, unnecessary repetition and excessive emojis.
- Keep documentation synchronized with shipped behavior.

## Definition of done

Before considering a change complete, verify the applicable requirements.

- [ ] Public API and documented behavior preserved.
- [ ] Regression tests added where appropriate.
- [ ] Python and Rust tests pass.
- [ ] Formatting and static checks pass.
- [ ] Type completeness remains at 100%.
- [ ] Zero Python runtime dependencies.
- [ ] Performance-sensitive changes benchmarked.
- [ ] Relevant documentation updated.
- [ ] Distribution builds verified for packaging changes.

Do not commit, push or publish releases unless requested.

**Be the fastest. Stay expressive. Ship everywhere.**
