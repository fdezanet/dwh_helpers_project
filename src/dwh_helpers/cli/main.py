import typer
from toggl.cli.gcal_cli import app as gcal_app
from toggl.cli.sleep_cli import app as slp_app
from toggl.cli.toggl_cli import app as tgl_app

app = typer.Typer(name="run", help="Unified runner for toggl-related apps")
app.add_typer(tgl_app, name="toogl")
app.add_typer(gcal_app, name="gcal")
app.add_typer(slp_app, name="sleep")
