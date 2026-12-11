import os
import sys
import tempfile
from dataclasses import dataclass
from importlib.resources.abc import Traversable
from pathlib import Path
from typing import Annotated

from cyclopts import App, Parameter
from rich.console import Console

from xiii_cli_core.config import Product
from xiii_cli_core.errors import CliError
from xiii_cli_core.render import render_json

console = Console()


@dataclass(frozen=True)
class CodingAgent:
    """A coding agent that reads skills from `<home or project>/<skills_dir>/`."""

    command: str
    display_name: str
    skills_dir: str


# Both read the same SKILL.md format (`name` and `description` frontmatter).
CODING_AGENTS = (
    CodingAgent("claude-code", "Claude Code", ".claude/skills"),
    CodingAgent("codex", "Codex", ".agents/skills"),
)


def register_skill_commands(app: App, product: Product) -> None:
    """`<agent> install|show` per coding agent for the skill an entrypoint ships.

    Not under `agent`: that group runs the workspace agent.
    """
    if product.skill is None:
        return
    for agent in CODING_AGENTS:
        _register_agent_commands(app, product, product.skill, agent)


def _register_agent_commands(
    app: App, product: Product, skill: Traversable, agent: CodingAgent
) -> None:
    group = app.command(
        App(
            name=agent.command,
            help=f"Set up {agent.display_name} to work with this CLI.",
        )
    )

    @group.command(
        help=f"Install the skill that teaches {agent.display_name} to use this CLI."
    )
    def install(
        *,
        project: Annotated[
            bool,
            Parameter(
                negative=(),
                help=(
                    f"Install into {agent.skills_dir}/ of the current directory, "
                    f"for everyone working in it, instead of ~/{agent.skills_dir}/."
                ),
            ),
        ] = False,
        force: Annotated[
            bool,
            Parameter(negative=(), help="Replace a skill file that was changed."),
        ] = False,
        json_output: Annotated[
            bool,
            Parameter(name="--json", negative=(), help="Print the result as JSON."),
        ] = False,
    ) -> None:
        base = Path.cwd() if project else Path.home()
        target = base / agent.skills_dir / product.name / "SKILL.md"
        status = install_skill(skill.read_text(encoding="utf-8"), target, force=force)
        if json_output:
            render_json({"status": status, "path": str(target)})
        else:
            console.print(f"[green]Skill {status}[/green]: {target}")

    @group.command
    def show() -> None:
        """Print the skill, for an agent that reads instructions from stdin."""
        # Verbatim: a Rich console would wrap lines at the terminal width.
        sys.stdout.write(skill.read_text(encoding="utf-8"))


def install_skill(content: str, target: Path, *, force: bool) -> str:
    """Write the skill atomically; never overwrite local edits without --force."""
    try:
        current = target.read_text(encoding="utf-8")
    except FileNotFoundError:
        current = None
    except OSError as exc:
        raise CliError(f"Could not read {target}: {exc}") from exc
    if current == content:
        return "unchanged"
    if current is not None and not force:
        raise CliError(f"{target} differs from this version's skill; pass --force")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary = tempfile.mkstemp(
            prefix=".SKILL.", suffix=".part", dir=target.parent
        )
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(content)
        os.replace(temporary, target)
    except OSError as exc:
        raise CliError(f"Could not write {target}: {exc}") from exc
    return "installed" if current is None else "updated"
