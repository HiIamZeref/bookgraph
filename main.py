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
    # Milestone 2
    # with open("data/books.json", "r") as f:
    #     books = json.load(f)
    # ingest_books(driver, books)
    # link_similar_books(driver)
    # print("Books ingested successfully!")


    #Milestone 3: Querying the graph
    from src.queries import get_book_full, get_authors_with_multiple_genres

    # book_id = "1"
    # book_info = get_book_full(driver, book_id)
    # print(f"Book info for book ID {book_id}:")
    # print(json.dumps(book_info, indent=2))

    # Get authors with multiple genres
    # authors = get_authors_with_multiple_genres(driver, min_genres=2)
    # print("Authors with multiple genres:")
    # for author in authors:
    #     print(f"- {author['author']}: {author['genre_count']} genres")

    # Get concept neighborhood
    # from src.queries import get_concept_neighborhood
    # concept_name = "totalitarianism"
    # neighborhood = get_concept_neighborhood(driver, concept_name, depth=2)
    # print(f"Neighborhood for concept '{concept_name}':")
    # print(json.dumps(neighborhood, indent=2))

    # Get similar books for a given book
    from src.queries import get_similar_books_subgraph
    book_id = 11
    similar_books = get_similar_books_subgraph(driver, book_id)
    print(f"Similar books for book ID {book_id}:")
    print(json.dumps(similar_books, indent=2))

if __name__ == "__main__":
    main()
