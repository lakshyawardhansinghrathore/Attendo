import streamlit as st
from PIL import Image


@st.dialog("Capture or upload photos")
def add_photos_dialog():

    st.write('Add classroom photos to scan for attendance')

    if 'photo_tab' not in st.session_state:
        st.session_state.photo_tab = 'camera'

    if not st.session_state.get('attendance_images') or 'processed_photo_ids' not in st.session_state:
        st.session_state.processed_photo_ids = set()

    t1, t2 = st.columns(2)

    with t1:
        type_camera = "primary" if st.session_state.photo_tab == 'camera' else 'tertiary'
        if st.button('Camera', type=type_camera, width='stretch'):
            st.session_state.photo_tab = 'camera'
            st.rerun(scope="fragment")

    with t2:
        type_upload = "primary" if st.session_state.photo_tab == 'upload' else 'tertiary'
        if st.button('Upload photos', type=type_upload, width='stretch'):
            st.session_state.photo_tab = 'upload'
            st.rerun(scope="fragment")

    if st.session_state.photo_tab == 'camera':
        cam_photo = st.camera_input('Take Snapshot', key='dialog_cam')
        if cam_photo:
            fid = getattr(cam_photo, 'file_id', f"cam_{cam_photo.name}_{cam_photo.size}")
            if fid not in st.session_state.processed_photo_ids:
                st.session_state.processed_photo_ids.add(fid)
                img = Image.open(cam_photo)
                img.load()
                st.session_state.attendance_images.append(img)
                st.toast('Photo Captured')

    if st.session_state.photo_tab == 'upload':
        uploaded_files = st.file_uploader( 'choose image files', type=['jpg', 'png', 'jpeg' ], accept_multiple_files=True, key='dialog_upload')

        if uploaded_files:
            added_count = 0
            for f in uploaded_files:
                fid = getattr(f, 'file_id', f"up_{f.name}_{f.size}")
                if fid not in st.session_state.processed_photo_ids:
                    st.session_state.processed_photo_ids.add(fid)
                    img = Image.open(f)
                    img.load()
                    st.session_state.attendance_images.append(img)
                    added_count += 1
            if added_count:
                st.toast('Photo Uploaded Successfully')

    st.divider()
    if st.button('Done', type='primary', width='stretch'):
        st.rerun()
