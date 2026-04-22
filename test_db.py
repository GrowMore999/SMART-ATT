import numpy as np
from db_utils import add_student, search_student

# 1. Create a "Fake" Face Vector (512 random numbers)
# In reality, this comes from the camera, but we are testing the DB now.
fake_vector = np.random.rand(512).astype('float32')

# 2. Save it as "Student 101: Rahul"
print("💾 Saving Rahul...")
add_student(101, "Rahul", fake_vector)

# 3. Try to find him using the SAME vector
print("🔍 Searching...")
name, score = search_student(fake_vector)

if name:
    print(f"✅ Found: {name} with confidence {score:.4f}")
else:
    print("❌ Student not found.")