from datetime import date

import typer

app = typer.Typer(help="DWH Helpers CLI")


@app.command("load")
def load_data(
    year: int = typer.Option(
        date.today().year,
        "--year",
        "-y",
        help="Year to download time entries for.",
    ),
) -> None:
    """Download time entries from Toggl Track API for a given year."""
    from toggl.backends.toggl_backend import download_time_entries

    download_time_entries(year)
    return None


@app.command()
def process():
    """Process raw time entries into cleaned datasets."""
    from toggl.backends.toggl_backend import process_toggl_data

    process_toggl_data()


@app.command()
def aggregate():
    """Aggregate processed Toggl data for reporting."""
    from toggl.backends.toggl_backend import aggregate_toggl_data

    aggregate_toggl_data()
