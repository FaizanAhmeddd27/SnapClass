import streamlit as st
import json
import tempfile
import os

from src.ui.base_layout import style_base_layout, style_background_dashboard
from src.database.db import (
    create_student, get_student_by_id, mark_attendance, get_all_students,
    enroll_student_in_subject
)
from src.pipelines.face_pipeline import get_face_embeddings, recognize_face
from src.pipelines.voice_pipeline import get_voice_embedding, recognize_voice


def student_screen():
    """Student portal — FaceID login, voice enrollment, registration, dashboard."""
    style_background_dashboard()
    style_base_layout()

    # ── Session state init ──
    if 'student_state' not in st.session_state:
        st.session_state['student_state'] = 'camera'  # camera | processing | recognized | not_recognized | register | dashboard
    if 'student_data' not in st.session_state:
        st.session_state['student_data'] = None
    if 'student_toast' not in st.session_state:
        st.session_state['student_toast'] = None
    if 'captured_face_embedding' not in st.session_state:
        st.session_state['captured_face_embedding'] = None
    if 'captured_voice_embedding' not in st.session_state:
        st.session_state['captured_voice_embedding'] = None

    # Show queued toast
    if st.session_state['student_toast']:
        st.toast(st.session_state['student_toast'])
        st.session_state['student_toast'] = None

    # ── Inject all CSS ──
    _inject_css()

    # ── Route ──
    state = st.session_state['student_state']
    if state == 'dashboard':
        _student_dashboard()
    elif state == 'register':
        _student_register()
    elif state == 'not_recognized':
        _student_not_recognized()
    else:
        _student_camera()


