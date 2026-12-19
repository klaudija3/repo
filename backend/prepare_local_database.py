"""Copy a locally imported catalogue into a PostgreSQL database for the backend."""

import argparse
from uuid import UUID

from sqlalchemy import MetaData, Table, create_engine, func, select
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID, insert
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError

from config import config_dict, get_sqlalchemy_uri
from models import Base


CATALOGUE_TABLES = (
    "languages",
    "publishers",
    "suppliers",
    "categories",
    "books",
    "book_translations",
    "book_images",
    "book_image_translations",
)


def copy_catalogue(source, target):
    source_metadata = MetaData()
    with source.connect() as original, target.begin() as destination:
        Base.metadata.create_all(destination)
        for name in CATALOGUE_TABLES:
            incoming = Table(name, source_metadata, autoload_with=original)
            outgoing = Base.metadata.tables[name]
            columns = [column for column in outgoing.columns if column.name in incoming.c]
            uuid_columns = [column.name for column in columns if isinstance(column.type, PostgreSQLUUID)]
            query = select(*(incoming.c[column.name] for column in columns))
            rows = []
            for record in original.execute(query).mappings():
                row = dict(record)
                for key in uuid_columns:
                    if isinstance(row[key], int):
                        row[key] = UUID(int=row[key])
                rows.append(row)
            if rows:
                statement = insert(outgoing).on_conflict_do_nothing(
                    index_elements=list(outgoing.primary_key.columns)
                )
                if name == "categories":
                    # Check parent references after inserting the entire hierarchy.
                    destination.execute(statement.values(rows))
                else:
                    destination.execute(statement, rows)

        return destination.scalar(select(func.count()).select_from(Base.metadata.tables["books"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="Name of an existing backend database on the same PostgreSQL server")
    args = parser.parse_args()
    config = config_dict["development"]
    source_url = make_url(get_sqlalchemy_uri(config))
    if source_url.get_backend_name() != "postgresql" or source_url.database == args.target:
        parser.error("Configure a PostgreSQL source and choose a different target database.")

    source = create_engine(source_url)
    target = create_engine(source_url.set(database=args.target))
    try:
        count = copy_catalogue(source, target)
    except SQLAlchemyError as error:
        cause = getattr(error, "orig", error)
        message = str(cause).splitlines()[0]
        parser.exit(1, f"Catalogue setup failed: {message}\n")
    finally:
        source.dispose()
        target.dispose()
    print(f"Database {args.target}: {count} books.")


if __name__ == "__main__":
    main()
