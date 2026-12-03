import io
import logging
import os
import sys

import click

from fixforme._version import VERSION
from fixforme.cli.audit import audit, findings
from fixforme.cli.author import author
from fixforme.cli.compare import compare
from fixforme.cli.init import init, load_dotenv_file
from fixforme.cli.list_cmd import list_group
from fixforme.cli.policy_lab import policy_lab
from fixforme.cli.pro_offer import offer
from fixforme.cli.run import run
from fixforme.cli.scaffold import install
from fixforme.cli.setup_cmd import setup
from fixforme.cli.traces import traces
from fixforme.cli.trajectory import trajectory
from fixforme.cli.validate import validate
from fixforme.cli.windtunnel import windtunnel


@click.group()
@click.version_option(version=VERSION, prog_name="fixforme")
def fixforme_cli() -> None:
    pass


fixforme_cli.add_command(setup)
fixforme_cli.add_command(init)
fixforme_cli.add_command(install)
fixforme_cli.add_command(author)
fixforme_cli.add_command(run)
fixforme_cli.add_command(offer)
fixforme_cli.add_command(audit)
fixforme_cli.add_command(findings)
fixforme_cli.add_command(list_group, name="list")
fixforme_cli.add_command(validate)
fixforme_cli.add_command(compare)
fixforme_cli.add_command(trajectory)
fixforme_cli.add_command(traces)
fixforme_cli.add_command(policy_lab)
fixforme_cli.add_command(windtunnel)


def _ensure_printable_output() -> None:
    """Never crash on a character the console can't show. Windows pipes default to the ANSI code
    page, so there stdout and stderr switch to UTF-8; any other non-UTF-8 stream keeps its
    encoding and prints `?` for what it lacks, instead of losing the run at the scorecard."""
    for stream in (sys.stdout, sys.stderr):
        encoding = (getattr(stream, "encoding", None) or "").lower().replace("-", "")
        if encoding == "utf8" or not isinstance(stream, io.TextIOWrapper):
            continue
        if sys.platform == "win32":
            stream.reconfigure(encoding="utf-8", errors="replace")
        else:
            stream.reconfigure(errors="replace")


class _CleanFormatter(logging.Formatter):
    """One-line log formatter that hides Python tracebacks unless in debug mode."""

    def __init__(self, show_tracebacks: bool) -> None:
        super().__init__("%(message)s")
        self._show_tracebacks = show_tracebacks

    def format(self, record: logging.LogRecord) -> str:
        if not self._show_tracebacks and (record.exc_info or record.stack_info):
            record = logging.makeLogRecord(record.__dict__)
            record.exc_info = None
            record.exc_text = None
            record.stack_info = None
        return super().format(record)


def _configure_cli_logging() -> None:
    """Install a clean console handler so runs aren't buried in tracebacks."""
    debug = bool(os.environ.get("FIXFORME_DEBUG") or os.environ.get("FIXFORME_VERBOSE"))
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(_CleanFormatter(show_tracebacks=debug))
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(logging.DEBUG if debug else logging.WARNING)


def main() -> None:
    _ensure_printable_output()
    loaded = load_dotenv_file()
    _configure_cli_logging()
    if loaded:
        click.echo(
            click.style(
                f"Loaded {len(loaded)} key(s) from .env: {', '.join(loaded)}", dim=True
            ),
            err=True,
        )
    fixforme_cli()


if __name__ == "__main__":
    main()
