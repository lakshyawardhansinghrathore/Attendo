import textwrap
import streamlit as st


def footer(color="white"):
    st.markdown(
        textwrap.dedent(f"""
        <div style="margin-top: 2rem; display: flex; justify-content: space-between; align-items: center; width: 100%;">
            <p style="font-size: 0.9rem; font-weight: 500; opacity: 0.85; color: {color}; margin: 0;">
                © 2026 Attendo AI.
            </p>
            <p style="font-size: 0.9rem; font-weight: 500; opacity: 0.85; color: {color}; margin: 0;">
                All rights reserved.
            </p>
        </div>
        """).strip(),
        unsafe_allow_html=True
    )


def footer_home():
    footer("white")


def footer_dashboard():
    footer("#1e293b")
