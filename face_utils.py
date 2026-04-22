import cv2
import numpy as np
import insightface
from insightface.app import FaceAnalysis

# Initialize the AI Model
app = FaceAnalysis(name='buffalo_l', providers=['CPUExecutionProvider'])
app.prepare(ctx_id=0, det_size=(640, 640))

def get_face_embeddings(image):
    """
    [Multi-Face Mode]
    Detects ALL faces in the image and returns a list of (embedding, bbox).
    Used for Live Attendance.
    """
    faces = app.get(image)
    
    if not faces:
        return [] # Return empty list if no faces found
    
    results = []
    for face in faces:
        # Return embedding AND the box coordinates
        results.append((face.embedding, face.bbox))
        
    return results

def get_face_embedding(image):
    """
    [Single-Face Mode]
    Returns just the embedding of the first face found.
    Used for Registration (Legacy support).
    """
    results = get_face_embeddings(image)
    if results:
        # Return just the embedding part of the first face
        return results[0][0]
    return None