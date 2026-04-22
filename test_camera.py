import cv2
# import insightface  <-- Commented out until we fix the installation
import numpy as np

# print(f"✅ InsightFace Version: {insightface.__version__}") <-- Commented out
print(f"✅ NumPy Version: {np.__version__}")
print(f"✅ OpenCV Version: {cv2.__version__}")

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Error: Could not open webcam.")
else:
    print("✅ Webcam detected! Press 'q' to exit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow('Camera Test', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()