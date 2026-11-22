"""The product the tests hand the core, one per surface.

A snapshot of Nulara's generated manifest stands in for a real product, so the
suite exercises the shapes a backend actually produces and does not move when a
product's API does. `main` is what an entrypoint package wires up.
"""

from dataclasses import replace
from pathlib import Path

from xiii_cli_core.config import Product, Surface
from xiii_cli_core.main import build_app, run

FIXTURES = Path(__file__).parent / "fixtures"

NULARA = Product(
    name="nulara",
    display_name="Nulara",
    api_url="https://api.nulara.de/v1/app",
    oauth_client_id="nulara-cli",
    manifest=FIXTURES / "spec.json",
    version="0.0.0-test",
    skill=FIXTURES / "SKILL.md",
)
# What a development entrypoint hands the core: the same product, local API.
NULARA_DEV = replace(NULARA, api_url="http://localhost:5710/v1/app")


def main() -> None:
    run(lambda: build_app(NULARA, Surface.CUSTOMER))
