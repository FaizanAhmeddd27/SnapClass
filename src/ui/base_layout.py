import streamlit as st


def style_background_home():
    st.markdown("""
        <style>
            .stApp{
                background: #5865F2 !important;
            }
        </style>
        """, unsafe_allow_html=True)


def style_background_dashboard():
    st.markdown("""
        <style>
            .stApp{
                background: #E0E3FF !important;
            }
        </style>
        """, unsafe_allow_html=True)


def style_base_layout():
    st.markdown("""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Climate+Crisis:YEAR@1979&family=Outfit:wght@100..900&display=swap');

            /* Hide Top Bar of Streamlit */
            header, [data-testid="stHeader"], .stAppHeader, #MainMenu, footer {
                display: none !important;
                visibility: hidden !important;
            }  

            .block-container {
                padding-top: 1rem !important;
            }  

            h1 {
                font-family: 'Climate Crisis', cursive, sans-serif !important;
                font-size: 3.5rem !important;
                line-height: 1.1 !important;
                margin-bottom: 0rem !important;
            }

            h2 {
                font-family: 'Climate Crisis', cursive, sans-serif !important;
                font-size: 2rem !important;
                line-height: 0.9rem !important;
                margin-bottom: 0rem !important;
            }

            h3, h4, p {
                font-family: 'Outfit', sans-serif !important;
            }

            /* Base button styling - Vibrant Pink baseline */
            button, [data-testid="stButton"] > button {
                border-radius: 50px !important;
                background: #EB459E !important;
                border: none !important;
                color: #ffffff !important;
                font-family: 'Outfit', sans-serif !important;
                font-weight: 700 !important;
                padding: 10px 24px !important;
                transition: all 0.2s ease !important;
                cursor: pointer !important;
                box-shadow: 0 4px 14px rgba(235, 69, 158, 0.35) !important;
            }

            button:hover, [data-testid="stButton"] > button:hover {
                background: #d9388c !important;
                transform: translateY(-2px) !important;
                box-shadow: 0 6px 20px rgba(235, 69, 158, 0.45) !important;
            }

            button:active, [data-testid="stButton"] > button:active {
                transform: scale(0.96) !important;
            }
        </style>
        """, unsafe_allow_html=True)
