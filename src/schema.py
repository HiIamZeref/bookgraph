from src.connection import get_driver


def create_schema(driver):
    with driver.session() as session:
        # Creating Book schema
        session.run(
            "CREATE CONSTRAINT book_id IF NOT EXISTS "
            "FOR (b:Book) REQUIRE b.id IS UNIQUE"
        )
        session.run(
            "CREATE FULLTEXT INDEX book_text_search IF NOT EXISTS "
            "FOR (b:Book) ON EACH [b.title, b.synopsis]"
        )
        session.run("""
                    
                    CREATE VECTOR INDEX book_embedding IF NOT EXISTS 
                    FOR (b:Book) ON (b.embedding) 
                    OPTIONS { 
                        indexConfig: { 
                            `vector.dimensions`: 1536, 
                            `vector.similarity_function`: 'cosine' 
                    } 
                }
            
                    """)

        session.run(
            "CREATE CONSTRAINT author_id IF NOT EXISTS FOR (a:Author) REQUIRE a.id IS UNIQUE"
        )
        session.run(
            "CREATE CONSTRAINT genre_name IF NOT EXISTS FOR (g:Genre) REQUIRE g.name IS UNIQUE"
        )
        print("Schema created successfully!")
