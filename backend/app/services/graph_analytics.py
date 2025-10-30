from typing import Dict, List
from datetime import datetime
from neo4j import AsyncGraphDatabase
import json

class GraphAnalyticsService:
    """Service for graph analytics operations"""
    
    def __init__(self, neo4j_driver):
        self.driver = neo4j_driver
    
    async def analyze_entity_relationships(
        self,
        entity_id: str,
        entity_type: str,
        depth: int = 2
    ) -> Dict:
        """Analyze entity relationships in graph"""
        async with self.driver.session() as session:
            # Find entity and related entities
            query = f"""
            MATCH (e:Entity {{entity_id: $entity_id}})
            MATCH path = (e)-[*1..{depth}]-(related)
            RETURN DISTINCT related, length(path) as distance
            ORDER BY distance
            LIMIT 50
            """
            
            result = await session.run(query, entity_id=entity_id)
            related_entities = []
            
            async for record in result:
                related_entities.append({
                    "entity_id": record["related"].get("entity_id"),
                    "entity_type": record["related"].get("type", "unknown"),
                    "distance": record["distance"]
                })
            
            # Detect suspicious patterns
            suspicious_patterns = await self._detect_patterns(entity_id, session)
            
            # Calculate network metrics
            network_metrics = await self._calculate_network_metrics(entity_id, session)
            
            # Calculate risk score based on relationships
            risk_score = self._calculate_relationship_risk(related_entities, suspicious_patterns)
            
            return {
                "related_entities": related_entities,
                "suspicious_patterns": suspicious_patterns,
                "risk_score": risk_score,
                "network_metrics": network_metrics
            }
    
    async def _detect_patterns(self, entity_id: str, session) -> List[str]:
        """Detect suspicious patterns"""
        patterns = []
        
        # Check for circular transactions
        circular_query = """
        MATCH (e:Entity {entity_id: $entity_id})-[:TRANSACTED_WITH]->(n1)-[:TRANSACTED_WITH]->(n2)-[:TRANSACTED_WITH]->(e)
        RETURN count(*) as circular_count
        """
        
        result = await session.run(circular_query, entity_id=entity_id)
        async for record in result:
            if record["circular_count"] > 0:
                patterns.append("Circular transaction pattern detected")
        
        # Check for rapid transactions
        rapid_query = """
        MATCH (e:Entity {entity_id: $entity_id})-[:TRANSACTED_WITH]->(related)
        WITH related, count(*) as tx_count
        WHERE tx_count > 10
        RETURN count(*) as rapid_count
        """
        
        result = await session.run(rapid_query, entity_id=entity_id)
        async for record in result:
            if record["rapid_count"] > 0:
                patterns.append("Rapid transaction pattern detected")
        
        # Check for high-risk connections
        high_risk_query = """
        MATCH (e:Entity {entity_id: $entity_id})-[:CONNECTED_TO]->(related)
        WHERE related.risk_score > 0.7
        RETURN count(*) as high_risk_count
        """
        
        result = await session.run(high_risk_query, entity_id=entity_id)
        async for record in result:
            if record["high_risk_count"] > 0:
                patterns.append("Connected to high-risk entities")
        
        return patterns
    
    async def _calculate_network_metrics(self, entity_id: str, session) -> Dict:
        """Calculate network metrics"""
        # Get degree (number of connections)
        degree_query = """
        MATCH (e:Entity {entity_id: $entity_id})-[r]-()
        RETURN count(r) as degree
        """
        
        result = await session.run(degree_query, entity_id=entity_id)
        degree = 0
        async for record in result:
            degree = record["degree"]
        
        return {
            "degree": degree,
            "connections": degree,
            "centrality": min(degree / 100, 1.0)  # Normalized centrality
        }
    
    def _calculate_relationship_risk(
        self,
        related_entities: List[Dict],
        suspicious_patterns: List[str]
    ) -> float:
        """Calculate risk score based on relationships"""
        base_risk = 0.3
        
        # Increase risk based on number of connections
        if len(related_entities) > 50:
            base_risk += 0.2
        
        # Increase risk based on suspicious patterns
        base_risk += len(suspicious_patterns) * 0.15
        
        return min(base_risk, 1.0)
    
    async def get_visualization_data(self, entity_id: str, depth: int = 2) -> Dict:
        """Get graph visualization data"""
        async with self.driver.session() as session:
            query = f"""
            MATCH path = (e:Entity {{entity_id: $entity_id}})-[*1..{depth}]-(related)
            RETURN e, related, relationships(path) as rels
            LIMIT 100
            """
            
            result = await session.run(query, entity_id=entity_id)
            nodes = []
            edges = []
            
            async for record in result:
                entity = record["e"]
                related = record["related"]
                rels = record["rels"]
                
                nodes.append({
                    "id": entity.get("entity_id"),
                    "label": entity.get("entity_id"),
                    "type": entity.get("type", "entity")
                })
                
                nodes.append({
                    "id": related.get("entity_id"),
                    "label": related.get("entity_id"),
                    "type": related.get("type", "entity")
                })
                
                for rel in rels:
                    edges.append({
                        "source": entity.get("entity_id"),
                        "target": related.get("entity_id"),
                        "type": rel.type
                    })
            
            return {
                "nodes": list({node["id"]: node for node in nodes}.values()),
                "edges": edges
            }
    
    async def detect_fraud_rings(self, min_entities: int = 3) -> List[Dict]:
        """Detect fraud rings"""
        async with self.driver.session() as session:
            # Find strongly connected components
            query = """
            MATCH (e1:Entity)-[:TRANSACTED_WITH]->(e2:Entity)-[:TRANSACTED_WITH]->(e3:Entity)-[:TRANSACTED_WITH]->(e1)
            WHERE e1.entity_id <> e2.entity_id AND e2.entity_id <> e3.entity_id
            RETURN collect(DISTINCT e1.entity_id) + collect(DISTINCT e2.entity_id) + collect(DISTINCT e3.entity_id) as entities
            """
            
            result = await session.run(query)
            rings = []
            
            async for record in result:
                entities = list(set(record["entities"]))
                if len(entities) >= min_entities:
                    rings.append({
                        "ring_id": f"ring_{len(rings)}",
                        "entities": entities,
                        "pattern_type": "circular_transactions",
                        "description": f"Circular transaction pattern involving {len(entities)} entities",
                        "risk_level": "high"
                    })
            
            return rings
    
    async def get_suspicious_patterns(self, entity_id: str) -> List[str]:
        """Get suspicious patterns for an entity"""
        async with self.driver.session() as session:
            return await self._detect_patterns(entity_id, session)

