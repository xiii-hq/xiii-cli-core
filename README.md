# xiii-cli-core

The product-neutral core of the XIII product command-line tools: browser and
device login with keyring storage, workspaces, the typed commands generated
from a product's OpenAPI document, the raw `api` escape hatch, `agent run`,
`describe`, `doctor` and the skill installer for Claude Code and Codex.

This package has no command of its own; it is installed with a product CLI.

## Entrypoints

A product package builds a `Product` and hands it to the core; nothing in the
core knows which products exist:

```python
from importlib.metadata import version
from importlib.resources import files

from xiii_cli_core.config import Product, Surface
from xiii_cli_core.main import build_app, run

PRODUCT = Product(
    name="example",
    display_name="Example",
    api_url="https://api.example.com/v1/app",
    oauth_client_id="example-cli",
    manifest=files(__name__).joinpath("spec.json"),
    version=version("example"),
    skill=files(__name__).joinpath("skill/SKILL.md"),
)


def main() -> None:
    run(lambda: build_app(PRODUCT, Surface.CUSTOMER))
```

`name` names the command, its environment variables (`EXAMPLE_API_URL`,
`EXAMPLE_API_TOKEN`, `EXAMPLE_WORKSPACE`, `EXAMPLE_TIMEOUT`), the keyring service
(`example-cli`), the state directory (`~/.config/example/`) and the project file
(`.example.toml`). The manifest is written by
`xiii_cli_core.openapi.write_command_manifest` from the app API's OpenAPI
document. The exit codes and the JSON error shape are a public contract,
listed in `xiii_cli_core.errors` and in each product's README.

## Development

```console
uv sync --locked
uv run pytest --cov=xiii_cli_core
uv run ruff check && uv run ruff format --check && uv run pyright
```

The tests hand the core a product whose manifest is a snapshot of a real
product's (`tests/fixtures/spec.json`), so they exercise the shapes a real backend
produces and do not move when a product's API does.

A release is a GitHub release whose tag is `v<version>` from `pyproject.toml`;
`.github/workflows/publish.yml` builds, verifies and publishes it to PyPI with
an attestation. A product package pins a compatible range (`>=0.1,<0.2`), so a
breaking change raises the minor version while the major one is 0.

## License

[Apache-2.0](LICENSE)
