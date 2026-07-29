import streamlit as st
import json
import tempfile
import os
import io
import re
from PIL import Image
import numpy as np
import segno
from src.ui.base_layout import style_base_layout, style_background_dashboard
from src.database.db import (
    check_teacher_exists, create_teacher, teacher_login,
    create_subject, get_subjects_by_teacher, get_subject_students,
    enroll_student_in_subject, get_attendance_count, get_attendance_logs,
    mark_attendance, get_all_students, get_student_by_id, delete_subject
)
from src.pipelines.face_pipeline import get_face_embeddings
from src.pipelines.voice_pipeline import recognize_voice


BASE_URL = "http://localhost:8501"


def _render_share_section(subject):
    sub_id = subject.get('subject_id')
    sub_code = subject.get('subject_code', '')
    sub_name = subject.get('name', '')
    sub_section = subject.get('section', 'N/A')
    share_link = f"{BASE_URL}/?join_subject={sub_id}"

    qr = segno.make(share_link)
    buf = io.BytesIO()
    qr.save(buf, kind='png', scale=6, border=1)
    buf.seek(0)

    col_qr, col_info = st.columns([1.2, 3], gap="medium")
    with col_qr:
        st.image(buf, width=160)
    with col_info:
        st.markdown(f"""
        <div style="font-family:'Outfit',sans-serif;">
            <p style="font-weight:700; font-size:1rem; color:#2D3142; margin:0 0 4px 0;">
                {sub_section} — {sub_code} ({sub_name})
            </p>
            <p style="font-size:0.85rem; color:#718096; margin:0 0 10px 0;">
                Share this link or QR code with students to join via face or voice recognition.
            </p>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(
            f'<input type="text" value="{share_link}" readonly '
            f'style="width:100%;padding:10px 14px;border-radius:10px;border:1.5px solid #D8DBEF;'
            f'background:#F4F5FF;font-family:\'Outfit\',sans-serif;font-size:0.9rem;color:#2D3748;outline:none;" '
            f'onclick="this.select();navigator.clipboard.writeText(this.value)" />',
            unsafe_allow_html=True
        )
        st.markdown(
            f'<p style="font-size:0.75rem;color:#A0AEC0;margin:4px 0 0 0;">'
            f'Click to copy &bull; Code: <strong>{sub_code}</strong></p>',
            unsafe_allow_html=True
        )


def teacher_screen():
    """Teacher portal - handles register, login, and the welcome dashboard."""
    style_background_dashboard()
    style_base_layout()

    if 'teacher_mode' not in st.session_state:
        st.session_state['teacher_mode'] = 'register'
    if 'teacher_logged_in' not in st.session_state:
        st.session_state['teacher_logged_in'] = False
    if 'teacher_data' not in st.session_state:
        st.session_state['teacher_data'] = None
    if 'teacher_toast' not in st.session_state:
        st.session_state['teacher_toast'] = None

    if st.session_state['teacher_toast']:
        st.toast(st.session_state['teacher_toast'])
        st.session_state['teacher_toast'] = None

    if st.session_state.get('_needs_rerun'):
        st.session_state['_needs_rerun'] = False
        st.markdown("""
        <div style="height:100vh;display:flex;align-items:center;justify-content:center;
                    background:#E0E3FF;font-family:'Outfit',sans-serif;color:#5865F2;
                    font-weight:700;font-size:1.2rem;">
            Loading your dashboard...
        </div>
        """, unsafe_allow_html=True)
        st.rerun()

    is_logged_in = st.session_state['teacher_logged_in'] and bool(st.session_state['teacher_data'])
    if is_logged_in:
        for k in ['login_user', 'login_pass', 'login_submit', 'to_register',
                  'reg_user', 'reg_name', 'reg_pass', 'reg_confirm', 'reg_submit', 'to_login']:
            if k in st.session_state:
                del st.session_state[k]
        _teacher_dashboard()
    else:
        _teacher_auth_form()


# ==============================================================
#  SHARED CSS (loaded once, used by dashboard + auth)
# ==============================================================
def _inject_global_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

    .stApp { background-color: #E0E3FF !important; }

    .block-container {
        max-width: 980px !important;
        padding-top: 1.6rem !important;
        padding-bottom: 2.5rem !important;
        padding-left: 3rem !important;
        padding-right: 3rem !important;
        animation: fadeIn 0.35s ease;
    }

    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(6px); }
        to   { opacity: 1; transform: translateY(0); }
    }

    /* Hide Streamlit's default cache-function running indicator completely */
    [data-testid="stStatusWidget"],
    .stStatusWidget,
    div[class*="stStatusWidget"],
    div[data-testid="stCacheSpinner"],
    div[class*="stCacheSpinner"],
    div[class*="stStatus"] {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        pointer-events: none !important;
        height: 0 !important;
        width: 0 !important;
        overflow: hidden !important;
    }

    ::-webkit-scrollbar { width: 10px; }
    ::-webkit-scrollbar-thumb { background: rgba(88,101,242,0.25); border-radius: 8px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(88,101,242,0.4); }

    /* ---------- Headings / labels ---------- */
    .page-heading {
        font-family:'Climate Crisis', cursive, sans-serif !important; color:#2D3142 !important;
        -webkit-text-fill-color:#2D3142 !important; font-size:clamp(1.4rem,4vw,2.1rem) !important;
        line-height:1.15 !important; letter-spacing:-1px !important; margin:6px 0 24px 0 !important; font-weight:normal !important;
    }
    .section-lbl {
        font-family:'Outfit',sans-serif; font-weight:600; font-size:.76rem; color:#A0AEC0;
        letter-spacing:1.2px; text-transform:uppercase; margin: 0 0 12px 0;
    }

    /* ---------- Subject card ---------- */
    .sub-card {
        background: rgba(255,255,255,0.75); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
        border-radius: 18px; padding: 18px 22px; box-shadow: 0 4px 18px rgba(88,101,242,.09);
        border: 1px solid rgba(255,255,255,.8); margin-bottom: 14px;
        transition: transform .2s ease, box-shadow .2s ease;
        display:flex; align-items:center; justify-content:space-between; gap: 16px;
    }
    .sub-card:hover { transform: translateY(-3px); box-shadow: 0 12px 32px rgba(88,101,242,.18); }
    .sub-card-code { font-family:'Outfit',sans-serif; font-weight:800; font-size:1.08rem; color:#5865F2; margin-bottom:2px; }
    .sub-card-name { font-family:'Outfit',sans-serif; font-weight:400; font-size:.87rem; color:#718096; }
    .sub-card-right { display:flex; gap:20px; align-items:center; flex-shrink:0; }
    .sub-stat { text-align:center; font-family:'Outfit',sans-serif; min-width: 52px; }
    .sub-stat-num { font-size:1.2rem; font-weight:800; color:#2D3142; line-height:1; }
    .sub-stat-lbl { font-size:.68rem; color:#A0AEC0; letter-spacing:.5px; margin-top:3px; }
    .sub-divider { width:1px; height:32px; background:rgba(0,0,0,.08); }

    /* ---------- Empty states ---------- */
    .empty-state {
        background: rgba(255,255,255,0.55); border: 1.5px dashed rgba(88,101,242,0.25);
        border-radius: 18px; padding: 36px 28px; text-align:center; font-family:'Outfit',sans-serif;
        margin-top: 6px;
    }
    .empty-title { font-weight:700; font-size:1rem; color:#4A5568; margin:8px 0 4px 0; }
    .empty-sub { font-size:.87rem; color:#A0AEC0; margin:0; }

    /* ---------- Result card ---------- */
    .result-card {
        background: rgba(255,255,255,0.85); border-radius: 16px; padding: 20px 24px; margin-top: 18px;
        border: 1px solid rgba(255,255,255,.7); box-shadow: 0 4px 16px rgba(88,101,242,.08);
        animation: fadeIn .3s ease;
    }
    .result-row {
        display:flex; align-items:center; gap:12px; padding:11px 0; border-bottom:1px solid #E8EAFF;
        font-family:'Outfit',sans-serif; font-size:.93rem; color:#2D3142;
    }
    .result-row:last-child { border-bottom:none; }
    .result-dot { width:8px; height:8px; border-radius:50%; background:#43B581; flex-shrink:0; }

    /* ---------- Thumbnails ---------- */
    .photo-thumb img {
        border-radius: 14px !important; box-shadow: 0 4px 14px rgba(88,101,242,.15) !important;
        transition: transform .18s ease !important;
    }
    .photo-thumb img:hover { transform: scale(1.03) !important; }

    /* ---------- Inputs ---------- */
    div[data-testid="stTextInput"] > div > div {
        background-color:#F4F5FF !important; border:1.5px solid #D8DBEF !important; border-radius:12px !important;
        height:48px !important; box-shadow:none !important; padding:0 !important;
        transition: border-color .18s ease, box-shadow .18s ease, background-color .18s ease !important;
    }
    div[data-testid="stTextInput"] > div > div:focus-within {
        background-color:#fff !important; border-color:#5865F2 !important; box-shadow:0 0 0 3px rgba(88,101,242,.18) !important;
    }
    div[data-testid="stTextInput"] input {
        background:transparent !important; border:none !important; color:#2D3748 !important;
        font-family:'Outfit',sans-serif !important; font-size:.97rem !important; box-shadow:none !important; padding:0 14px !important;
    }
    [data-testid="stTextInput"] > label {
        font-family:'Outfit',sans-serif !important; font-weight:600 !important; color:#4A5568 !important; font-size:.88rem !important;
    }

    div[data-testid="stSelectbox"] > div > div {
        background-color:#F4F5FF !important; border:1.5px solid #D8DBEF !important; border-radius:12px !important;
        font-family:'Outfit',sans-serif !important; transition: border-color .18s ease !important;
    }
    div[data-testid="stSelectbox"] > div > div:hover { border-color: rgba(88,101,242,0.45) !important; }
    div[data-testid="stSelectbox"] > div > div:focus-within { background-color:#fff !important; border-color:#5865F2 !important; }
    [data-testid="stSelectbox"] > label {
        font-family:'Outfit',sans-serif !important; font-weight:600 !important; color:#4A5568 !important; font-size:.88rem !important;
    }

    div[data-testid="stFileUploader"] section {
        border-radius:14px !important; border:2px dashed rgba(88,101,242,.3) !important;
        background:rgba(255,255,255,.45) !important; transition: border-color .18s ease, background .18s ease !important;
    }
    div[data-testid="stFileUploader"] section:hover { border-color: rgba(88,101,242,.55) !important; background: rgba(255,255,255,.65) !important; }

    div[data-testid="stFormSubmitButton"] > button {
        background:#5865F2 !important; color:#fff !important; border:none !important; border-radius:50px !important;
        font-family:'Outfit',sans-serif !important; font-weight:700 !important; height:46px !important; width:100% !important;
        box-shadow:0 5px 16px rgba(88,101,242,.32) !important; transition: all .18s ease !important;
    }
    div[data-testid="stFormSubmitButton"] > button:hover { background:#4752C4 !important; transform:translateY(-2px) !important; box-shadow:0 9px 22px rgba(88,101,242,.45) !important; }
    div[data-testid="stFormSubmitButton"] > button:active { transform: scale(0.96) !important; }

    div[data-testid="stAlert"] { border-radius:12px !important; font-family:'Outfit',sans-serif !important; }

    [data-testid="stDataFrame"] { border-radius:14px !important; overflow:hidden !important; box-shadow:0 4px 16px rgba(88,101,242,.07) !important; }

    /* ---------- Dialog (Create Subject modal) ---------- */
    div[data-testid="stDialog"] div[role="dialog"] {
        border-radius: 22px !important;
        font-family: 'Outfit', sans-serif !important;
    }

    /* ---------- Native Tabs ---------- */
    div[data-baseweb="tab-list"] {
        gap: 0 !important;
        border-bottom: 2px solid #E8EAFF !important;
    }
    div[data-baseweb="tab"] {
        font-family: 'Outfit', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        color: #718096 !important;
        border-radius: 14px 14px 0 0 !important;
        padding: 12px 24px !important;
        transition: all 0.2s ease !important;
    }
    div[data-baseweb="tab"][aria-selected="true"] {
        color: #ffffff !important;
        background: #EB459E !important;
        box-shadow: 0 4px 14px rgba(235, 69, 158, 0.3) !important;
    }
    div[data-baseweb="tab"]:hover:not([aria-selected="true"]) {
        color: #5865F2 !important;
        background: rgba(88, 101, 242, 0.06) !important;
    }
    div[data-baseweb="tab-highlight"] {
        display: none !important;
    }
    div[data-baseweb="tab-border"] {
        display: none !important;
    }
    </style>

    <script>
    (function() {
        const doc = window.parent.document;

        if (!doc.getElementById('snapclass-hide-status-style')) {
            const style = doc.createElement('style');
            style.id = 'snapclass-hide-status-style';
            style.innerHTML = `
                [data-testid="stStatusWidget"],
                .stStatusWidget,
                div[class*="stStatusWidget"],
                div[data-testid="stCacheSpinner"],
                div[class*="stCacheSpinner"],
                div[class*="stStatus"] {
                    display: none !important;
                    visibility: hidden !important;
                    opacity: 0 !important;
                    height: 0 !important;
                    width: 0 !important;
                }
            `;
            doc.head.appendChild(style);
        }

        function styleButtons() {
            const buttons = doc.querySelectorAll('button');
            buttons.forEach(btn => {
                const txt = btn.textContent.trim();

                if (txt.includes('Add Photos') || txt.includes('Create New Subject') || txt.includes('Login now') || txt.includes('Login Instead')) {
                    btn.style.setProperty('background', '#5865F2', 'important');
                    btn.style.setProperty('color', '#ffffff', 'important');
                    btn.style.setProperty('box-shadow', '0 5px 16px rgba(88, 101, 242, 0.35)', 'important');
                    btn.style.setProperty('border', 'none', 'important');
                }
                else if (txt.includes('Voice Attendance')) {
                    btn.style.setProperty('background', '#8B5CF6', 'important');
                    btn.style.setProperty('color', '#ffffff', 'important');
                    btn.style.setProperty('box-shadow', '0 5px 16px rgba(139, 92, 246, 0.35)', 'important');
                    btn.style.setProperty('border', 'none', 'important');
                }
                else if (txt.includes('Clear Photos')) {
                    btn.style.setProperty('background', 'rgba(255, 255, 255, 0.85)', 'important');
                    btn.style.setProperty('color', '#5865F2', 'important');
                    btn.style.setProperty('border', '1.5px solid #5865F2', 'important');
                    btn.style.setProperty('box-shadow', 'none', 'important');
                }
                else if (txt.includes('Run Face Analysis') || txt.includes('Register now') || txt.includes('Register Instead') || txt.includes('Logout') || txt.includes('Go back')) {
                    btn.style.setProperty('background', '#EB459E', 'important');
                    btn.style.setProperty('color', '#ffffff', 'important');
                    btn.style.setProperty('box-shadow', '0 5px 16px rgba(235, 69, 158, 0.35)', 'important');
                    btn.style.setProperty('border', 'none', 'important');
                }
                else if (txt.includes('Delete')) {
                    btn.style.setProperty('background', 'rgba(235, 69, 158, 0.15)', 'important');
                    btn.style.setProperty('color', '#EB459E', 'important');
                    btn.style.setProperty('border', '1.5px solid #EB459E', 'important');
                    btn.style.setProperty('box-shadow', 'none', 'important');
                }
            });
        }

        styleButtons();
        setInterval(styleButtons, 300);
    })();
    </script>
    """, unsafe_allow_html=True)


