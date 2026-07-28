import streamlit as st


def style_background_home():
    st.markdown("""
        <style>
           
            .stApp{
                background: #5865F2 !important;
            }
        </style>
        """,unsafe_allow_html=True)



def style_background_dashboard():
    st.markdown("""
        <style>
           
            .stApp{
                background: #E0E3FF !important;
            }
        </style>
        """,unsafe_allow_html=True)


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

            h3, h4, p{
                font-family: 'Outfit', sans-serif !important;
            }

             button{
                border-radius: 1.5rem !important;
                background: #5865F2 !important;
                border: none !important;
                color:white !important;
                padding: 10px 20px !important;
                transition: transform 0.25s ease-in-out !important;
                cursor: pointer !important;
            }

            button[kind="secondary"]{
                border-radius: 1.5rem !important;
                background: #EB459E !important;
                border: none !important;
                color:white !important;
                padding: 10px 20px !important;
                transition: transform 0.25s ease-in-out !important;
                cursor: pointer !important;
            }

             button[kind="tertiary"]{
                border-radius: 1.5rem !important;
                background: black !important;
                border: none !important;
                color:white !important;
                padding: 10px 20px !important;
                transition: transform 0.25s ease-in-out !important;
                cursor: pointer !important;
            }

            button:hover{
                transform: scale(1.05) !important;
            }
        </style>
        """, unsafe_allow_html=True)

