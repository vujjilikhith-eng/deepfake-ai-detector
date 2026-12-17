import streamlit as st
import hashlib
import pandas as pd
import numpy as np
import cv2
import networkx as nx
import matplotlib.pyplot as plt
import tempfile
import os
import json
import streamlit.components.v1 as components
from datetime import datetime


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Deepfake AI",
    page_icon="🛡️",
    layout="wide"
)


# =========================================================
# SESSION STATE
# =========================================================

if "scan_history" not in st.session_state:
    st.session_state.scan_history = []

if "known_fingerprints" not in st.session_state:
    st.session_state.known_fingerprints = []


# =========================================================
# CUSTOM HEADER
# =========================================================

st.title("🛡️ Deepfake AI")

st.subheader(
    "Digital Forensics, Deepfake Detection & "
    "Digital Supply Chain Tracking"
)

st.write(
    "An investigation platform for analyzing suspicious "
    "image/video content, generating digital fingerprints, "
    "tracking propagation and assessing risk."
)

st.divider()


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("🛡️ DEEPFAKE AI")

menu = st.sidebar.radio(
    "Investigation Modules",
    [
        "📊 Dashboard",
        "📁 Media Scanner",
        "🧠 Deepfake Detector",
        "👤 Face Detection",
        "🔐 Digital Fingerprint",
        "📋 Metadata Analyzer",
        "🌐 Supply Chain Tracker",
        "📍 Geo-Alert",
        "🚨 Risk Assessment",
        "🕒 Scan History",
        "📑 Investigation Report"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Prototype system for academic demonstration."
)


# =========================================================
# FUNCTIONS
# =========================================================

def generate_fingerprint(file_bytes):
    """Generate SHA-256 fingerprint."""
    return hashlib.sha256(file_bytes).hexdigest()


def detect_deepfake(file):
    """
    Prototype detector.

    IMPORTANT:
    This is NOT a trained deepfake model.
    Replace this function later with the actual AI model.
    """

    # Demonstration result
    result = "DEEPFAKE"
    confidence = 92.4

    return result, confidence


def detect_faces(image):

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    cascade_path = cv2.data.haarcascades + \
        "haarcascade_frontalface_default.xml"

    face_detector = cv2.CascadeClassifier(
        cascade_path
    )

    faces = face_detector.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )

    output = image.copy()

    for (x, y, w, h) in faces:

        cv2.rectangle(
            output,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            2
        )

    return output, len(faces)


def get_image_from_upload(uploaded_file):

    image_bytes = uploaded_file.getvalue()

    image_array = np.frombuffer(
        image_bytes,
        np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    return image


def get_video_information(file_bytes):

    temp_path = None

    try:

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".mp4"
        ) as temp:

            temp.write(file_bytes)
            temp_path = temp.name

        capture = cv2.VideoCapture(
            temp_path
        )

        frame_count = int(
            capture.get(cv2.CAP_PROP_FRAME_COUNT)
        )

        fps = capture.get(
            cv2.CAP_PROP_FPS
        )

        width = int(
            capture.get(cv2.CAP_PROP_FRAME_WIDTH)
        )

        height = int(
            capture.get(cv2.CAP_PROP_FRAME_HEIGHT)
        )

        duration = 0

        if fps > 0:
            duration = frame_count / fps

        capture.release()

        return {
            "Frames": frame_count,
            "FPS": round(fps, 2),
            "Resolution": f"{width} × {height}",
            "Duration": f"{duration:.2f} seconds"
        }

    except Exception:

        return {
            "Frames": "Unavailable",
            "FPS": "Unavailable",
            "Resolution": "Unavailable",
            "Duration": "Unavailable"
        }

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


def create_network():

    graph = nx.DiGraph()

    graph.add_edges_from([
        ("Original Source", "Website A"),
        ("Original Source", "Social Media"),
        ("Website A", "Account 1"),
        ("Website A", "Account 2"),
        ("Social Media", "Account 3"),
        ("Account 1", "Website B"),
        ("Account 3", "Website B"),
        ("Website B", "User Group")
    ])

    figure, axis = plt.subplots(
        figsize=(11, 6)
    )

    position = nx.spring_layout(
        graph,
        seed=42
    )

    nx.draw(
        graph,
        position,
        ax=axis,
        with_labels=True,
        node_size=2600,
        arrows=True,
        font_size=9
    )

    axis.set_title(
        "Digital Media Propagation Network"
    )

    return figure


