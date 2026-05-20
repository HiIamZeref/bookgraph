import os

from src.connection import test_connection, get_driver
from src.schema import create_schema
from src.ingest import ingest_books, link_similar_books
from dotenv import load_dotenv

import json

load_dotenv()


def main():
    print("Hello from bookgraph!")

    print("Testing connection to Neo4j...")

    URI = "bolt://localhost:7687"
    AUTH = ("neo4j", os.getenv("DB_PASSWORD"))
    test_connection(URI, AUTH)

    driver = get_driver(URI, AUTH)
    print("Driver obtained successfully!")

    # Create schema
    create_schema(driver)

    # Show all contraints and indexes
    # Milestone 1
    # with driver.session() as session:
    #     constraints = session.run("SHOW CONSTRAINTS").data()
    #     indexes = session.run("SHOW INDEXES").data()
    #     print("Constraints:")
    #     for constraint in constraints:
    #         print(constraint)
    #     print("\nIndexes:")
    #     for index in indexes:
    #         print(index)

    # Ingest books
    with open("data/books.json", "r") as f:
        books = json.load(f)
    ingest_books(driver, books)
    link_similar_books(driver)
    print("Books ingested successfully!")




if __name__ == "__main__":
    main()
