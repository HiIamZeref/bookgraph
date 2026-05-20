def ingest_books(driver, books: list[dict]):
    query = """
                UNWIND $books AS book

                // Book info
                MERGE (b:Book {id: book.id})
                ON CREATE SET 
                    b.title = book.title, 
                    b.synopsis = book.synopsis,
                    b.year = book.year,
                    b.pages = book.pages

                // AUTHORS
                WITH b, book
                UNWIND book.authors AS author_name
                MERGE (a:Author {id: toLower(replace(author_name, " ", "_"))})
                ON CREATE SET a.name = author_name
                MERGE (b)-[:WRITTEN_BY]->(a)

                // GENRES
                WITH b, book
                UNWIND book.genres as genre_name
                MERGE (g:Genre {id: genre_name})
                ON CREATE SET g.name = genre_name
                MERGE (b)-[:BELONGS_TO]->(g)

                // Concepts
                WITH b, book
                UNWIND book.concepts as concept_name
                MERGE (c:Concept {id: concept_name})
                ON CREATE SET c.name = concept_name
                MERGE (b)-[:EXPLORES]->(c)
            """
    with driver.session() as session:
        session.run(query, books=books)


def link_similar_books(driver):
    query = """
                MATCH (b1: Book)-[:EXPLORES]->(c:Concept)<-[:EXPLORES]-(b2:Book)
                WHERE b1.id < b2.id
                WITH b1, b2, count(c) AS shared_concepts
                WHERE shared_concepts >= 2
                MERGE (b1)-[r:SIMILAR_TO]->(b2)
                SET r.shared_concepts = shared_concepts
            """
    with driver.session() as session:
        session.run(query)