def _empty_state(title, subtitle):
    st.markdown(f"""
    <div class="empty-state">
        <div style="display:flex; justify-content:center; margin-bottom:8px;">
            <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#5865F2" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                <rect x="2" y="4" width="20" height="16" rx="3"></rect>
                <path d="M8 2v4M16 2v4M2 10h20"></path>
            </svg>
        </div>
        <p class="empty-title">{title}</p>
        <p class="empty-sub">{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


# ==============================================================
#  DASHBOARD
# ==============================================================
def _teacher_dashboard():
    """Full teacher dashboard with tabs."""
    teacher = st.session_state['teacher_data']
    teacher_name = teacher.get('name', 'Teacher')
    teacher_id = teacher.get('teacher_id')
    logo_url = "https://i.ibb.co/YTYGn5qV/logo.png"

    _inject_global_css()

    # HEADER
    head_left, head_right = st.columns([2.5, 1.5])
    with head_left:
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:14px; padding: 4px 0;">
            <img src="{logo_url}" style="height:64px; width:auto; object-fit:contain;" />
            <span style="font-family:'Climate Crisis',cursive,sans-serif; color:#5865F2; font-size:1.85rem; line-height:0.9;">
                SNAP<br/>CLASS
            </span>
        </div>
        """, unsafe_allow_html=True)

    with head_right:
        st.markdown(f"""
        <div style="text-align:right; padding-top:10px; padding-bottom:8px;">
            <span style="font-family:'Outfit',sans-serif; font-weight:700; font-size:1rem; color:#2D3142;">
                Welcome, {teacher_name}
            </span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Logout", key="logout_btn", use_container_width=True):
            for k in ['teacher_logged_in', 'teacher_data', 'uploaded_photos',
                      'attendance_results', 'show_uploader', 'show_voice_input',
                      'att_sub_sel', 'rec_sub_sel', 'add_photos_btn', 'clear_photos_btn',
                      'run_face_btn', 'voice_att_btn', 'photo_uploader', 'teacher_voice_recorder',
                      'show_share_']:
                st.session_state.pop(k, None)
            for k in list(st.session_state.keys()):
                if k.startswith('show_share_') or k.startswith('share_') or k.startswith('del_'):
                    st.session_state.pop(k, None)
            st.session_state['teacher_mode'] = 'login'
            st.session_state['teacher_toast'] = "Logged out successfully!"
            st.session_state['_needs_rerun'] = True

    st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["Take Attendance", "Manage Subjects", "Attendance Records"])

    with tab1:
        _tab_take_attendance(teacher_id)

    with tab2:
        _tab_manage_subjects(teacher_id)

    with tab3:
        _tab_attendance_records(teacher_id)

    st.markdown("""
    <div style="text-align:center;margin-top:40px;padding-bottom:24px;
                color:#A0AEC0;font-family:'Outfit',sans-serif;font-size:0.82rem;letter-spacing:0.5px;">
        SnapClass &nbsp;&bull;&nbsp; Smart Classroom Attendance &amp; Analytics
    </div>
    """, unsafe_allow_html=True)


# ==============================================================
#  TAB 1: TAKE ATTENDANCE
# ==============================================================
def _tab_take_attendance(teacher_id):
    st.markdown('<h2 class="page-heading">Take Attendance</h2>', unsafe_allow_html=True)

    subjects = get_subjects_by_teacher(teacher_id)

    if not subjects:
        _empty_state("No subjects yet", "Create a subject first from the Manage Subjects tab.")
        return

    sel_col, btn_col = st.columns([3, 1.2], gap="medium")
    with sel_col:
        subject_options = {
            f"{s.get('section', 'N/A')} - {s.get('subject_code', '')} ({s.get('name', '')})": s
            for s in subjects
        }
        selected_label = st.selectbox(
            "Select Subject",
            list(subject_options.keys()),
            key="att_sub_sel",
            label_visibility="collapsed"
        )
        selected_subject = subject_options[selected_label]
        subject_id = selected_subject['subject_id']

    with btn_col:
        if st.button("Add Photos", key="add_photos_btn", use_container_width=True):
            st.session_state['show_uploader'] = True

    if st.session_state.get('show_uploader') or st.session_state.get('uploaded_photos'):
        st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)
        uploaded_files = st.file_uploader(
            "Upload group photos",
            type=["jpg", "jpeg", "png"],
            accept_multiple_files=True,
            key="photo_uploader",
            label_visibility="collapsed"
        )
        if uploaded_files:
            st.session_state['uploaded_photos'] = uploaded_files

    photos = st.session_state.get('uploaded_photos', [])

    if photos:
        st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
        st.markdown(f'<p class="section-lbl">{len(photos)} photo(s) ready</p>', unsafe_allow_html=True)
        thumb_cols = st.columns(min(len(photos), 4), gap="small")
        for i, photo in enumerate(photos[:4]):
            with thumb_cols[i]:
                st.markdown('<div class="photo-thumb">', unsafe_allow_html=True)
                st.image(photo, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="height:20px"></div>', unsafe_allow_html=True)

    b1, b2, b3 = st.columns(3, gap="medium")

    with b1:
        if st.button("Clear Photos", key="clear_photos_btn", use_container_width=True):
            st.session_state['uploaded_photos'] = []
            st.session_state['attendance_results'] = None
            st.session_state['show_uploader'] = False
            st.session_state['_needs_rerun'] = True

    with b2:
        run_face = st.button("Run Face Analysis", key="run_face_btn", use_container_width=True)

    with b3:
        if st.button("Voice Attendance", key="voice_att_btn", use_container_width=True):
            st.session_state['show_voice_input'] = not st.session_state.get('show_voice_input', False)
            st.session_state['_needs_rerun'] = True

    if st.session_state.get('show_voice_input', False):
        st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)
        st.markdown("""
        <div style="background: rgba(255,255,255,0.7); border: 1.5px solid rgba(139,92,246,0.35); border-radius: 16px; padding: 20px; margin-bottom: 16px;">
            <p style="font-family:'Outfit',sans-serif; font-weight:700; font-size:0.95rem; color:#2D3142; margin-top:0; margin-bottom:4px;">
                Voice Attendance Mode
            </p>
            <p style="font-family:'Outfit',sans-serif; font-size:0.85rem; color:#718096; margin-bottom:12px;">
                Record a student's voice clip to match their voice embedding and mark attendance automatically.
            </p>
        """, unsafe_allow_html=True)

        voice_audio = st.audio_input("Record student voice clip", key="teacher_voice_recorder", label_visibility="collapsed")

        if voice_audio is not None:
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                    tmp.write(voice_audio.getvalue())
                    tmp_path = tmp.name

                with st.spinner("Processing voice sample and identifying student..."):
                    matched_student_id = recognize_voice(tmp_path)

                try:
                    os.unlink(tmp_path)
                except Exception:
                    pass

                if matched_student_id:
                    sdata = get_student_by_id(matched_student_id)
                    if sdata:
                        enroll_student_in_subject(subject_id, matched_student_id)
                        mark_attendance(matched_student_id, subject_id)
                        st.session_state['attendance_results'] = [{
                            'student_id': matched_student_id,
                            'name': sdata.get('name', 'Unknown'),
                            'distance': 0.1
                        }]
                        st.session_state['teacher_toast'] = f"Voice recognized! Attendance marked for {sdata.get('name', 'Student')}."
                        st.session_state['show_voice_input'] = False
                        st.session_state['_needs_rerun'] = True
                    else:
                        st.error("Recognized student record not found.")
                else:
                    st.warning("Voice not recognized. Make sure the student has enrolled their voice profile during registration.")
            except Exception as e:
                st.error(f"Error processing voice clip: {str(e)}")

        st.markdown('</div>', unsafe_allow_html=True)

    if run_face:
        if not photos:
            st.warning("Please add at least one photo first.")
        else:
            with st.spinner("Analyzing faces..."):
                recognized = []
                all_students = get_all_students()
                if not all_students:
                    st.error("No students found in the system.")
                    return
                for photo in photos:
                    img = Image.open(photo)
                    image_np = np.array(img)
                    embeddings = get_face_embeddings(image_np)
                    for face_emb in embeddings:
                        best_match_id, best_distance = None, float('inf')
                        for student in all_students:
                            emb_data = student.get("face_embedding")
                            if not emb_data:
                                continue
                            if isinstance(emb_data, str):
                                try:
                                    stored_emb = json.loads(emb_data)
                                except Exception:
                                    continue
                            else:
                                stored_emb = emb_data
                            from scipy.spatial.distance import cosine
                            d = cosine(face_emb, np.array(stored_emb))
                            if d < best_distance:
                                best_distance, best_match_id = d, student.get("student_id")
                        if (best_distance < 0.10 and best_match_id and
                                best_match_id not in [r['student_id'] for r in recognized]):
                            sdata = get_student_by_id(best_match_id)
                            if sdata:
                                enroll_student_in_subject(subject_id, best_match_id)
                                mark_attendance(best_match_id, subject_id)
                                recognized.append({
                                    'student_id': best_match_id,
                                    'name': sdata.get('name', 'Unknown'),
                                    'distance': best_distance
                                })

                st.session_state['attendance_results'] = recognized
                st.session_state['uploaded_photos'] = []
                st.session_state['show_uploader'] = False
                if recognized:
                    st.session_state['teacher_toast'] = f"Attendance marked for {len(recognized)} student(s)!"
                    st.session_state['_needs_rerun'] = True
                else:
                    st.warning("No faces recognized. Make sure students have registered face data.")

    results = st.session_state.get('attendance_results')
    if results:
        st.markdown(f"""
        <div class="result-card">
            <p style="font-family:'Outfit',sans-serif;font-weight:700;font-size:1rem;
                      color:#2D3142;margin:0 0 12px 0;">
                Attendance Marked &mdash; {len(results)} student(s) recognized
            </p>
        """, unsafe_allow_html=True)
        for r in results:
            conf = int((1 - r['distance']) * 100)
            st.markdown(f"""
            <div class="result-row">
                <div class="result-dot"></div>
                <span><strong>{r['name']}</strong></span>
                <span style="margin-left:auto;font-size:0.82rem;color:#A0AEC0;">{conf}% match</span>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


# ==============================================================
#  CREATE SUBJECT — MODAL DIALOG
# ==============================================================
@st.dialog("Create New Subject")
def _create_subject_dialog(teacher_id):
    st.markdown(
        '<p style="font-family:\'Outfit\',sans-serif;font-size:.87rem;color:#718096;margin:-6px 0 18px 0;">'
        'Fill in the details below to create a new class.</p>',
        unsafe_allow_html=True
    )

    with st.form("create_subject_form", clear_on_submit=True):
        s_code = st.text_input("Subject Code", placeholder="CS101", key="nsub_code")
        s_name = st.text_input("Subject Name", placeholder="Introduction to Computer Science", key="nsub_name")
        s_section = st.text_input("Section", placeholder="A", key="nsub_sec")

        st.markdown('<div style="height:6px"></div>', unsafe_allow_html=True)
        fc, cc = st.columns(2, gap="small")
        with fc:
            submitted = st.form_submit_button("Create Subject", use_container_width=True)
        with cc:
            cancelled = st.form_submit_button("Cancel", use_container_width=True)

        if cancelled:
            st.session_state['_needs_rerun'] = True

        if submitted:
            if not s_code or not s_name:
                st.error("Subject Code and Name are required.")
            else:
                with st.spinner("Saving..."):
                    try:
                        result = create_subject(
                            subject_code=s_code.strip(),
                            name=s_name.strip(),
                            section=s_section.strip() if s_section else "N/A",
                            teacher_id=teacher_id
                        )
                        if result:
                            st.session_state['teacher_toast'] = f"'{s_code.strip()}' created successfully!"
                            st.session_state['_needs_rerun'] = True
                        else:
                            st.error("Failed to create subject.")
                    except Exception as e:
                        st.error(f"Error: {e}")


# ==============================================================
#  DELETE SUBJECT — MODAL DIALOG
# ==============================================================
@st.dialog("Delete Subject")
def _delete_subject_dialog(subject):
    sub_code = subject.get('subject_code', '')
    sub_name = subject.get('name', '')
    sub_id = subject.get('subject_id')

    st.markdown(f"""
    <p style="font-family:'Outfit',sans-serif;font-size:0.95rem;color:#2D3142;margin:-4px 0 20px 0;">
        Are you sure you want to delete <strong>{sub_code} - {sub_name}</strong>?<br/><br/>
        This action cannot be undone and will delete the subject along with all its attendance records.
    </p>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2, gap="small")
    with c1:
        if st.button("Delete Subject", key="confirm_delete_btn", use_container_width=True):
            try:
                delete_subject(sub_id)
                st.session_state['teacher_toast'] = f"Subject '{sub_code}' deleted."
                st.session_state['_needs_rerun'] = True
            except Exception as e:
                st.error(f"Error deleting subject: {e}")

    with c2:
        if st.button("Cancel", key="cancel_delete_btn", use_container_width=True):
            st.session_state['_needs_rerun'] = True


# ==============================================================
#  TAB 2: MANAGE SUBJECTS
# ==============================================================
def _tab_manage_subjects(teacher_id):
    st.markdown('<h2 class="page-heading">Manage Subjects</h2>', unsafe_allow_html=True)

    btn_col, _ = st.columns([1.6, 2.4], gap="small")
    with btn_col:
        if st.button("Create New Subject", key="open_create_dialog", use_container_width=True):
            _create_subject_dialog(teacher_id)

    st.markdown('<div style="height:22px"></div>', unsafe_allow_html=True)

    subjects = get_subjects_by_teacher(teacher_id)

    if not subjects:
        _empty_state("No subjects yet", "Click \"Create New Subject\" to get started.")
        return

    st.markdown(f'<p class="section-lbl">{len(subjects)} subject(s)</p>', unsafe_allow_html=True)

    for subj in subjects:
        sub_id = subj.get('subject_id')
        sub_code = subj.get('subject_code', '')
        sub_name = subj.get('name', 'Untitled')
        sub_section = subj.get('section', 'N/A')
        share_key = f"show_share_{sub_id}"

        students_list = get_subject_students(sub_id)
        student_count = len(students_list) if students_list else 0
        class_count = get_attendance_count(sub_id)

        st.markdown('<div style="display:flex; flex-direction:column; margin-bottom:14px;">', unsafe_allow_html=True)

        card_col, action_col = st.columns([5.5, 1.5], gap="small")
        with card_col:
            st.markdown(f"""
            <div class="sub-card">
                <div>
                    <div class="sub-card-code">{sub_section} - {sub_code}</div>
                    <div class="sub-card-name">{sub_name}</div>
                </div>
                <div class="sub-card-right">
                    <div class="sub-stat">
                        <div class="sub-stat-num">{student_count}</div>
                        <div class="sub-stat-lbl">Students</div>
                    </div>
                    <div class="sub-divider"></div>
                    <div class="sub-stat">
                        <div class="sub-stat-num">{class_count}</div>
                        <div class="sub-stat-lbl">Classes</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with action_col:
            st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)
            b1, b2 = st.columns(2, gap="small")
            with b1:
                if st.button("Share", key=f"share_{sub_id}", use_container_width=True):
                    st.session_state[share_key] = not st.session_state.get(share_key, False)
                    st.session_state['_needs_rerun'] = True
            with b2:
                if st.button("Delete", key=f"del_{sub_id}", use_container_width=True):
                    _delete_subject_dialog(subj)

        if st.session_state.get(share_key, False):
            st.markdown("""
            <div style="background:rgba(255,255,255,0.55);border-radius:16px;padding:18px 20px;margin:0 0 6px 0;
                        border:1px solid rgba(88,101,242,0.15);">
            """, unsafe_allow_html=True)
            _render_share_section(subj)
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)


