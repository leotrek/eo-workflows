from pathlib import Path
from typing import Annotated, Callable

import typer
import yaml

from . import __version__
from .core.metadata import MODELS
from .core.validation import read_document, validate_workflow

app = typer.Typer(no_args_is_help=True, invoke_without_command=True)


@app.callback()
def main(version: Annotated[bool, typer.Option("--version", is_eager=True)] = False) -> None:
    if version:
        typer.echo(__version__)
        raise typer.Exit()


def command(kind: str, inspect: bool = False) -> Callable[[Path], None]:
    def run(path: Path) -> None:
        try:
            obj = (
                validate_workflow(path)
                if kind == "workflow"
                else MODELS[kind].model_validate(read_document(path))
            )
            typer.echo(
                obj.model_dump_json(indent=2, by_alias=True) if inspect else f"Valid {kind}: {path}"
            )
        except (ValueError, OSError, TypeError, yaml.YAMLError) as error:
            typer.echo(f"Invalid {kind}: {error}", err=True)
            raise typer.Exit(2) from error

    return run


for kind in MODELS:
    group = typer.Typer()
    group.command("validate")(command(kind))
    if kind in ("workflow", "component"):
        group.command("inspect")(command(kind, True))
    app.add_typer(group, name=kind)
