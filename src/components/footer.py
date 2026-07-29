import streamlit as st


def footer_home():
    st.markdown("""
        <div style="
            margin-top: 2rem;
            padding: 15px 0;
            text-align: center;
            font-size: 14px;
            color: #b0b0b0;
            border-top: 1px solid rgba(255,255,255,0.15);
        ">
            © 2026 <strong>SnapClass</strong> • Smart Attendance System using Face Recognition & Voice Embeddings
        </div>
    """, unsafe_allow_html=True)


def footer_dashboard():
    st.markdown("""
        <div style="
            margin-top: 2rem;
            padding: 15px 0;
            text-align: center;
            font-size: 14px;
            color: #666666;
            border-top: 1px solid rgba(0,0,0,0.1);
        ">
            © 2026 <strong>SnapClass</strong> • Smart Attendance System using Face Recognition & Voice Embeddings
        </div>
    """, unsafe_allow_html=True)