# ==============================================================
#  TAB 3: ATTENDANCE RECORDS
# ==============================================================
def _tab_attendance_records(teacher_id):
    st.markdown('<h2 class="page-heading">Attendance Records</h2>', unsafe_allow_html=True)

    subjects = get_subjects_by_teacher(teacher_id)

    if not subjects:
        _empty_state("No subjects", "Create subjects first from the Manage Subjects tab.")
        return

    subject_options = {
        f"{s.get('section', 'N/A')} - {s.get('subject_code', '')} ({s.get('name', '')})": s
        for s in subjects
    }
    selected_label = st.selectbox(
        "Select subject",
        list(subject_options.keys()),
        key="rec_sub_sel",
        label_visibility="collapsed"
    )
    selected_subject = subject_options[selected_label]
    subject_id = selected_subject['subject_id']

    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    logs = get_attendance_logs(subject_id)

    if not logs:
        _empty_state("No records yet", "Take attendance first from the Take Attendance tab.")
        return

    table_data = []
    for log in logs:
        student_name = "Unknown"
        si = log.get('students')
        if si and isinstance(si, dict):
            student_name = si.get('name', 'Unknown')
        ts = log.get('timestamp', '')
        table_data.append({
            "Student": student_name,
            "Date": ts[:10] if len(ts) >= 10 else ts,
            "Time": ts[11:19] if len(ts) >= 19 else '',
            "Status": "Present" if log.get('is_present') else "Absent"
        })

    st.dataframe(table_data, use_container_width=True, hide_index=True)


