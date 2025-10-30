import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.neo4j_client import init_neo4j
import asyncio

async def initialize_neo4j():
    """Initialize Neo4j database"""
    print("Initializing Neo4j database...")
    await init_neo4j()
    print("Neo4j database initialized successfully!")

if __name__ == "__main__":
    asyncio.run(initialize_neo4j())

