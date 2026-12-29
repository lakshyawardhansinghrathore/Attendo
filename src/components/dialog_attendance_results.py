import logging
import streamlit as st

from src.database.db import create_attendance

logger = logging.getLogger(__name__)


def _attendance_submission_key(logs):
    if not logs:
        return None
    return f"{logs[0].get('subject_id')}_{logs[0].get('timestamp')}_{len(logs)}"


def show_attendance_result(df, logs):
    st.write('Please review attendance before confirming.')
    st.dataframe(df, hide_index=True, width='stretch')

    st.session_state.setdefault('saved_attendance_keys', set())
    st.session_state.setdefault('is_saving_attendance', False)
    submission_key = _attendance_submission_key(logs)
    already_saved = bool(submission_key and submission_key in st.session_state.saved_attendance_keys)

    col1, col2 = st.columns(2)

    with col1:
        if st.button('Discard', width='stretch', disabled=st.session_state.is_saving_attendance):
            st.session_state.voice_attendance_results = None
            st.session_state.attendance_images = []
            st.rerun()

    with col2:
        save_disabled = (not logs) or st.session_state.is_saving_attendance or already_saved
        if st.button('Confirm & Save', width='stretch', type='primary', disabled=save_disabled):
            st.session_state.is_saving_attendance = True
            try:
                create_attendance(logs)
                if submission_key:
                    st.session_state.saved_attendance_keys.add(submission_key)
                st.toast("Attendance taken")
                st.session_state.attendance_images = []
                st.session_state.voice_attendance_results = None
                st.rerun()
            except Exception:
                logger.exception("Failed to save attendance logs")
                st.error('Sync failed!')
            finally:
                st.session_state.is_saving_attendance = False


@st.dialog("Attendance Reports")
def attendance_result_dialog(df, logs):
    show_attendance_result(df, logs)