# ==============================================================
#  AUTH FORM
# ==============================================================
def _teacher_auth_form():
    """Registration / Login form."""
    logo_url = "https://i.ibb.co/YTYGn5qV/logo.png"

    _inject_global_css()

    # JavaScript keyboard shortcuts
    st.markdown("""
    <script>
    const doc = window.parent.document;
    function clickButtonByText(text) {
        const buttons = Array.from(doc.querySelectorAll('button'));
        const btn = buttons.find(b => {
            const hasText = b.textContent.trim().toLowerCase().includes(text.toLowerCase());
            if (!hasText) return false;
            const rect = b.getBoundingClientRect();
            return rect.width > 0 && rect.height > 0 && window.getComputedStyle(b).display !== 'none';
        });
        if (btn) { btn.click(); return true; }
        return false;
    }
    function handleShortcut(e) {
        if (e.ctrlKey && e.key === 'Backspace') {
            e.preventDefault();
            clickButtonByText('go back to home');
        }
        if (e.ctrlKey && e.key === 'Enter') {
            e.preventDefault();
            if (!clickButtonByText('register now')) { clickButtonByText('login now'); }
        }
    }
    if (!window.parent.__snapclass_keyboard_listener_attached) {
        window.parent.__snapclass_keyboard_listener_attached = true;
        doc.addEventListener('keydown', handleShortcut);
    }
    </script>
    """, unsafe_allow_html=True)

    # Header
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
        st.markdown('<div class="go-back-area" style="display:flex; justify-content:flex-end; padding-top:12px;">', unsafe_allow_html=True)
        if st.button("Go back to Home   Ctrl + Backspace"):
            st.session_state['login_type'] = None
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # Page title
    if st.session_state['teacher_mode'] == 'register':
        st.markdown('<h2 class="page-heading-text">Register your teacher profile</h2>', unsafe_allow_html=True)
    else:
        st.markdown('<h2 class="page-heading-text">Login using password</h2>', unsafe_allow_html=True)

    # Form
    spacer_l, form_col, spacer_r = st.columns([0.5, 3.5, 0.5])
    with form_col:
        if st.session_state['teacher_mode'] == 'register':
            username   = st.text_input("Enter username", placeholder="faizanahmed", key="reg_user")
            name       = st.text_input("Enter name", placeholder="Faizan Ahmed", key="reg_name")
            password   = st.text_input("Enter password", type="password", placeholder="Enter placeholder", key="reg_pass")
            confirm_pw = st.text_input("Confirm your password", type="password", placeholder="Enter password", key="reg_confirm")

            st.markdown('<hr style="border:0; height:1px; background:rgba(0,0,0,0.1); margin:32px 0 26px 0;" />', unsafe_allow_html=True)

            btn_l, btn_r = st.columns(2, gap="medium")
            with btn_l:
                reg_clicked = st.button("Register now   Ctrl + Enter", key="reg_submit", use_container_width=True)

                if reg_clicked:
                    if not username or not name or not password or not confirm_pw:
                        st.error("Please fill in all fields.")
                    elif len(username.strip()) < 3:
                        st.error("Username must be at least 3 characters.")
                    elif not re.match(r'^[a-zA-Z0-9_]+$', username.strip()):
                        st.error("Username can only contain letters, numbers, and underscores.")
                    elif len(name.strip()) < 2:
                        st.error("Name must be at least 2 characters.")
                    elif len(password) < 6:
                        st.error("Password must be at least 6 characters.")
                    elif password != confirm_pw:
                        st.error("Passwords do not match!")
                    else:
                        reg_success = False
                        with st.spinner("Creating your teacher account..."):
                            try:
                                if check_teacher_exists(username.strip()):
                                    st.error("This username is already taken. Try another one.")
                                else:
                                    result = create_teacher(username.strip(), password, name.strip())
                                    if result:
                                        st.session_state['teacher_toast'] = "Teacher registered successfully!"
                                        st.session_state['teacher_mode'] = 'login'
                                        reg_success = True
                                    else:
                                        st.error("Registration failed. Please try again.")
                            except Exception as e:
                                st.error(f"Something went wrong: {str(e)}")
                        if reg_success:
                            st.rerun()

            with btn_r:
                if st.button("Login Instead", key="to_login", use_container_width=True):
                    st.session_state['teacher_mode'] = 'login'
                    st.rerun()

        else:
            username = st.text_input("Enter username", placeholder="faizanahmed", key="login_user")
            password = st.text_input("Enter password", type="password", placeholder="Enter password", key="login_pass")

            st.markdown('<hr style="border:0; height:1px; background:rgba(0,0,0,0.1); margin:32px 0 26px 0;" />', unsafe_allow_html=True)

            btn_l, btn_r = st.columns(2, gap="medium")
            with btn_l:
                login_clicked = st.button("Login now   Ctrl + Enter", key="login_submit", use_container_width=True)

                if login_clicked:
                    if not username or not password:
                        st.error("Please enter both username and password.")
                    elif len(username.strip()) < 3:
                        st.error("Username must be at least 3 characters.")
                    else:
                        login_success = False
                        with st.spinner("Authenticating..."):
                            try:
                                teacher = teacher_login(username.strip(), password)
                                if teacher:
                                    doc_name = teacher.get('name', username)
                                    st.session_state['teacher_logged_in'] = True
                                    st.session_state['teacher_data'] = teacher
                                    st.session_state['teacher_toast'] = f"Welcome, {doc_name}!"
                                    login_success = True
                                else:
                                    st.error("Invalid username or password.")
                            except Exception as e:
                                st.error(f"Something went wrong: {str(e)}")
                        if login_success:
                            st.rerun()

            with btn_r:
                if st.button("Register Instead", key="to_register", use_container_width=True):
                    st.session_state['teacher_mode'] = 'register'
                    st.rerun()

    # Footer
    st.markdown("""
    <div style="text-align:center; margin-top:50px; padding-bottom:20px;
                color:#4A5568; font-family:'Outfit', sans-serif; font-size:0.9rem; opacity:0.85;">
        SnapClass &bull; Smart Classroom Attendance &amp; Analytics
    </div>
    """, unsafe_allow_html=True)