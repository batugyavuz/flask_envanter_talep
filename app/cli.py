import click
from flask.cli import with_appcontext
from app.extensions import db
from app.seed import seed_data

def register_commands(app):
    @app.cli.command('seed-db')
    @with_appcontext
    def seed_db_command():
        """Seeds the database with default records."""
        seed_data()
        click.echo('Database seeded successfully.')
