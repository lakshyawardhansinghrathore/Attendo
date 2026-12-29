import streamlit as st



def style_background_home():

    st.markdown("""
        <style>

                .stApp {
                    background: #5865F2 !important;
                }

                .stApp div[data-testid="stColumn"]{
                    background-color:#E0E3FF !important;
                    padding:2.5rem !important;
                    border-radius: 5rem !important;
                    color: #1e293b !important;
                    }
                .stApp div[data-testid="stColumn"] h2 {
                    color: #1e293b !important;
                }
        </style>  

                """
            ,unsafe_allow_html=True)
    

def style_background_dashboard():

    st.markdown("""
        <style>

                .stApp {
                    background: #E0E3FF !important;
                    color: #1e293b !important;
                }

                [data-testid="stMain"] [data-testid="stHeading"] h1,
                [data-testid="stMain"] [data-testid="stHeading"] h2,
                [data-testid="stMain"] [data-testid="stHeading"] h3,
                [data-testid="stMain"] [data-testid="stHeading"] h4,
                [data-testid="stMain"] [data-testid="stHeading"] h5,
                [data-testid="stMain"] [data-testid="stHeading"] h6,
                [data-testid="stMain"] [data-testid="stHeading"] [data-heading-text] {
                    color: #1e293b !important;
                }

                [data-testid="stMain"] [data-testid="stWidgetLabel"],
                [data-testid="stMain"] [data-testid="stWidgetLabel"] p,
                [data-testid="stMain"] [data-testid="stWidgetLabel"] span,
                [data-testid="stMain"] [data-testid="stCaptionContainer"],
                [data-testid="stMain"] [data-testid="stCaptionContainer"] p,
                [data-testid="stMain"] [data-testid="stAlert"] p {
                    color: #1e293b !important;
                }

        </style>  

                """
            ,unsafe_allow_html=True)
    

    

def style_base_layout():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

                
         /* Hide Top Bar of streamlit */
                
            #MainMenu, footer, header {
                visibility: hidden;
            }
                
            .block-container {
                padding-top:1.5rem !important;    
            }

            h1 {
                font-family: 'Plus Jakarta Sans', sans-serif !important;
                font-size: 3.5rem !important;
                font-weight: 800 !important;
                line-height:1.1 !important;
                margin-bottom:0rem !important;
            }
                

            h2 {
                font-family: 'Plus Jakarta Sans', sans-serif !important;
                font-size: 2.5rem !important;
                font-weight: 700 !important;
                line-height:1.1 !important;
                margin-bottom:0rem !important;
            }
                
            h3, h4 {
                font-family: 'Plus Jakarta Sans', sans-serif;    
            }
            
            p, span, div {
                font-family: 'Plus Jakarta Sans', sans-serif;    
            }
                

            button{
                border-radius: 1.5rem !important;
                background-color: #5865F2 !important;
                color: white !important;
                padding: 10px 20px !important;
                border: none !important;
                transition: transform 0.25s ease-in-out !important;
                }

            button[kind="secondary"]{
                border-radius: 1.5rem !important;
                background-color: #EB459E !important;
                color: white !important;
                padding: 10px 20px !important;
                border: none !important;
                transition: transform 0.25s ease-in-out !important;
                }

            button[kind="tertiary"]{
                border-radius: 1.5rem !important;
                background-color: black !important;
                color: white !important;
                padding: 10px 20px !important;
                border: none !important;
                transition: transform 0.25s ease-in-out !important;
                }

            button:hover{
                transform :scale(1.05)}
        </style>  

                """
            ,unsafe_allow_html=True)