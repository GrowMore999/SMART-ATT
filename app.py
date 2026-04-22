import streamlit as st
import cv2
import numpy as np
import pandas as pd
from datetime import datetime
import os
from face_utils import get_face_embedding, get_face_embeddings
from db_utils import add_student, search_student

# --- CONFIGURATION ---
ATTENDANCE_FILE = "attendance_log.csv"

if not os.path.exists(ATTENDANCE_FILE):
    df = pd.DataFrame(columns=["Student ID", "Name", "Subject", "Time", "Date"])
    df.to_csv(ATTENDANCE_FILE, index=False)

# --- UI DESIGN ---
st.set_page_config(page_title="University Attendance Portal", page_icon="🎓", layout="wide")

st.markdown("""
    <style>
    .main-header {
        background-color: #002D62; 
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 20px;
    }
    </style>
    <div class="main-header">
        <h1>🎓 Smart Campus Attendance System</h1>
        <p>Department of Computer Science & Engineering</p>
    </div>
""", unsafe_allow_html=True)

# --- HELPER: DETECT AVAILABLE CAMERAS ---
@st.cache_resource
def get_available_cameras():
    """
    Scans for available cameras (indices 0 to 3).
    Returns a dictionary of {Name: Index}.
    """
    cameras = {}
    # Try indices 0, 1, 2, 3
    for i in range(4):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW) # CAP_DSHOW is faster on Windows
        if cap.isOpened():
            cameras[f"Camera {i} (Detected)"] = i
            cap.release()
    
    return cameras

# --- HELPER: MARK ATTENDANCE ---
def mark_attendance(student_id, name, subject):
    try:
        df = pd.read_csv(ATTENDANCE_FILE)
    except:
        df = pd.DataFrame(columns=["Student ID", "Name", "Subject", "Time", "Date"])

    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")

    condition = (
        (df["Student ID"] == student_id) & 
        (df["Date"] == date_str) & 
        (df["Subject"] == subject)
    )
    
    if df[condition].empty:
        new_record = pd.DataFrame({
            "Student ID": [student_id],
            "Name": [name],
            "Subject": [subject],
            "Time": [time_str],
            "Date": [date_str]
        })
        df = pd.concat([df, new_record], ignore_index=True)
        df.to_csv(ATTENDANCE_FILE, index=False)
        st.toast(f"✅ Marked: {name}", icon="🎓")

# --- SIDEBAR ---
st.sidebar.title("📌 Navigation")
menu = ["Dashboard", "Register Student", "Live Attendance"]
choice = st.sidebar.radio("Go to:", menu)

# --- 1. DASHBOARD ---
if choice == "Dashboard":
    st.subheader("📊 Class Attendance Report")
    if os.path.exists(ATTENDANCE_FILE):
        df = pd.read_csv(ATTENDANCE_FILE)
        if not df.empty:
            df = df.sort_values(by=["Date", "Subject", "Student ID"], ascending=[False, True, True])
            df.insert(0, 'Serial No.', range(1, 1 + len(df)))
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button("📥 Download Report", df.to_csv(index=False).encode('utf-8'), "attendance.csv", "text/csv")
        else:
            st.info("No records found.")

# --- 2. REGISTER STUDENT ---
elif choice == "Register Student":
    st.subheader("📝 New Student Registration")
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Full Name")
    with col2:
        student_id = st.text_input("Student ID (e.g., ENG23DS0099)")
    
    img_file = st.camera_input("Capture Student Photo")
    
    if img_file is not None and st.button("💾 Save to Database"):
        if not name or not student_id:
            st.error("⚠️ Fill in Name and ID.")
        else:
            bytes_data = img_file.getvalue()
            cv2_img = cv2.imdecode(np.frombuffer(bytes_data, np.uint8), cv2.IMREAD_COLOR)
            embedding = get_face_embedding(cv2_img)
            
            if embedding is not None:
                add_student(student_id, name, embedding)
                st.success(f"✅ Registered: {name}")
            else:
                st.error("❌ No face detected.")

# --- 3. LIVE ATTENDANCE (GOOGLE MEET STYLE) ---
elif choice == "Live Attendance":
    st.subheader("👁️ Live Classroom Monitoring")
    
    # --- CAMERA SOURCE SELECTOR ---
    st.sidebar.markdown("---")
    st.sidebar.subheader("🎥 Camera Source")
    
    # 1. Get List of Detected Cameras
    detected_cams = get_available_cameras()
    
    # 2. Add "Custom URL" option for your DroidCam/CCTV
    cam_options = list(detected_cams.keys())
    cam_options.append("IP Camera / CCTV (URL)")
    
    selected_cam = st.sidebar.selectbox("Select Camera", cam_options)
    
    final_source = 0 # Default
    
    if selected_cam == "IP Camera / CCTV (URL)":
        final_source = st.sidebar.text_input("Enter Camera URL", "http://192.168.1.5:4747/video")
    else:
        # Use the index from the dictionary (0, 1, 2, etc.)
        final_source = detected_cams[selected_cam]

    # PTZ Controls
    zoom = st.sidebar.slider("Zoom Level", 1.0, 3.0, 1.0, 0.1)
    pan_x, pan_y = 0, 0
    if zoom > 1.0:
        pan_x = st.sidebar.slider("Pan Horizontal", -100, 100, 0, 5)
        pan_y = st.sidebar.slider("Pan Vertical", -100, 100, 0, 5)

    subject = st.sidebar.text_input("📚 Subject Code", value="CS-101")
    run = st.sidebar.checkbox("Start Camera")
    frame_placeholder = st.empty()
    
    if run:
        cap = cv2.VideoCapture(final_source)
        
        while run:
            ret, frame = cap.read()
            if not ret:
                st.error(f"❌ Cannot connect to: {selected_cam}")
                break
            
            # Digital Zoom Logic
            h, w, _ = frame.shape
            new_h, new_w = int(h / zoom), int(w / zoom)
            max_pan_x, max_pan_y = (w - new_w) // 2, (h - new_h) // 2
            offset_x = int(max_pan_x * (pan_x / 100))
            offset_y = int(max_pan_y * (pan_y / 100))
            center_x, center_y = w // 2, h // 2
            x1 = max(0, center_x - (new_w // 2) + offset_x)
            y1 = max(0, center_y - (new_h // 2) + offset_y)
            x2 = min(w, x1 + new_w)
            y2 = min(h, y1 + new_h)
            frame = frame[y1:y2, x1:x2]
            frame = cv2.resize(frame, (w, h))
            
            # AI Detection
            faces_data = get_face_embeddings(frame)
            
            for embedding, bbox in faces_data:
                name, real_id, score = search_student(embedding)
                bx1, by1, bx2, by2 = map(int, bbox)
                
                if name and score > 0.5:
                    cv2.rectangle(frame, (bx1, by1), (bx2, by2), (0, 255, 0), 2)
                    cv2.putText(frame, f"{name}", (bx1, by1 - 10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    mark_attendance(real_id, name, subject)
                else:
                    cv2.rectangle(frame, (bx1, by1), (bx2, by2), (0, 0, 255), 2)

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_placeholder.image(frame, channels="RGB")
        
        cap.release()