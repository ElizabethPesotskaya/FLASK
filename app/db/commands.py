import click
from flask import current_app
from app.db.raw_connection import connect

from sqlalchemy.exc import SQLAlchemyError
from app.db.models import Base
from app.db.orm_connection import engine


@click.command('init-db')
def init_db_command():
    conn = connect()

    with conn.cursor() as cursor:
        with current_app.open_resource('db/schema.sql') as f:
            sql_commands = f.read().split(';')
            for command in sql_commands:
                if command.strip():
                    cursor.execute(command)
    conn.commit()
    click.echo('Initialized the database...')


@click.command('init-db-orm')
def init_db_orm_command():
    try:
        from . import models
        Base.metadata.create_all(bind=engine)
        click.echo('Initialized the database ORM...')
    except SQLAlchemyError as e:
        click.echo(f'Error: {e}')


def initialize_command(app):
    app.cli.add_command(init_db_command)
    app.cli.add_command(init_db_orm_command)