# ═══════════════════════════════════════════════════════════
#  CSS
# ═══════════════════════════════════════════════════════════
def _inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

    .stApp {
        background-color: #E0E3FF !important;
        background: #E0E3FF !important;
    }
    .block-container {
        max-width: 960px !important;
        padding-top: 1.2rem !important;
        padding-bottom: 1rem !important;
        padding-left: 3rem !important;
        padding-right: 3rem !important;
    }

    /* ── Go back button ── */
    .go-back-area button {
        background: #EB459E !important;
        background-color: #EB459E !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 30px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.88rem !important;
        padding: 10px 26px !important;
        height: 42px !important;
        box-shadow: 0 4px 14px rgba(235, 69, 158, 0.35) !important;
        transition: all 0.2s ease !important;
        white-space: nowrap !important;
    }
    .go-back-area button:hover {
        background: #d9388c !important;
        background-color: #d9388c !important;
        color: #ffffff !important;
        transform: scale(1.04) !important;
    }

    /* ── Page heading ── */
    .page-heading-text {
        font-family: 'Climate Crisis', cursive, sans-serif !important;
        color: #2D3142 !important;
        -webkit-text-fill-color: #2D3142 !important;
        font-size: clamp(1.5rem, 4.5vw, 2.3rem) !important;
        line-height: 1.15 !important;
        letter-spacing: -1.2px !important;
        margin-top: 20px !important;
        margin-bottom: 30px !important;
        text-shadow: none !important;
        text-transform: lowercase !important;
        text-align: left !important;
        font-weight: normal !important;
    }

    /* ── Camera button ── */
    div[data-testid="stCameraInput"] button {
        background: #5865F2 !important;
        background-color: #5865F2 !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 30px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        height: 50px !important;
        width: 100% !important;
        box-shadow: 0 6px 18px rgba(88, 101, 242, 0.35) !important;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stCameraInput"] button:hover {
        background: #4752C4 !important;
        background-color: #4752C4 !important;
        transform: translateY(-2px) !important;
    }
    div[data-testid="stCameraInput"] > div {
        border-radius: 20px !important;
        overflow: hidden !important;
        border: 2px solid #D8DBEF !important;
    }

    /* ── Action buttons ── */
    .action-pink button {
        background: #EB459E !important;
        background-color: #EB459E !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 30px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        height: 50px !important;
        width: 100% !important;
        box-shadow: 0 6px 18px rgba(235, 69, 158, 0.35) !important;
        transition: all 0.2s ease !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
    }
    .action-pink button:hover {
        background: #d9388c !important;
        background-color: #d9388c !important;
        color: #ffffff !important;
        transform: translateY(-2px) !important;
    }
    .action-blue button {
        background: #5865F2 !important;
        background-color: #5865F2 !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 30px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        height: 50px !important;
        width: 100% !important;
        box-shadow: 0 6px 18px rgba(88, 101, 242, 0.35) !important;
        transition: all 0.2s ease !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
    }
    .action-blue button:hover {
        background: #4752C4 !important;
        background-color: #4752C4 !important;
        color: #ffffff !important;
        transform: translateY(-2px) !important;
    }
    .action-pink .stButton, .action-blue .stButton,
    .action-pink [data-testid="stButton"], .action-blue [data-testid="stButton"] {
        width: 100% !important;
    }
    .action-pink .stButton > button, .action-blue .stButton > button {
        width: 100% !important;
    }

    /* ── Input fields ── */
    div[data-testid="stTextInput"] > div > div {
        background-color: #ECEEFF !important;
        border: 1.5px solid #D8DBEF !important;
        border-radius: 12px !important;
        height: 48px !important;
        box-shadow: none !important;
        padding: 0 !important;
    }
    div[data-testid="stTextInput"] > div > div:focus-within {
        background-color: #ffffff !important;
        border-color: #5865F2 !important;
        box-shadow: 0 0 0 2.5px rgba(88, 101, 242, 0.25) !important;
    }
    div[data-testid="stTextInput"] input {
        background: transparent !important;
        border: none !important;
        height: 100% !important;
        color: #2D3748 !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 1rem !important;
        box-shadow: none !important;
        padding: 0 16px !important;
    }
    div[data-testid="stTextInput"] input::placeholder {
        color: #9CA3AF !important;
        opacity: 1 !important;
    }
    .stTextInput > label, [data-testid="stTextInput"] > label {
        font-family: 'Outfit', sans-serif !important;
        font-weight: 600 !important;
        color: #1a1a2e !important;
        font-size: 0.95rem !important;
    }

    /* ── Glassmorphism cards ── */
    .glass-card {
        background: rgba(255, 255, 255, 0.65);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border-radius: 28px;
        padding: 48px 40px;
        text-align: center;
        box-shadow: 0 12px 40px rgba(88, 101, 242, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.6);
        margin-top: 30px;
    }
    .glass-card h2 {
        font-family: 'Climate Crisis', cursive, sans-serif !important;
        color: #2D3142 !important;
        -webkit-text-fill-color: #2D3142 !important;
        font-size: clamp(1.3rem, 4vw, 2rem) !important;
        line-height: 1.2 !important;
        margin: 16px 0 10px 0 !important;
        text-shadow: none !important;
    }
    .glass-card p {
        font-family: 'Outfit', sans-serif;
        font-size: 1.05rem;
        color: #4A5568;
    }

    /* ── Spinner animation ── */
    @keyframes spin-text {
        0% { transform: rotateY(0deg); }
        100% { transform: rotateY(360deg); }
    }
    @keyframes pulse-glow {
        0%, 100% { box-shadow: 0 0 20px rgba(88, 101, 242, 0.3); }
        50% { box-shadow: 0 0 40px rgba(88, 101, 242, 0.6); }
    }
    .scanning-badge {
        display: inline-block;
        background: linear-gradient(135deg, #5865F2 0%, #8B5CF6 100%);
        color: #ffffff;
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        font-size: 1rem;
        padding: 14px 36px;
        border-radius: 50px;
        animation: pulse-glow 1.5s ease-in-out infinite;
        margin: 20px 0;
    }

    /* ── Logout button ── */
    .logout-area button {
        background: #EB459E !important;
        background-color: #EB459E !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 30px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.88rem !important;
        padding: 10px 26px !important;
        height: 42px !important;
        box-shadow: 0 4px 14px rgba(235, 69, 158, 0.35) !important;
        transition: all 0.2s ease !important;
        white-space: nowrap !important;
    }
    .logout-area button:hover {
        background: #d9388c !important;
        background-color: #d9388c !important;
        transform: scale(1.04) !important;
    }

    /* ── Welcome card ── */
    .welcome-card {
        background: rgba(255, 255, 255, 0.65);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border-radius: 28px;
        padding: 60px 40px;
        text-align: center;
        box-shadow: 0 12px 40px rgba(88, 101, 242, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.6);
        margin-top: 60px;
    }
    .welcome-card .greeting-emoji {
        font-size: 4rem;
        margin-bottom: 20px;
        animation: wave 2s ease-in-out infinite;
    }
    @keyframes wave {
        0%, 100% { transform: rotate(0deg); }
        15% { transform: rotate(14deg); }
        30% { transform: rotate(-8deg); }
        45% { transform: rotate(14deg); }
        60% { transform: rotate(-4deg); }
        75% { transform: rotate(10deg); }
    }
    .welcome-card h1 {
        font-family: 'Climate Crisis', cursive, sans-serif !important;
        font-size: clamp(1.6rem, 5vw, 2.6rem) !important;
        color: #2D3142 !important;
        -webkit-text-fill-color: #2D3142 !important;
        margin: 0 0 12px 0 !important;
        text-shadow: none !important;
        line-height: 1.2 !important;
    }
    .welcome-card .subtitle {
        font-family: 'Outfit', sans-serif;
        font-size: 1.15rem;
        color: #4A5568;
        margin-bottom: 0;
    }
    .attendance-badge {
        display: inline-block;
        background: linear-gradient(135deg, #43B581, #57D9A3);
        color: #fff;
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        font-size: 0.95rem;
        padding: 10px 28px;
        border-radius: 50px;
        margin-top: 20px;
    }
    </style>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════
#  SHARED HEADER
# ═══════════════════════════════════════════════════════════
def _render_header(show_go_back=True):
    logo_url = "https://i.ibb.co/YTYGn5qV/logo.png"
    head_left, head_right = st.columns([2.5, 1.5])

    with head_left:
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:16px;">
            <img src="{logo_url}" style="height:70px; width:auto; object-fit:contain;" />
            <span style="font-family:'Climate Crisis', cursive, sans-serif; color:#5865F2; font-size:2rem; line-height:0.92;">
                SNAP<br/>CLASS
            </span>
        </div>
        """, unsafe_allow_html=True)

    with head_right:
        if show_go_back:
            st.markdown('<div class="go-back-area" style="display:flex; justify-content:flex-end; padding-top:12px;">', unsafe_allow_html=True)
            if st.button("Go back to Home", key="stu_go_back"):
                # Reset all student state
                st.session_state['student_state'] = 'camera'
                st.session_state['student_data'] = None
                st.session_state['captured_face_embedding'] = None
                st.session_state['login_type'] = None
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    return head_left, head_right


def _render_footer():
    st.markdown("""
    <div style="text-align:center; margin-top:50px; padding-bottom:20px; color:#4A5568; font-family:'Outfit', sans-serif; font-size:0.9rem; opacity:0.85;">
        SnapClass • Smart Classroom Attendance &amp; Analytics
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════
#  1. CAMERA VIEW — capture face photo
# ═══════════════════════════════════════════════════════════
def _student_camera():
    _render_header()

    st.markdown("""
    <h2 class="page-heading-text">
        Login using FaceID
    </h2>
    """, unsafe_allow_html=True)

    spacer_l, form_col, spacer_r = st.columns([0.5, 3.5, 0.5])

    with form_col:
        st.markdown('<p style="font-family:\'Outfit\',sans-serif; font-size:0.95rem; color:#2D3142; font-weight:500; margin-bottom:8px;">Position your face in the center</p>', unsafe_allow_html=True)

        camera_image = st.camera_input("Position your face in the center", label_visibility="collapsed", key="stu_camera")

        if camera_image is not None:
            from PIL import Image
            import numpy as np
            img = Image.open(camera_image)
            image_np = np.array(img)

            # Show scanning animation
            st.markdown("""
            <div style="text-align:center; margin-top:20px;">
                <div class="scanning-badge">Scanning your face...</div>
            </div>
            """, unsafe_allow_html=True)

            with st.spinner("Analyzing facial features..."):
                try:
                    embeddings = get_face_embeddings(image_np)

                    if not embeddings:
                        st.error("No face detected in the photo. Please try again with better lighting.")
                        return

                    st.session_state['captured_face_embedding'] = embeddings[0].tolist()

                    student_id = recognize_face(image_np)

                    if student_id:
                        student = get_student_by_id(student_id)
                        if student:
                            join_subject = st.session_state.get('join_subject_id')
                            if join_subject:
                                enroll_student_in_subject(join_subject, student_id)
                                mark_attendance(student_id, join_subject)
                                st.session_state['join_subject_id'] = None
                                st.session_state['student_toast'] = f"Joined class & attendance marked! Welcome, {student.get('name', 'Student')}! ✅"
                            else:
                                mark_attendance(student_id)
                                st.session_state['student_toast'] = f"Attendance marked! Welcome, {student.get('name', 'Student')}! ✅"
                            st.session_state['student_data'] = student
                            st.session_state['student_state'] = 'dashboard'
                        else:
                            st.session_state['student_state'] = 'not_recognized'
                    else:
                        st.session_state['student_state'] = 'not_recognized'

                except Exception as e:
                    st.error(f"Something went wrong during face scan: {str(e)}")

            if st.session_state['student_state'] in ('dashboard', 'not_recognized'):
                st.rerun()

    _render_footer()


# ═══════════════════════════════════════════════════════════
#  2. NOT RECOGNIZED — new student prompt
# ═══════════════════════════════════════════════════════════
def _student_not_recognized():
    _render_header()

    spacer_l, card_col, spacer_r = st.columns([0.5, 3.5, 0.5])

    with card_col:
        st.markdown("""
        <div class="glass-card">
            <div style="font-size:3.5rem; margin-bottom:10px;">🤔</div>
            <h2>face not recognized</h2>
            <p>You might be a new student! Register your profile below to get started with SnapClass attendance.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

        # Two buttons: Register New Profile / Try Again
        btn_l, btn_r = st.columns(2, gap="medium")

        with btn_l:
            st.markdown('<div class="action-pink">', unsafe_allow_html=True)
            if st.button("👤  Register New Profile", key="go_register", use_container_width=True):
                st.session_state['student_state'] = 'register'
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

        with btn_r:
            st.markdown('<div class="action-blue">', unsafe_allow_html=True)
            if st.button("📸  Try Again", key="try_again", use_container_width=True):
                st.session_state['student_state'] = 'camera'
                st.session_state['captured_face_embedding'] = None
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    _render_footer()


# ═══════════════════════════════════════════════════════════
#  3. REGISTER — new student profile creation
# ═══════════════════════════════════════════════════════════
def _student_register():
    _render_header()

    st.markdown("""
    <h2 class="page-heading-text">
        Register new student
    </h2>
    """, unsafe_allow_html=True)

    spacer_l, form_col, spacer_r = st.columns([0.5, 3.5, 0.5])

    with form_col:
        # Name input
        student_name = st.text_input("Enter your full name", placeholder="Faizan Ahmed", key="stu_reg_name")

        # Face enrollment status
        face_emb = st.session_state.get('captured_face_embedding')
        if face_emb:
            st.markdown("""
            <div style="display:flex; align-items:center; gap:10px; padding:12px 20px; background:rgba(67,181,129,0.12); border-radius:12px; margin:12px 0;">
                <span style="font-size:1.3rem;">✅</span>
                <span style="font-family:'Outfit',sans-serif; font-weight:600; color:#2D3142;">Face enrolled from your photo</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="display:flex; align-items:center; gap:10px; padding:12px 20px; background:rgba(235,69,158,0.1); border-radius:12px; margin:12px 0;">
                <span style="font-size:1.3rem;">📸</span>
                <span style="font-family:'Outfit',sans-serif; font-weight:600; color:#2D3142;">No face captured yet — go back and take a photo first</span>
            </div>
            """, unsafe_allow_html=True)

        # Voice enrollment (optional)
        st.markdown("""
        <div style="margin-top:20px; margin-bottom:8px;">
            <span style="font-family:'Outfit',sans-serif; font-weight:600; font-size:0.95rem; color:#1a1a2e;">
                🎙️ Voice Enrollment (optional)
            </span>
            <br/>
            <span style="font-family:'Outfit',sans-serif; font-size:0.85rem; color:#718096;">
                Record a short voice clip to enable voice-based attendance
            </span>
        </div>
        """, unsafe_allow_html=True)

        voice_audio = st.audio_input("Record your voice", key="stu_voice_record", label_visibility="collapsed")

        # Process voice if audio is recorded and not yet stored
        if voice_audio is not None and st.session_state['captured_voice_embedding'] is None:
            try:
                # Save audio to temp file for processing
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                    tmp.write(voice_audio.getvalue())
                    tmp_path = tmp.name

                with st.spinner("Processing voice..."):
                    voice_emb = get_voice_embedding(tmp_path)
                    st.session_state['captured_voice_embedding'] = voice_emb.tolist()
                    st.toast("Voice captured successfully!")

                os.unlink(tmp_path)
            except Exception as e:
                st.error(f"Voice enrollment failed: {str(e)}")

        if st.session_state['captured_voice_embedding']:
            st.markdown("""
            <div style="display:flex; align-items:center; gap:10px; padding:12px 20px; background:rgba(67,181,129,0.12); border-radius:12px; margin:12px 0;">
                <span style="font-size:1.3rem;">✅</span>
                <span style="font-family:'Outfit',sans-serif; font-weight:600; color:#2D3142;">Voice enrolled successfully</span>
            </div>
            """, unsafe_allow_html=True)

        # Divider
        st.markdown('<hr style="border:0; height:1px; background:rgba(0,0,0,0.1); margin:30px 0 24px 0;" />', unsafe_allow_html=True)

        # Create Account button
        st.markdown('<div class="action-pink">', unsafe_allow_html=True)
        if st.button("👤  Create Account", key="create_account", use_container_width=True):
            if not student_name or len(student_name.strip()) < 2:
                st.error("⚠️ Please enter your full name (at least 2 characters).")
            elif not face_emb:
                st.error("⚠️ No face data captured. Go back and take a photo first.")
            else:
                reg_success = False
                with st.spinner("Creating your profile..."):
                    try:
                        face_json = json.dumps(face_emb)
                        voice_emb_data = st.session_state.get('captured_voice_embedding')
                        voice_json = json.dumps(voice_emb_data) if voice_emb_data else None

                        result = create_student(
                            new_name=student_name.strip(),
                            face_embedding=face_json,
                            voice_embedding=voice_json
                        )

                        if result:
                            student = result[0] if isinstance(result, list) else result
                            join_subject = st.session_state.get('join_subject_id')
                            if join_subject:
                                enroll_student_in_subject(join_subject, student.get('student_id'))
                                mark_attendance(student.get('student_id'), join_subject)
                                st.session_state['join_subject_id'] = None
                                st.session_state['student_toast'] = f"Account created & joined class! Welcome, {student_name.strip()}! 🎉"
                            else:
                                st.session_state['student_toast'] = f"Account created! Welcome, {student_name.strip()}! 🎉"
                            st.session_state['student_data'] = student
                            st.session_state['student_state'] = 'dashboard'
                            st.session_state['captured_face_embedding'] = None
                            st.session_state['captured_voice_embedding'] = None
                            reg_success = True
                        else:
                            st.error("❌ Registration failed. Please try again.")
                    except Exception as e:
                        st.error(f"❌ Something went wrong: {str(e)}")
                if reg_success:
                    st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

        # Back to camera button
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        st.markdown('<div class="action-blue">', unsafe_allow_html=True)
        if st.button("📸  Back to Camera", key="back_to_camera", use_container_width=True):
            st.session_state['student_state'] = 'camera'
            st.session_state['captured_face_embedding'] = None
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    _render_footer()


# ═══════════════════════════════════════════════════════════
#  4. DASHBOARD — simple welcome after login/registration
# ═══════════════════════════════════════════════════════════
def _student_dashboard():
    logo_url = "https://i.ibb.co/YTYGn5qV/logo.png"
    student = st.session_state.get('student_data', {})
    student_name = student.get('name', 'Student')

    # Header with logout
    head_left, head_right = st.columns([2.5, 1.5])

    with head_left:
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:16px;">
            <img src="{logo_url}" style="height:70px; width:auto; object-fit:contain;" />
            <span style="font-family:'Climate Crisis', cursive, sans-serif; color:#5865F2; font-size:2rem; line-height:0.92;">
                SNAP<br/>CLASS
            </span>
        </div>
        """, unsafe_allow_html=True)

    with head_right:
        st.markdown('<div class="logout-area" style="display:flex; justify-content:flex-end; padding-top:12px;">', unsafe_allow_html=True)
        if st.button("🚪  Logout", key="stu_logout"):
            st.session_state['student_state'] = 'camera'
            st.session_state['student_data'] = None
            st.session_state['captured_face_embedding'] = None
            st.session_state['student_toast'] = "Logged out successfully! 👋"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # Welcome card
    st.markdown(f"""
    <div class="welcome-card">
        <div class="greeting-emoji">👋</div>
        <h1>welcome, {student_name}!</h1>
        <p class="subtitle">Your attendance has been recorded. Have a great class!</p>
        <div class="attendance-badge">✅ Attendance Marked</div>
    </div>
    """, unsafe_allow_html=True)

    _render_footer()