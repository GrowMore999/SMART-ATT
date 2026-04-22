import qdrant_client
from qdrant_client.http import models
import numpy as np
import uuid

# 1. Initialize Database
client = qdrant_client.QdrantClient(path="student_db") 
collection_name = "faces"

def init_db():
    if not client.collection_exists(collection_name):
        client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(
                size=512, 
                distance=models.Distance.COSINE
            )
        )
        print(f"✅ Collection '{collection_name}' created!")

def add_student(real_id, name, vector):
    """
    Saves a student.
    - real_id: The text ID (e.g., 'ENG23DS0099')
    - We generate a UUID from this text because Qdrant requires UUID/Int IDs.
    """
    # Generate a unique UUID based on the text ID
    qdrant_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, real_id))
    
    client.upsert(
        collection_name=collection_name,
        points=[
            models.PointStruct(
                id=qdrant_id, 
                vector=vector.tolist(),
                # We store the "Real ID" in the payload to retrieve it later
                payload={"name": name, "real_id": real_id} 
            )
        ]
    )
    print(f"✅ Student {name} ({real_id}) saved!")

def search_student(vector):
    results = client.query_points(
        collection_name=collection_name,
        query=vector.tolist(),
        limit=1
    ).points
    
    if results:
        best_match = results[0]
        if best_match.score > 0.5: 
            # Return Name, Real ID, and Score
            info = best_match.payload
            return info["name"], info["real_id"], best_match.score
    
    return None, None, 0.0

init_db()