import streamlit as st
import hashlib
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
from datetime import datetime
from pathlib import Path
import base64


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Deepfake AI",
    page_icon="🛡️",
    layout="wide"
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [data-testid="stAppViewContainer"] {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #071521 0%, #0d1f2d 35%, #112d3d 100%);
            color: #eaf6ff;
        }

        [data-testid="stSidebar"] {
            background: rgba(12, 23, 35, 0.92);
            border-right: 1px solid rgba(164, 200, 255, 0.15);
            box-shadow: inset -1px 0 0 rgba(255,255,255,0.03);
        }

        .stApp {
            background: transparent;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        h1, h2, h3, h4 {
            color: #f8fbff !important;
            letter-spacing: -0.03em;
        }

        .hero-panel {
            background: linear-gradient(135deg, rgba(18, 59, 86, 0.92), rgba(41, 92, 126, 0.82));
            border: 1px solid rgba(160, 210, 255, 0.25);
            border-radius: 22px;
            padding: 1.5rem 1.75rem;
            margin-bottom: 1.3rem;
            box-shadow: 0 18px 40px rgba(8, 18, 28, 0.35);
        }

        .hero-label {
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            padding: 0.42rem 0.7rem;
            border-radius: 999px;
            background: rgba(116, 202, 255, 0.14);
            border: 1px solid rgba(116, 202, 255, 0.25);
            color: #9ad9ff;
            margin-bottom: 0.8rem;
        }

        .hero-title {
            font-size: clamp(2.2rem, 3vw, 3.2rem);
            font-weight: 800;
            margin: 0;
            line-height: 1.1;
        }

        .hero-subtitle {
            color: #d4ebff;
            font-size: 1.04rem;
            margin-top: 0.7rem;
            max-width: 720px;
        }

        .status-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            background: rgba(13, 156, 110, 0.13);
            color: #b7f8db;
            border: 1px solid rgba(94, 224, 168, 0.35);
            border-radius: 999px;
            padding: 0.45rem 0.8rem;
            font-size: 0.78rem;
            font-weight: 600;
            margin-top: 0.9rem;
        }

        [data-testid="stMetricValue"] {
            font-size: 1.8rem !important;
            font-weight: 800 !important;
        }

        [data-testid="stMetricLabel"] {
            color: #b8d8ef !important;
            font-weight: 600 !important;
        }

        div[data-testid="stMetric"] {
            background: rgba(8, 20, 30, 0.78);
            border: 1px solid rgba(162, 198, 255, 0.18);
            border-radius: 18px;
            padding: 1rem 1rem 0.8rem;
            box-shadow: 0 12px 28px rgba(7, 12, 18, 0.2);
        }

        div[data-testid="stVerticalBlock"] > div {
            padding-bottom: 0.4rem;
        }

        .stDataFrame {
            border-radius: 18px;
            overflow: hidden;
            border: 1px solid rgba(163, 198, 250, 0.15);
            box-shadow: 0 12px 30px rgba(6, 12, 20, 0.18);
        }

        .stDataFrame > div {
            background: rgba(10, 21, 31, 0.72);
        }

        div[data-baseweb="select"] > div {
            background: rgba(12, 21, 32, 0.9);
            border: 1px solid rgba(163, 198, 250, 0.18);
            color: white;
        }

        .stButton > button {
            border-radius: 12px;
            border: 1px solid rgba(128, 188, 255, 0.25);
            background: linear-gradient(135deg, #1d6fe8, #5ea8ff);
            color: white;
            font-weight: 700;
            padding: 0.6rem 1rem;
            transition: 0.2s ease;
            box-shadow: 0 10px 20px rgba(36, 110, 220, 0.25);
        }

        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 14px 26px rgba(36, 110, 220, 0.32);
        }

        .stTabs [role="tablist"] {
            gap: 0.5rem;
        }

        .stTabs [role="tab"] {
            border-radius: 10px 10px 0 0;
            background: rgba(14, 26, 38, 0.75);
            border: 1px solid rgba(163, 198, 250, 0.12);
        }

        .stTabs [aria-selected="true"] {
            background: rgba(33, 78, 109, 0.75);
            border-bottom: 2px solid #7bc3ff;
        }

        .stAlert {
            border-radius: 16px;
            border: 1px solid rgba(255,255,255,0.08);
        }

        .stSuccess {
            background: rgba(26, 91, 69, 0.25);
            border-color: rgba(81, 213, 148, 0.35);
        }

        .stWarning {
            background: rgba(122, 79, 12, 0.2);
            border-color: rgba(255, 192, 89, 0.35);
        }

        .stError {
            background: rgba(127, 29, 29, 0.2);
            border-color: rgba(255, 107, 107, 0.4);
        }

        .stInfo {
            background: rgba(27, 91, 133, 0.2);
            border-color: rgba(124, 196, 255, 0.35);
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# ALARM FUNCTION
# =========================================================

def get_alarm_html():

    """
    Read alarm.mp3 and create an HTML audio player.

    The audio element is controlled using JavaScript.
    """

    alarm_path = Path(__file__).parent / "alarm.mp3"

    if not alarm_path.exists():

        return None

    try:

        with open(alarm_path, "rb") as audio_file:

            audio_bytes = audio_file.read()


        audio_base64 = base64.b64encode(
            audio_bytes
        ).decode()


        alarm_html = f"""
        <audio id="alarm_sound" autoplay>
            <source
                src="data:audio/mpeg;base64,{audio_base64}"
                type="audio/mpeg"
            >
        </audio>

        <script>
            const audio = document.getElementById("alarm_sound");

            if (audio) {{

                audio.volume = 1.0;

                audio.play().catch(function(error) {{
                    console.log(
                        "Alarm autoplay blocked by browser:",
                        error
                    );
                }});

            }}
        </script>
        """

        return alarm_html


    except Exception as error:

        st.error(
            f"Alarm error: {error}"
        )

        return None


def play_alarm():

    """
    Display an autoplaying audio element.

    This function is called when Risk Score >= 85.
    """

    alarm_html = get_alarm_html()


    if alarm_html is None:

        st.error(
            "🚨 alarm.mp3 NOT FOUND!"
        )

        st.write(
            "Make sure alarm.mp3 is in the same folder as app.py"
        )

        return False


    st.markdown(
        alarm_html,
        unsafe_allow_html=True
    )


    return True


# =========================================================
# SESSION STATE
# =========================================================

if "alarm_played_batch" not in st.session_state:

    st.session_state.alarm_played_batch = None


# =========================================================
# HEADER
# =========================================================

st.markdown(
    """
    <div class="hero-panel">
        <div class="hero-label">Digital Forensics Suite</div>
        <h1 class="hero-title">🛡️ Deepfake AI</h1>
        <div class="hero-subtitle">
            Detect suspicious media, generate digital fingerprints, analyze metadata,
            trace propagation paths, and quantify risk with a forensic-first workflow.
        </div>
        <div class="status-pill">● Live investigation environment</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("🛡️ Deepfake AI")


menu = st.sidebar.radio(
    "Navigation",
    [
        "📊 Dashboard",
        "🧠 Deepfake Detector",
        "🔐 Digital Fingerprint",
        "📋 Metadata Analyzer",
        "🌐 Supply Chain Tracker",
        "🚨 Risk Assessment",
        "📑 Investigation Report"
    ]
)


# =========================================================
# ALARM CONTROL
# =========================================================

st.sidebar.divider()

st.sidebar.subheader("🔊 Alarm System")

st.sidebar.write(
    "Alarm activates automatically when the "
    "Risk Score is 85 or above."
)


# Manual test button
if st.sidebar.button(
    "🚨 TEST ALARM",
    use_container_width=True
):

    if play_alarm():

        st.sidebar.success(
            "🔊 Alarm triggered!"
        )


alarm_file = Path(__file__).parent / "alarm.mp3"


if alarm_file.exists():

    st.sidebar.success(
        "🟢 alarm.mp3 detected"
    )

else:

    st.sidebar.error(
        "🔴 alarm.mp3 missing"
    )


st.sidebar.divider()


# =========================================================
# FILE UPLOAD
# =========================================================

uploaded_files = st.file_uploader(
    "📁 Upload Image or Video",
    type=[
        "jpg",
        "jpeg",
        "png",
        "mp4",
        "mov"
    ],
    accept_multiple_files=True
)


# =========================================================
# FUNCTIONS
# =========================================================

def generate_fingerprint(file_bytes):

    """Generate SHA-256 fingerprint."""

    return hashlib.sha256(
        file_bytes
    ).hexdigest()


def detect_deepfake(file):

    """
    Prototype detector.

    If you already have detector.py,
    you can replace this function with your imported model.
    """

    result = "DEEPFAKE"

    confidence = 92.4

    return result, confidence


def create_network():

    graph = nx.DiGraph()


    graph.add_edges_from([
        ("Original Source", "Website A"),
        ("Original Source", "Social Media"),
        ("Website A", "Account 1"),
        ("Website A", "Account 2"),
        ("Social Media", "Account 3"),
        ("Account 1", "Website B"),
        ("Account 3", "Website B")
    ])


    fig, ax = plt.subplots(
        figsize=(10, 6)
    )


    position = nx.spring_layout(
        graph,
        seed=42
    )


    nx.draw(
        graph,
        position,
        ax=ax,
        with_labels=True,
        node_size=2500,
        arrows=True,
        font_size=9
    )


    ax.set_title(
        "Digital Media Propagation Network"
    )


    return fig


# =========================================================
# PROCESS UPLOADED FILES
# =========================================================

current_results = []

critical_files = []

current_batch_fingerprints = []


if uploaded_files:

    # =====================================================
    # ANALYZE EACH FILE
    # =====================================================

    for uploaded_file in uploaded_files:


        # -------------------------------------------------
        # FILE DATA
        # -------------------------------------------------

        file_bytes = uploaded_file.getvalue()


        file_name = uploaded_file.name


        file_type = uploaded_file.type


        file_size = round(
            len(file_bytes) / 1024,
            2
        )


        upload_time = datetime.now().strftime(
            "%d-%m-%Y %H:%M:%S"
        )


        # -------------------------------------------------
        # SHA-256 FINGERPRINT
        # -------------------------------------------------

        fingerprint = generate_fingerprint(
            file_bytes
        )


        current_batch_fingerprints.append(
            fingerprint
        )


        # -------------------------------------------------
        # DEEPFAKE DETECTION
        # -------------------------------------------------

        result, confidence = detect_deepfake(
            uploaded_file
        )


        # -------------------------------------------------
        # RISK SCORE
        # -------------------------------------------------

        risk_score = round(
            float(confidence),
            1
        )


        # -------------------------------------------------
        # CRITICAL RISK CHECK
        #
        # ALARM THRESHOLD = 85
        # -------------------------------------------------

        if risk_score >= 85:

            critical_files.append(
                {
                    "File Name": file_name,
                    "Risk Score": risk_score
                }
            )


        # -------------------------------------------------
        # SAVE RESULT
        # -------------------------------------------------

        current_results.append({

            "File Name": file_name,

            "File Type": file_type,

            "File Size": f"{file_size} KB",

            "Prediction": result,

            "Confidence": confidence,

            "Risk Score": risk_score,

            "SHA-256": fingerprint,

            "Analysis Time": upload_time

        })


    # =====================================================
    # AUTOMATIC ALARM SYSTEM
    # =====================================================

    # Create one unique ID for all currently uploaded files
    current_batch_id = "|".join(
        sorted(current_batch_fingerprints)
    )


    # Check whether any file has Risk Score >= 85
    if len(critical_files) > 0:


        # Only trigger once for this exact upload batch
        if (
            st.session_state.alarm_played_batch
            != current_batch_id
        ):


            # Save batch ID before triggering
            st.session_state.alarm_played_batch = (
                current_batch_id
            )


            # Show critical warning
            st.error(
                f"🚨 CRITICAL ALERT! "
                f"{len(critical_files)} file(s) have a "
                f"Risk Score of 85 or above!"
            )


            # Show critical file information
            for critical_file in critical_files:

                st.warning(
                    f"🔊 {critical_file['File Name']} — "
                    f"Risk Score: "
                    f"{critical_file['Risk Score']}/100"
                )


            # -------------------------------------------------
            # PLAY ALARM
            # -------------------------------------------------

            play_alarm()


# =========================================================
# CALCULATE SUMMARY
# =========================================================

if current_results:

    total_files = len(
        current_results
    )


    deepfake_count = len([
        item
        for item in current_results
        if item["Prediction"] == "DEEPFAKE"
    ])


    critical_count = len(
        critical_files
    )


    average_risk = round(

        sum(
            item["Risk Score"]
            for item in current_results
        )

        / total_files,

        1
    )


    highest_risk = max(
        item["Risk Score"]
        for item in current_results
    )


# =========================================================
# DASHBOARD
# =========================================================

if menu == "📊 Dashboard":


    st.header(
        "📊 Investigation Dashboard"
    )


    if current_results:


        # -------------------------------------------------
        # METRICS
        # -------------------------------------------------

        col1, col2, col3, col4 = st.columns(4)


        with col1:

            st.metric(
                "Files Analyzed",
                total_files
            )


        with col2:

            st.metric(
                "Deepfake Detected",
                deepfake_count
            )


        with col3:

            st.metric(
                "Average Risk",
                f"{average_risk}/100"
            )


        with col4:

            st.metric(
                "Critical Files",
                critical_count
            )


        st.divider()


        # -------------------------------------------------
        # CURRENT STATUS
        # -------------------------------------------------

        st.subheader(
            "🚨 Current Status"
        )


        if critical_count > 0:

            st.error(
                "🔴 HIGH RISK — Critical content detected. "
                "Alarm threshold reached."
            )


        elif highest_risk >= 50:

            st.warning(
                "🟠 MEDIUM RISK — Further investigation "
                "recommended."
            )


        else:

            st.success(
                "🟢 LOW RISK — No major threat detected."
            )


        st.divider()


        # -------------------------------------------------
        # RESULTS
        # -------------------------------------------------

        st.subheader(
            "📊 File Investigation Results"
        )


        results_df = pd.DataFrame(
            current_results
        )


        st.dataframe(
            results_df[
                [
                    "File Name",
                    "Prediction",
                    "Confidence",
                    "Risk Score",
                    "File Size"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )


        st.divider()


        # -------------------------------------------------
        # MEDIA PREVIEW
        # -------------------------------------------------

        st.subheader(
            "🎥 Uploaded Media"
        )


        for uploaded_file in uploaded_files:


            with st.expander(
                f"📄 {uploaded_file.name}"
            ):


                if uploaded_file.type.startswith(
                    "image"
                ):

                    st.image(
                        uploaded_file,
                        use_container_width=True
                    )


                else:

                    st.video(
                        uploaded_file
                    )


    else:

        st.info(
            "👆 Upload an image or video above to start "
            "your digital investigation."
        )


        st.subheader(
            "Available Investigation Modules"
        )


        col1, col2, col3 = st.columns(3)


        with col1:

            st.write(
                "### 🧠 Deepfake Detector"
            )

            st.write(
                "Analyze media and estimate whether "
                "it has been manipulated."
            )


        with col2:

            st.write(
                "### 🔐 Digital Fingerprint"
            )

            st.write(
                "Generate a SHA-256 fingerprint to "
                "identify the exact file."
            )


        with col3:

            st.write(
                "### 🌐 Supply Chain"
            )

            st.write(
                "Visualize propagation of suspicious "
                "content through digital networks."
            )


# =========================================================
# DEEPFAKE DETECTOR
# =========================================================

elif menu == "🧠 Deepfake Detector":


    st.header(
        "🧠 Deepfake Detector"
    )


    if current_results:


        for index, item in enumerate(
            current_results
        ):


            st.subheader(
                f"File {index + 1}: "
                f"{item['File Name']}"
            )


            col1, col2, col3 = st.columns(3)


            with col1:

                st.metric(
                    "Prediction",
                    item["Prediction"]
                )


            with col2:

                st.metric(
                    "AI Confidence",
                    f"{item['Confidence']}%"
                )


            with col3:

                st.metric(
                    "Risk Score",
                    f"{item['Risk Score']}/100"
                )


            if item["Risk Score"] >= 85:

                st.error(
                    "🚨 CRITICAL RISK — "
                    "ALARM THRESHOLD 85+ REACHED 🔊"
                )


            elif item["Risk Score"] >= 50:

                st.warning(
                    "🟠 MEDIUM RISK"
                )


            else:

                st.success(
                    "🟢 LOW RISK"
                )


            st.divider()


        st.info(
            "Prototype result: Replace the current detector "
            "with a trained AI deepfake model in detector.py "
            "for real detection."
        )


    else:

        st.info(
            "Upload a file to start detection."
        )


# =========================================================
# DIGITAL FINGERPRINT
# =========================================================

elif menu == "🔐 Digital Fingerprint":


    st.header(
        "🔐 Digital Fingerprint"
    )


    if current_results:


        st.write(
            "SHA-256 creates a unique digital fingerprint "
            "for each exact uploaded file."
        )


        fingerprint_data = pd.DataFrame({

            "File Name": [

                item["File Name"]

                for item in current_results

            ],


            "File Type": [

                item["File Type"]

                for item in current_results

            ],


            "File Size": [

                item["File Size"]

                for item in current_results

            ],


            "SHA-256": [

                item["SHA-256"]

                for item in current_results

            ],


            "Analysis Time": [

                item["Analysis Time"]

                for item in current_results

            ]

        })


        st.dataframe(
            fingerprint_data,
            use_container_width=True,
            hide_index=True
        )


        st.success(
            "Digital fingerprints successfully generated."
        )


    else:

        st.info(
            "Upload files first."
        )


# =========================================================
# METADATA ANALYZER
# =========================================================

elif menu == "📋 Metadata Analyzer":


    st.header(
        "📋 Metadata Analyzer"
    )


    if current_results:


        metadata = pd.DataFrame({

            "File Name": [

                item["File Name"]

                for item in current_results

            ],


            "File Type": [

                item["File Type"]

                for item in current_results

            ],


            "File Size": [

                item["File Size"]

                for item in current_results

            ],


            "Upload Time": [

                item["Analysis Time"]

                for item in current_results

            ],


            "SHA-256 Fingerprint": [

                item["SHA-256"]

                for item in current_results

            ]

        })


        st.dataframe(
            metadata,
            use_container_width=True,
            hide_index=True
        )


        st.info(
            "Additional camera/video metadata can be "
            "integrated in the next development stage."
        )


    else:

        st.info(
            "Upload files first."
        )


# =========================================================
# SUPPLY CHAIN TRACKER
# =========================================================

elif menu == "🌐 Supply Chain Tracker":


    st.header(
        "🌐 Digital Supply Chain Tracker"
    )


    if current_results:


        st.write(
            "This module demonstrates how suspicious media "
            "can propagate between digital sources."
        )


        fig = create_network()


        st.pyplot(
            fig,
            use_container_width=True
        )


        st.divider()


        col1, col2, col3 = st.columns(3)


        with col1:

            st.metric(
                "Propagation Nodes",
                "7"
            )


        with col2:

            st.metric(
                "Propagation Depth",
                "4"
            )


        with col3:

            st.metric(
                "Suspicious Nodes",
                critical_count
            )


    else:

        st.info(
            "Upload files first."
        )


# =========================================================
# RISK ASSESSMENT
# =========================================================

elif menu == "🚨 Risk Assessment":


    st.header(
        "🚨 Risk Assessment"
    )


    if current_results:


        st.metric(
            "Overall Average Risk Score",
            f"{average_risk}/100"
        )


        st.progress(
            min(
                average_risk / 100,
                1.0
            )
        )


        st.caption(
            f"Highest file risk score: "
            f"{highest_risk}/100"
        )


        if critical_count > 0:

            st.error(
                f"🔴 HIGH RISK — "
                f"{critical_count} file(s) reached "
                f"the 85+ alarm threshold."
            )


        elif highest_risk >= 50:

            st.warning(
                "🟠 MEDIUM RISK — "
                "Further investigation recommended."
            )


        else:

            st.success(
                "🟢 LOW RISK — "
                "No major threat detected."
            )


        st.subheader(
            "Risk Factors"
        )


        risk_data = pd.DataFrame({

            "File": [

                item["File Name"]

                for item in current_results

            ],


            "Deepfake Confidence": [

                item["Confidence"]

                for item in current_results

            ],


            "Risk Score": [

                item["Risk Score"]

                for item in current_results

            ],


            "Alarm Status": [

                "🔊 ACTIVE"

                if item["Risk Score"] >= 85

                else "🔇 OFF"

                for item in current_results

            ]

        })


        st.dataframe(
            risk_data,
            use_container_width=True,
            hide_index=True
        )


    else:

        st.info(
            "Upload files first."
        )


# =========================================================
# INVESTIGATION REPORT
# =========================================================

elif menu == "📑 Investigation Report":


    st.header(
        "📑 Digital Forensic Investigation Report"
    )


    if current_results:


        report_data = []


        for item in current_results:


            report_data.append({

                "File Name":
                    item["File Name"],

                "File Type":
                    item["File Type"],

                "File Size":
                    item["File Size"],

                "Prediction":
                    item["Prediction"],

                "Confidence":
                    f"{item['Confidence']}%",

                "Risk Score":
                    f"{item['Risk Score']}/100",

                "Alarm Status":
                    "ACTIVE"
                    if item["Risk Score"] >= 85
                    else "OFF",

                "SHA-256 Fingerprint":
                    item["SHA-256"],

                "Analysis Time":
                    item["Analysis Time"]

            })


        report = pd.DataFrame(
            report_data
        )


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


    else:

        st.info(
            "Upload files first."
        )
    