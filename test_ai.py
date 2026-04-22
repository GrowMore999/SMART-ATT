import cv2
import numpy as np
from face_utils import get_face_embedding

print("📷 Opening webcam...")
cap = cv2.VideoCapture(0)
ret, frame = cap.read()
cap.release()

if ret:
    print("🧠 Analyzing face... (This might take a minute to download models)")
    embedding = get_face_embedding(frame)
    
    if embedding is not None:
        print(f"✅ Success! Generated a vector of shape: {embedding.shape}")
        print(f"Here are the first 5 numbers of your face: {embedding[:5]}")
    else:
        print("❌ No face detected. Make sure you are looking at the camera.")
else:
    print("❌ Camera failed.")