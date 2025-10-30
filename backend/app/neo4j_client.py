from neo4j import AsyncGraphDatabase
import os
from typing import Optional

# Neo4j connection
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

driver = None


async def get_neo4j_client():
    """Get Neo4j driver instance"""
    global driver
    if driver is None:
        driver = AsyncGraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    return driver


async def init_neo4j():
    """Initialize Neo4j database with constraints and indexes"""
    try:
        driver = await get_neo4j_client()
        
        # Test connection
        async with driver.session() as session:
            await session.run("RETURN 1")
        
        # Create constraints and indexes
        async with driver.session() as session:
            # Create constraints
            await session.run("""
                CREATE CONSTRAINT entity_id IF NOT EXISTS
                FOR (e:Entity) REQUIRE e.entity_id IS UNIQUE
            """)
            
            await session.run("""
                CREATE CONSTRAINT account_id IF NOT EXISTS
                FOR (a:Account) REQUIRE a.account_id IS UNIQUE
            """)
            
            await session.run("""
                CREATE CONSTRAINT merchant_id IF NOT EXISTS
                FOR (m:Merchant) REQUIRE m.merchant_id IS UNIQUE
            """)
            
            await session.run("""
                CREATE CONSTRAINT customer_id IF NOT EXISTS
                FOR (c:Customer) REQUIRE c.customer_id IS UNIQUE
            """)
            
            # Create indexes
            await session.run("""
                CREATE INDEX transaction_id IF NOT EXISTS
                FOR (t:Transaction) ON (t.transaction_id)
            """)
            
            await session.run("""
                CREATE INDEX risk_score IF NOT EXISTS
                FOR (e:Entity) ON (e.risk_score)
            """)
        
        print("Neo4j initialized successfully!")
    except Exception as e:
        print(f"Warning: Neo4j initialization failed: {e}")
        print("App will continue but graph analytics features may not work.")

