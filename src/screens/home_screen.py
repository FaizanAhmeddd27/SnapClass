import streamlit as st

from src.components.header import header_home
from src.ui.base_layout import style_base_layout,style_background_home


def home_screen():

    header_home()
    style_background_home() 
    style_base_layout()

    # Custom CSS for UI: Slightly rounded cards, crisp headings, aligned buttons, matching background color
    st.markdown("""
    <style>
    /* White Card styling for Streamlit columns */
    div[data-testid="stColumn"],
    div[data-testid="column"],
    .stColumn {
        background-color: #ffffff !important;
        border-radius: 48px !important;
        padding: 36px 26px !important;
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.14) !important;
        text-align: center !important;
        transition: transform 0.3s ease, box-shadow 0.3s ease !important;
    }
    
    div[data-testid="stColumn"]:hover,
    div[data-testid="column"]:hover {
        transform: translateY(-6px) !important;
        box-shadow: 0 18px 40px rgba(0, 0, 0, 0.2) !important;
    }
    
    /* Ensure internal vertical block fills width and aligns content cleanly */
    div[data-testid="stColumn"] > div {
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: space-between !important;
        width: 100% !important;
        min-height: 350px !important;
    }
    
    /* Headings ("I am Student", "I am Teacher") using base layout Climate Crisis font */
    div[data-testid="stColumn"] h2,
    div[data-testid="stColumn"] [data-testid="stMarkdownContainer"] h2,
    div[data-testid="stColumn"] h2 span {
        font-family: 'Climate Crisis', cursive, sans-serif !important;
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        font-size: 1.8rem !important;
        line-height: 2.2rem !important;
        margin-top: 0 !important;
        margin-bottom: 15px !important;
        text-shadow: none !important;
    }
    
    /* Uniform Image Container so both buttons align perfectly horizontally */
    div[data-testid="stColumn"] [data-testid="stImage"] {
        height: 130px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        margin-bottom: 20px !important;
        width: 100% !important;
    }
    
    div[data-testid="stColumn"] img,
    div[data-testid="stImage"] img {
        max-height: 125px !important;
        max-width: 150px !important;
        width: auto !important;
        height: auto !important;
        object-fit: contain !important;
        margin: 0 auto !important;
        display: block !important;
    }
    
    /* Container for stButton to take full width */
    div[data-testid="stColumn"] div[data-testid="stButton"] {
        width: 100% !important;
        display: flex !important;
        justify-content: center !important;
        margin-top: auto !important;
    }
    
    /* Buttons matching page background color (#5865F2) */
    div[data-testid="stColumn"] div[data-testid="stButton"] > button,
    div[data-testid="stColumn"] button {
        background-color: #5865F2 !important;
        background: #5865F2 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 14px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 600 !important;
        font-size: 1.05rem !important;
        width: 100% !important;
        padding: 12px 20px !important;
        height: 50px !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 8px !important;
        transition: all 0.25s ease-in-out !important;
        box-shadow: 0 4px 12px rgba(88, 101, 242, 0.3) !important;
        cursor: pointer !important;
    }
    
    div[data-testid="stColumn"] div[data-testid="stButton"] > button:hover,
    div[data-testid="stColumn"] button:hover {
        background-color: #4752C4 !important;
        background: #4752C4 !important;
        color: #FFFFFF !important;
        box-shadow: 0 6px 18px rgba(88, 101, 242, 0.45) !important;
        transform: translateY(-2px) !important;
    }

    /* Simple White Vector Icon for Student Button (Card 1) */
    div[data-testid="stColumn"]:nth-of-type(1) button::before {
        content: "" !important;
        display: inline-block !important;
        width: 22px !important;
        height: 22px !important;
        background-color: #ffffff !important;
        -webkit-mask: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M22 10v6M2 10l10-5 10 5-10 5z'/><path d='M6 12v5c3 3 9 3 12 0v-5'/></svg>") no-repeat center / contain !important;
        mask: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M22 10v6M2 10l10-5 10 5-10 5z'/><path d='M6 12v5c3 3 9 3 12 0v-5'/></svg>") no-repeat center / contain !important;
    }

    /* Simple White Vector Icon for Teacher Button (Card 2) */
    div[data-testid="stColumn"]:nth-of-type(2) button::before {
        content: "" !important;
        display: inline-block !important;
        width: 22px !important;
        height: 22px !important;
        background-color: #ffffff !important;
        -webkit-mask: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20'/><path d='M8 7h8M8 11h6'/></svg>") no-repeat center / contain !important;
        mask: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20'/><path d='M8 7h8M8 11h6'/></svg>") no-repeat center / contain !important;
    }
    </style>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.header('I\'m Student')
        st.image("https://i.ibb.co/844D9Lrt/mascot-student.png")
        if st.button('Student Portal'):
            st.session_state['login_type'] = 'student'
            st.rerun()  
    
    with col2:
        st.header('I\'m Teacher')
        st.image("https://i.ibb.co/CsmQQV6X/mascot-teacher.png")
        if st.button('Teacher Portal'):
            st.session_state['login_type'] = 'teacher'
            st.rerun()

    
    st.markdown("""
    <div style="text-align: center; margin-top: 50px; padding-bottom: 20px; color: #E0E3FF; font-family: 'Outfit', sans-serif; font-size: 0.9rem; opacity: 0.85;">
        SnapClass • Smart Classroom Attendance & Analytics
    </div>
    """, unsafe_allow_html=True)