from neo4j import GraphDatabase


def test_connection(URI: str, AUTH: tuple):
    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        driver.verify_connectivity()
        print("Connection to Neo4j successful!")


def get_driver(URI: str, AUTH: tuple):
    return GraphDatabase.driver(URI, auth=AUTH)
