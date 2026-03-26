import click
from pathlib import Path

from fhir2sql.database import init_db, get_session, reset_db, get_table_counts


@click.group()
def main():
    pass


@main.command()
@click.option("--folder", type=click.Path(exists=True), default="data", help="Folder containing FHIR bundle JSON files")
@click.option("--db", type=click.Path(), default="fhir.db", help="SQLite database file path")
def import_bundles(folder: str, db: str):
    from fhir2sql.parsers.processor import process_bundle

    click.echo(f"Initializing database: {db}")
    init_db(db)

    folder_path = Path(folder)
    json_files = list(folder_path.glob("*.json"))

    if not json_files:
        click.echo(f"No JSON files found in {folder}")
        return

    click.echo(f"Found {len(json_files)} bundle file(s)")

    session = get_session()
    total_counts = {
        "patients": 0,
        "encounters": 0,
        "conditions": 0,
        "observations": 0,
        "medication_requests": 0,
        "allergy_intolerances": 0,
        "procedures": 0,
    }

    try:
        for json_file in json_files:
            click.echo(f"Processing: {json_file.name}")
            counts = process_bundle(session, json_file)
            for key, value in counts.items():
                total_counts[key] += value
            click.echo(f"  -> {sum(counts.values())} records processed")

        click.echo("\nImport complete!")
        click.echo("Summary:")
        for resource_type, count in total_counts.items():
            click.echo(f"  {resource_type}: {count}")
    except Exception as e:
        session.rollback()
        click.echo(f"Error during import: {e}")
        raise
    finally:
        session.close()


@main.command()
@click.option("--db", type=click.Path(exists=True), default="fhir.db", help="SQLite database file path")
def stats(db: str):
    init_db(db)
    session = get_session()
    try:
        counts = get_table_counts(session)
        click.echo("Database Statistics:")
        for resource_type, count in counts.items():
            click.echo(f"  {resource_type}: {count}")
    finally:
        session.close()


@main.command()
@click.option("--db", type=click.Path(), default="fhir.db", help="SQLite database file path")
@click.option("--yes", is_flag=True, help="Skip confirmation prompt")
def reset(db: str, yes: bool):
    if not yes:
        if not click.confirm(f"This will delete the database at {db}. Continue?"):
            click.echo("Aborted.")
            return

    reset_db(db)
    click.echo(f"Database reset: {db}")


if __name__ == "__main__":
    main()
