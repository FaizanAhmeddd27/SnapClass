import streamlit as st
from src.ui.base_layout import style_base_layout, style_background_dashboard
from src.database.db import check_teacher_exists, create_teacher, teacher_login
import re


def teacher_screen():
    """Teacher portal — handles register, login, and the welcome dashboard."""
    style_background_dashboard()
    style_base_layout()

    # Initialize session state
    if 'teacher_mode' not in st.session_state:
        st.session_state['teacher_mode'] = 'register'
    if 'teacher_logged_in' not in st.session_state:
        st.session_state['teacher_logged_in'] = False
    if 'teacher_data' not in st.session_state:
        st.session_state['teacher_data'] = None
    if 'toast_msg' not in st.session_state:
        st.session_state['toast_msg'] = None

    # Show queued toast if present, then clear it
    if st.session_state['toast_msg']:
        st.toast(st.session_state['toast_msg'])
        st.session_state['toast_msg'] = None

    # ── Route to the correct view ──
    if st.session_state['teacher_logged_in'] and st.session_state['teacher_data']:
        _teacher_dashboard()
    else:
        _teacher_auth_form()


def _teacher_dashboard():
    """Welcome dashboard shown after successful login."""
    teacher = st.session_state['teacher_data']
    teacher_name = teacher.get('name', 'Teacher')
    logo_url = "https://i.ibb.co/YTYGn5qV/logo.png"

    # ─── Dashboard CSS ───
    st.markdown("""
    <style>
    /* Same lavender background */
    .stApp {
        background-color: #E0E3FF !important;
        background: #E0E3FF !important;
    }

    .block-container {
        max-width: 960px !important;
        padding-top: 1.5rem !important;
        padding-bottom: 1rem !important;
        padding-left: 3rem !important;
        padding-right: 3rem !important;
    }

    /* ── LOGOUT BUTTON ── */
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
        color: #ffffff !important;
        transform: scale(1.04) !important;
    }

    /* ── WELCOME CARD ── */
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
    </style>
    """, unsafe_allow_html=True)

    # ── Header ──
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
        if st.button("🚪  Logout", key="logout_btn"):
            st.session_state['teacher_logged_in'] = False
            st.session_state['teacher_data'] = None
            st.session_state['teacher_mode'] = 'login'
            st.session_state['toast_msg'] = "Logged out successfully! 👋"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Welcome Card ──
    st.markdown(f"""
    <div class="welcome-card">
        <div class="greeting-emoji">👋</div>
        <h1>welcome, {teacher_name}!</h1>
        <p class="subtitle">You're all set to manage your classroom. Here's your teaching hub.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Footer ──
    st.markdown("""
    <div style="text-align:center; margin-top:50px; padding-bottom:20px; color:#4A5568; font-family:'Outfit', sans-serif; font-size:0.9rem; opacity:0.85;">
        SnapClass • Smart Classroom Attendance &amp; Analytics
    </div>
    """, unsafe_allow_html=True)


def _teacher_auth_form():
    """Registration / Login form with full DB validation."""
    logo_url = "https://i.ibb.co/YTYGn5qV/logo.png"

    # ─── CSS matching the reference screenshot exactly ───
    st.markdown("""
    <style>
    /* Soft lavender background */
    .stApp {
        background-color: #E0E3FF !important;
        background: #E0E3FF !important;
    }

    /* Container */
    .block-container {
        max-width: 960px !important;
        padding-top: 1.2rem !important;
        padding-bottom: 1rem !important;
        padding-left: 3rem !important;
        padding-right: 3rem !important;
    }

    /* ── INPUT LABELS ── */
    .stTextInput > label,
    [data-testid="stTextInput"] > label {
        font-family: 'Outfit', sans-serif !important;
        font-weight: 600 !important;
        color: #1a1a2e !important;
        font-size: 0.95rem !important;
        margin-bottom: 6px !important;
    }

    /* ── INPUT FIELDS — full width, light purple bg, rounded ── */
    div[data-testid="stTextInput"] > div > div {
        background-color: #ECEEFF !important;
        background: #ECEEFF !important;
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
        background-color: transparent !important;
        background: transparent !important;
        border: none !important;
        height: 100% !important;
        width: 100% !important;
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
    div[data-testid="stTextInput"] input:focus {
        background-color: transparent !important;
        background: transparent !important;
        outline: none !important;
        box-shadow: none !important;
    }

    /* ── Make text input container stretch full width ── */
    .stTextInput,
    .stTextInput > div,
    .stTextInput > div > div,
    [data-testid="stTextInput"],
    [data-testid="stTextInput"] > div {
        width: 100% !important;
    }

    /* ── PASSWORD EYE TOGGLE — blue circle inside input ── */
    [data-testid="stTextInput"] button,
    .stTextInput button {
        background: #5865F2 !important;
        background-color: #5865F2 !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 50% !important;
        width: 32px !important;
        height: 32px !important;
        min-width: 32px !important;
        min-height: 32px !important;
        max-width: 32px !important;
        max-height: 32px !important;
        padding: 0 !important;
        margin: 8px !important;
        box-shadow: 0 2px 6px rgba(88, 101, 242, 0.3) !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        transform: none !important;
        position: relative !important;
        top: 0 !important;
        right: 0 !important;
    }
    [data-testid="stTextInput"] button:hover,
    .stTextInput button:hover {
        background: #4752C4 !important;
        background-color: #4752C4 !important;
        color: #ffffff !important;
        transform: scale(1.05) !important;
    }
    [data-testid="stTextInput"] button svg {
        fill: #ffffff !important;
        color: #ffffff !important;
        width: 18px !important;
        height: 18px !important;
    }

    /* ── PINK "Go back to Home" button ── */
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

    /* ── PINK ACTION BUTTON — full width pill ── */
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
        gap: 8px !important;
    }
    .action-pink button:hover {
        background: #d9388c !important;
        background-color: #d9388c !important;
        color: #ffffff !important;
        transform: translateY(-2px) !important;
    }
    .action-pink button p,
    .action-blue button p {
        display: inline-flex !important;
        align-items: center !important;
        gap: 8px !important;
        margin: 0 !important;
        color: #ffffff !important;
    }
    .action-pink button svg,
    .action-blue button svg {
        fill: #ffffff !important;
        color: #ffffff !important;
        flex-shrink: 0 !important;
    }

    /* ── BLUE ACTION BUTTON — full width pill ── */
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
        gap: 8px !important;
    }
    .action-blue button:hover {
        background: #4752C4 !important;
        background-color: #4752C4 !important;
        color: #ffffff !important;
        transform: translateY(-2px) !important;
    }

    /* Force stButton containers full width */
    .action-pink .stButton,
    .action-blue .stButton,
    .action-pink [data-testid="stButton"],
    .action-blue [data-testid="stButton"] {
        width: 100% !important;
    }
    .action-pink .stButton > button,
    .action-blue .stButton > button {
        width: 100% !important;
    }

    /* Responsive, non-overlapping page title */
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

    /* Style Streamlit alerts nicely */
    div[data-testid="stAlert"] {
        border-radius: 12px !important;
        font-family: 'Outfit', sans-serif !important;
        margin-top: 12px !important;
    }
    </style>
    """, unsafe_allow_html=True)

    # ════════════════════════════════════════════════════
    # 1. HEADER — SnapClass logo + title LEFT, pink button RIGHT
    # ════════════════════════════════════════════════════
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
        if st.button("Go back to Home"):
            st.session_state['login_type'] = None
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # ════════════════════════════════════════════════════
    # 2. PAGE TITLE
    # ════════════════════════════════════════════════════
    if st.session_state['teacher_mode'] == 'register':
        st.markdown("""
        <h2 class="page-heading-text">
            Register your teacher profile
        </h2>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <h2 class="page-heading-text">
            Login using password
        </h2>
        """, unsafe_allow_html=True)

    # ════════════════════════════════════════════════════
    # 3. FORM — centered with generous width
    # ════════════════════════════════════════════════════
    spacer_l, form_col, spacer_r = st.columns([0.5, 3.5, 0.5])

    with form_col:

        if st.session_state['teacher_mode'] == 'register':
            # ── REGISTER FORM ──
            username = st.text_input("Enter username", placeholder="faizanahmed", key="reg_user")
            name = st.text_input("Enter name", placeholder="Faizan Ahmed", key="reg_name")
            password = st.text_input("Enter password", type="password", placeholder="Enter password", key="reg_pass")
            confirm_pw = st.text_input("Confirm your password", type="password", placeholder="Enter password", key="reg_confirm")

            # Divider
            st.markdown('<hr style="border:0; height:1px; background:rgba(0,0,0,0.1); margin:30px 0 24px 0;" />', unsafe_allow_html=True)

            # Two action buttons side by side
            btn_l, btn_r = st.columns(2, gap="medium")

            with btn_l:
                st.markdown('<div class="action-pink">', unsafe_allow_html=True)
                reg_clicked = st.button("👤  Register Now", key="reg_submit", use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)

                if reg_clicked:
                    # ── Validation ──
                    if not username or not name or not password or not confirm_pw:
                        st.error("⚠️ Please fill in all fields.")
                    elif len(username.strip()) < 3:
                        st.error("⚠️ Username must be at least 3 characters.")
                    elif not re.match(r'^[a-zA-Z0-9_]+$', username.strip()):
                        st.error("⚠️ Username can only contain letters, numbers, and underscores.")
                    elif len(name.strip()) < 2:
                        st.error("⚠️ Name must be at least 2 characters.")
                    elif len(password) < 6:
                        st.error("⚠️ Password must be at least 6 characters.")
                    elif password != confirm_pw:
                        st.error("⚠️ Passwords do not match!")
                    else:
                        # ── DB logic ──
                        try:
                            if check_teacher_exists(username.strip()):
                                st.error("⚠️ This username is already taken. Try another one.")
                            else:
                                result = create_teacher(username.strip(), password, name.strip())
                                if result:
                                    st.session_state['toast_msg'] = "Teacher registered successfully! ✅"
                                    st.session_state['teacher_mode'] = 'login'
                                    st.rerun()
                                else:
                                    st.error("❌ Registration failed. Please try again.")
                        except Exception as e:
                            st.error(f"❌ Something went wrong: {str(e)}")

            with btn_r:
                st.markdown('<div class="action-blue">', unsafe_allow_html=True)
                if st.button("🔑  Login Instead", key="to_login", use_container_width=True):
                    st.session_state['teacher_mode'] = 'login'
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

        else:
            # ── LOGIN FORM ──
            username = st.text_input("Enter username", placeholder="faizanahmed", key="login_user")
            password = st.text_input("Enter password", type="password", placeholder="Enter password", key="login_pass")

            # Divider
            st.markdown('<hr style="border:0; height:1px; background:rgba(0,0,0,0.1); margin:30px 0 24px 0;" />', unsafe_allow_html=True)

            btn_l, btn_r = st.columns(2, gap="medium")

            with btn_l:
                st.markdown('<div class="action-pink">', unsafe_allow_html=True)
                login_clicked = st.button("🔑  Login", key="login_submit", use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)

                if login_clicked:
                    # ── Validation ──
                    if not username or not password:
                        st.error("⚠️ Please enter both username and password.")
                    elif len(username.strip()) < 3:
                        st.error("⚠️ Username must be at least 3 characters.")
                    else:
                        # ── DB logic ──
                        try:
                            teacher = teacher_login(username.strip(), password)
                            if teacher:
                                doc_name = teacher.get('name', username)
                                st.session_state['teacher_logged_in'] = True
                                st.session_state['teacher_data'] = teacher
                                st.session_state['toast_msg'] = f"Welcome, {doc_name}! 👋"
                                st.rerun()
                            else:
                                st.error("❌ Invalid username or password. Please try again.")
                        except Exception as e:
                            st.error(f"❌ Something went wrong: {str(e)}")

            with btn_r:
                st.markdown('<div class="action-blue">', unsafe_allow_html=True)
                if st.button("👤  Register Instead", key="to_register", use_container_width=True):
                    st.session_state['teacher_mode'] = 'register'
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

    # ════════════════════════════════════════════════════
    # 4. FOOTER
    # ════════════════════════════════════════════════════
    st.markdown("""
    <div style="text-align:center; margin-top:50px; padding-bottom:20px; color:#4A5568; font-family:'Outfit', sans-serif; font-size:0.9rem; opacity:0.85;">
        SnapClass • Smart Classroom Attendance &amp; Analytics
    </div>
    """, unsafe_allow_html=True)
