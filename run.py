"""DataReplicator CLI entry point.

New (typer) command structure:
    workspace list|validate|new|delete|restore
    entity    list|new
    load      full|incremental|monthly|unit
    logs      errors

Legacy (argparse) syntax (auto-fallback):
    python run.py --params +table biMktNaz/<entity> +truncate True
    → dispatches to legacy/run.py with FALLBACK warning
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def _is_legacy_syntax(argv: list[str]) -> bool:
    return "--params" in argv


def _run_legacy() -> None:
    print("[FALLBACK] sintaxe legacy detectada — executando via legacy/run.py", flush=True)
    legacy_path = str(Path(__file__).resolve().parent / "legacy")
    if legacy_path not in sys.path:
        sys.path.insert(0, legacy_path)
    from legacy.run import main as legacy_main
    legacy_main()


def build_app():
    """Assemble the typer CLI app. No side effects — safe to import for tests."""
    import typer

    from src.interfaces.cli.groups.workspace import app as workspace_app
    from src.interfaces.cli.groups.entity import app as entity_app
    from src.interfaces.cli.groups.logs import app as logs_app
    from src.interfaces.cli.commands.load import app as load_app

    app = typer.Typer(help="DataReplicator — engine ETL declarativa", no_args_is_help=True)
    app.add_typer(workspace_app, name="workspace", help="Gerencia workspaces (list, validate, new, delete, restore)")
    app.add_typer(entity_app, name="entity", help="Gerencia entidades (list, new)")
    app.add_typer(load_app, name="load", help="Executa processos ETL (full, incremental, monthly, unit)")
    app.add_typer(logs_app, name="logs", help="Inspeciona logs (errors)")
    return app


app = build_app()


def main() -> None:
    if _is_legacy_syntax(sys.argv):
        _run_legacy()
        return

    from src.engine.workspace.bootstrap import bootstrap

    bootstrap()
    app()


if __name__ == "__main__":
    main()