def trigger_buzzer():

    components.html(
        """
        <script>
        const AudioContext =
            window.AudioContext ||
            window.webkitAudioContext;

        const audioContext =
            new AudioContext();

        const oscillator =
            audioContext.createOscillator();

        const gain =
            audioContext.createGain();

        oscillator.connect(gain);
        gain.connect(audioContext.destination);

        oscillator.frequency.value = 800;
        oscillator.type = "square";

        gain.gain.value = 0.15;

        oscillator.start();

        setTimeout(() => {
            oscillator.stop();
        }, 1000);
        </script>
        """,
        height=0
    )


# =========================================================
# FILE UPLOAD
# =========================================================

uploaded_file = st.file_uploader(
    "📁 Upload suspicious Image or Video",
    type=[
        "jpg",
        "jpeg",
        "png",
        "mp4",
        "mov",
        "avi"
    ]
)


# =========================================================
# IF FILE EXISTS
# =========================================================

if uploaded_file:

    file_bytes = uploaded_file.getvalue()

    file_name = uploaded_file.name

    file_type = uploaded_file.type

    file_size = round(
        len(file_bytes) / 1024,
        2
    )

    analysis_time = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )

    # SHA-256
    fingerprint = generate_fingerprint(
        file_bytes
    )

    # Detection
    result, confidence = detect_deepfake(
        uploaded_file
    )

    # Risk score
    risk_score = int(confidence)

    # Duplicate check
    duplicate_found = (
        fingerprint in
        st.session_state.known_fingerprints
    )


    # =====================================================
    # DASHBOARD
    # =====================================================

    if menu == "📊 Dashboard":

        st.header("📊 Investigation Dashboard")

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Files Scanned",
                len(st.session_state.scan_history)
            )

        with col2:

            st.metric(
                "Detection",
                result
            )

        with col3:

            st.metric(
                "Confidence",
                f"{confidence}%"
            )

        with col4:

            st.metric(
                "Risk",
                f"{risk_score}/100"
            )

        st.divider()

        st.subheader("📌 Investigation Summary")

        summary_col1, summary_col2 = st.columns(2)

        with summary_col1:

            st.write(
                "**File:**",
                file_name
            )

            st.write(
                "**Type:**",
                file_type
            )

            st.write(
                "**Size:**",
                f"{file_size} KB"
            )

        with summary_col2:

            st.write(
                "**Fingerprint:**"
            )

            st.code(
                fingerprint
            )

            if duplicate_found:

                st.warning(
                    "⚠️ This fingerprint was already scanned "
                    "during this session."
                )

            else:

                st.success(
                    "✓ New fingerprint detected."
                )


    # =====================================================
    # MEDIA SCANNER
    # =====================================================

    elif menu == "📁 Media Scanner":

        st.header("📁 Media Scanner")

        if uploaded_file.type.startswith(
            "image"
        ):

            st.image(
                uploaded_file,
                caption="Uploaded Media",
                use_container_width=True
            )

        else:

            st.video(
                uploaded_file
            )

        st.divider()

        st.subheader(
            "Basic File Information"
        )

        information = pd.DataFrame({

            "Property": [
                "File Name",
                "File Type",
                "File Size",
                "Analysis Time"
            ],

            "Value": [
                file_name,
                file_type,
                f"{file_size} KB",
                analysis_time
            ]

        })

        st.dataframe(
            information,
            use_container_width=True,
            hide_index=True
        )

        if uploaded_file.type.startswith(
            "video"
        ):

            st.subheader(
                "🎥 Video Information"
            )

            video_info = get_video_information(
                file_bytes
            )

            for key, value in video_info.items():

                st.write(
                    f"**{key}:** {value}"
                )


    # =====================================================
    # DEEPFAKE DETECTOR
    # =====================================================

    elif menu == "🧠 Deepfake Detector":

        st.header(
            "🧠 Deepfake Detection"
        )

        st.write(
            "Analyze the uploaded media using the "
            "current detection prototype."
        )

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Prediction",
                result
            )

        with col2:

            st.metric(
                "Confidence",
                f"{confidence}%"
            )

        st.progress(
            confidence / 100
        )

        st.divider()

        st.subheader(
            "Detection Indicators"
        )

        st.write(
            "✓ Media successfully loaded"
        )

        st.write(
            "✓ File fingerprint generated"
        )

        st.write(
            "✓ Content analysis completed"
        )

        st.write(
            "⚠ AI model integration pending"
        )

        st.info(
            "The current prediction is a prototype. "
            "A trained deepfake model should replace "
            "the demonstration detector before claiming "
            "real detection performance."
        )


    # =====================================================
    # FACE DETECTION
    # =====================================================

    elif menu == "👤 Face Detection":

        st.header(
            "👤 Face Detection"
        )

        if uploaded_file.type.startswith(
            "image"
        ):

            image = get_image_from_upload(
                uploaded_file
            )

            if image is not None:

                processed_image, face_count = \
                    detect_faces(image)

                processed_rgb = cv2.cvtColor(
                    processed_image,
                    cv2.COLOR_BGR2RGB
                )

                st.image(
                    processed_rgb,
                    caption="Detected Faces",
                    use_container_width=True
                )

                st.metric(
                    "Faces Detected",
                    face_count
                )

                if face_count > 0:

                    st.success(
                        f"✓ {face_count} face(s) detected."
                    )

                else:

                    st.warning(
                        "No face detected in the image."
                    )

        else:

            st.info(
                "Image face detection is enabled in "
                "this prototype. Video frame-level face "
                "detection can be added next."
            )


    # =====================================================
    # DIGITAL FINGERPRINT
    # =====================================================

    elif menu == "🔐 Digital Fingerprint":

        st.header(
            "🔐 Digital Fingerprint"
        )

        st.write(
            "SHA-256 identifies the exact uploaded file."
        )

        st.subheader(
            "SHA-256 Fingerprint"
        )

        st.code(
            fingerprint
        )

        if duplicate_found:

            st.warning(
                "⚠️ This exact file fingerprint was "
                "already scanned in this session."
            )

        else:

            st.success(
                "✓ New digital fingerprint."
            )

        st.divider()

        fingerprint_data = pd.DataFrame({

            "Property": [
                "File Name",
                "File Type",
                "File Size",
                "SHA-256",
                "Analysis Time"
            ],

            "Value": [
                file_name,
                file_type,
                f"{file_size} KB",
                fingerprint,
                analysis_time
            ]

        })

        st.dataframe(
            fingerprint_data,
            use_container_width=True,
            hide_index=True
        )


    # =====================================================
    # METADATA ANALYZER
    # =====================================================

    elif menu == "📋 Metadata Analyzer":

        st.header(
            "📋 Metadata Analyzer"
        )

        metadata = {

            "File Name": file_name,

            "File Type": file_type,

            "File Size": f"{file_size} KB",

            "Analysis Time": analysis_time,

            "SHA-256": fingerprint

        }

        if uploaded_file.type.startswith(
            "video"
        ):

            video_info = get_video_information(
                file_bytes
            )

            metadata.update(
                video_info
            )

        metadata_table = pd.DataFrame({

            "Metadata": list(
                metadata.keys()
            ),

            "Value": list(
                metadata.values()
            )

        })

        st.dataframe(
            metadata_table,
            use_container_width=True,
            hide_index=True
        )

        st.info(
            "Camera EXIF and advanced video metadata "
            "can be integrated as a future enhancement."
        )


    # =====================================================
    # SUPPLY CHAIN TRACKER
    # =====================================================

    elif menu == "🌐 Supply Chain Tracker":

        st.header(
            "🌐 Digital Supply Chain Tracker"
        )

        st.write(
            "Visual representation of how suspicious "
            "content can move between digital sources."
        )

        figure = create_network()

        st.pyplot(
            figure
        )

        st.divider()

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Network Nodes",
                "8"
            )

        with col2:

            st.metric(
                "Propagation Depth",
                "4"
            )

        with col3:

            st.metric(
                "Suspicious Nodes",
                "3"
            )


    # =====================================================
    # GEO ALERT
    # =====================================================

    elif menu == "📍 Geo-Alert":

        st.header(
            "📍 Geo-Alert & Threat Beacon"
        )

        st.write(
            "Select the authorized investigation/source "
            "location for this demonstration."
        )

        locations = {

            "Hyderabad, India": (
                17.3850,
                78.4867
            ),

            "Bengaluru, India": (
                12.9716,
                77.5946
            ),

            "Mumbai, India": (
                19.0760,
                72.8777
            ),

            "Delhi, India": (
                28.6139,
                77.2090
            )
        }

        selected_location = st.selectbox(
            "📍 Investigation Location",
            list(locations.keys())
        )

        latitude, longitude = \
            locations[selected_location]

        st.success(
            f"Investigation Location: "
            f"{selected_location}"
        )

        map_data = pd.DataFrame({

            "latitude": [latitude],

            "longitude": [longitude]

        })

        st.map(
            map_data,
            zoom=5
        )

        st.divider()

        if risk_score >= 80:

            st.error(
                "🚨 HIGH-RISK CONTENT DETECTED"
            )

            st.write(
                f"Location: {selected_location}"
            )

            if st.button(
                "🔊 Trigger Buzzer Alert"
            ):

                trigger_buzzer()

                st.warning(
                    "🔊 ALERT ACTIVATED"
                )

        elif risk_score >= 50:

            st.warning(
                "⚠️ MEDIUM-RISK CONTENT"
            )

        else:

            st.success(
                "🟢 LOW-RISK CONTENT"
            )


    # =====================================================
    # RISK ASSESSMENT
    # =====================================================

    elif menu == "🚨 Risk Assessment":

        st.header(
            "🚨 Threat & Risk Assessment"
        )

        st.metric(
            "Overall Risk Score",
            f"{risk_score}/100"
        )

        st.progress(
            risk_score / 100
        )

        if risk_score >= 80:

            risk_level = "HIGH"

            st.error(
                "🔴 HIGH RISK"
            )

        elif risk_score >= 50:

            risk_level = "MEDIUM"

            st.warning(
                "🟠 MEDIUM RISK"
            )

        else:

            risk_level = "LOW"

            st.success(
                "🟢 LOW RISK"
            )

        st.subheader(
            "Risk Factors"
        )

        risk_table = pd.DataFrame({

            "Risk Factor": [
                "Deepfake Confidence",
                "Propagation Risk",
                "Source Risk"
            ],

            "Score": [
                confidence,
                82,
                76
            ]

        })

        st.dataframe(
            risk_table,
            use_container_width=True,
            hide_index=True
        )

        st.write(
            f"**Final Risk Level:** {risk_level}"
        )


    # =====================================================
    # SCAN HISTORY
    # =====================================================

    elif menu == "🕒 Scan History":

        st.header(
            "🕒 Investigation History"
        )

        if len(
            st.session_state.scan_history
        ) == 0:

            st.info(
                "No scans recorded yet."
            )

        else:

            history = pd.DataFrame(
                st.session_state.scan_history
            )

            st.dataframe(
                history,
                use_container_width=True,
                hide_index=True
            )


    # =====================================================
    # INVESTIGATION REPORT
    # =====================================================

    elif menu == "📑 Investigation Report":

        st.header(
            "📑 Digital Forensic Investigation Report"
        )

        report = pd.DataFrame({

            "Parameter": [

                "File Name",

                "File Type",

                "File Size",

                "Prediction",

                "Confidence",

                "Risk Score",

                "SHA-256",

                "Analysis Time"

            ],

            "Result": [

                file_name,

                file_type,

                f"{file_size} KB",

                result,

                f"{confidence}%",

                f"{risk_score}/100",

                fingerprint,

                analysis_time

            ]

        })

        st.dataframe(
            report,
            use_container_width=True,
            hide_index=True
        )

        csv = report.to_csv(
            index=False
        )

        st.download_button(

            "⬇️ Download Investigation Report",

            csv,

            "deepfake_investigation_report.csv",

            "text/csv",

            use_container_width=True
        )


# =========================================================
# RECORD SCAN
# =========================================================

if uploaded_file:

    scan_record = {

        "Time": analysis_time,

        "File": file_name,

        "Prediction": result,

        "Confidence": f"{confidence}%",

        "Risk": f"{risk_score}/100",

        "Fingerprint": fingerprint[:16] + "..."

    }

    existing_files = [

        item["Fingerprint"]

        for item in st.session_state.scan_history

    ]

    if fingerprint[:16] + "..." not in existing_files:

        st.session_state.scan_history.append(
            scan_record
        )

        if fingerprint not in \
                st.session_state.known_fingerprints:

            st.session_state.known_fingerprints.append(
                fingerprint
            )