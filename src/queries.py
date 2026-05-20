

def get_book_full(driver, book_id: int):
    query = """
                MATCH (b:Book {id: $book_id})
                OPTIONAL MATCH (b)-[:WRITTEN_BY]->(a:Author)
                OPTIONAL MATCH (b)-[:BELONGS_TO]->(g:Genre)
                OPTIONAL MATCH (b)-[:EXPLORES]->(c:Concept)
                WITH b,
                     collect(DISTINCT a.name) AS authors,
                     collect(DISTINCT g.name) AS genres,
                     collect(DISTINCT c.name) AS concepts

                RETURN b {
                .id,
                .title,
                .synopsis,
                .year,
                .pages,
                authors: authors,
                genres: genres,
                concepts: concepts
                }

            """
    
    same_purpose_query = """
            MATCH (b:Book {id: $book_id})

            RETURN b {
            .id,
            .title,
            .synopsis,
            .year,
            .pages,
            authors: [(b)-[:WRITTEN_BY]->(a:Author) | a.name],
            genres: [(b)-[:BELONGS_TO]->(g:Genre) | g.name],
            concepts: [(b)-[:EXPLORES]->(c:Concept) | c.name]
            }
        """
    
    with driver.session() as session:
        result = session.run(same_purpose_query, book_id=book_id).single()
        return result[0] if result else None
    

def get_authors_with_multiple_genres(driver, min_genres: int = 2):
    query = """
                MATCH (a:Author)<-[:WRITTEN_BY]-(b:Book)-[:BELONGS_TO]->(g:Genre)
                WITH a,
                    count(DISTINCT g) AS genre_count
                WHERE genre_count >= $min_genres
                RETURN a.name AS author, genre_count
                ORDER BY genre_count DESC
            """
    with driver.session() as session:
        result = session.run(query, min_genres=min_genres).data()
        return result
    

def get_concept_neighborhood(driver, concept_name: str, depth: int = 1):
    query = """
        MATCH (start:Concept {name: $concept_name})
        MATCH (start)<-[:EXPLORES]-(b:Book)
        WITH start, collect(DISTINCT b {.id, .title, .year}) AS books

        MATCH (start)<-[:EXPLORES]-(b1:Book)-[:EXPLORES]->(neighbor:Concept)
        WHERE neighbor <> start
        WITH books, collect(DISTINCT neighbor) AS direct_neighbors

        RETURN books,
               [n IN direct_neighbors | n.name] AS neighbors
    """

    query_depth2 = """
        MATCH (start:Concept {name: $concept_name})
        MATCH (start)<-[:EXPLORES]-(b:Book)
        WITH start, collect(DISTINCT b {.id, .title, .year}) AS books

        MATCH (start)<-[:EXPLORES]-(b1:Book)-[:EXPLORES]->(n1:Concept)
        WHERE n1 <> start
        WITH start, books, collect(DISTINCT n1) AS d1

        UNWIND d1 AS n1
        MATCH (n1)<-[:EXPLORES]-(b2:Book)-[:EXPLORES]->(n2:Concept)
        WHERE n2 <> start

        WITH books,
             [n IN d1 | n.name] AS depth1_neighbors,
             collect(DISTINCT n2.name) AS depth2_neighbors

        RETURN books, depth1_neighbors, depth2_neighbors
    """

    with driver.session() as session:
        q = query_depth2 if depth >= 2 else query
        result = session.run(q, concept_name=concept_name).single()
        return result.data() if result else None
        
def get_similar_books_subgraph(driver, book_id: int):
    query = """
        MATCH (b:Book {id: $book_id})

        OPTIONAL MATCH (b)-[:WRITTEN_BY]->(a:Author)
        OPTIONAL MATCH (b)-[:BELONGS_TO]->(g:Genre)
        OPTIONAL MATCH (b)-[:EXPLORES]->(c:Concept)
        WITH b,
             collect(DISTINCT a.name) AS authors,
             collect(DISTINCT g.name) AS genres,
             collect(DISTINCT c.name) AS concepts

        // GET SIMILAR BOOKS
        OPTIONAL MATCH (b)-[r:SIMILAR_TO]-(similar:Book)

        // For each similar, get shared concepts
        OPTIONAL MATCH (similar)-[:EXPLORES]->(sc:Concept)<-[:EXPLORES]-(b)

        WITH b, authors, genres, concepts, similar, r,
             collect(DISTINCT sc.name) AS shared_concepts

        OPTIONAL MATCH (similar)-[:WRITTEN_BY]->(sa:Author)
        OPTIONAL MATCH (similar)-[:BELONGS_TO]->(sg:Genre)

        WITH b, authors, genres, concepts,
             similar, r, shared_concepts,
             collect(DISTINCT sa.name) AS similar_authors,
             collect(DISTINCT sg.name) AS similar_genres

        RETURN b { .id, .title, .synopsis, .year,
                   authors: authors,
                   genres: genres,
                   concepts: concepts
                 } AS book,
               collect(DISTINCT similar {
                   .id, .title, .year,
                   authors:        similar_authors,
                   genres:         similar_genres,
                   shared_concepts: shared_concepts,
                   similarity_score: r.shared_concepts
               }) AS similar_books
    """
    with driver.session() as session:
        result = session.run(query, book_id=book_id).single()
        return result.data() if result else None