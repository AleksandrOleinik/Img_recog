import streamlit as st
from mapper import Mapper

mp = Mapper()

st.title("Mapping the images")

if "image_to_show_path" not in st.session_state:
    st.session_state.image_to_show_path = None

if st.session_state.image_to_show_path:
    st.image(st.session_state.image_to_show_path)
else:
    st.write("Press load to start mapping")
    

text_from_image = st.text_input("Enter text from the image")

col1,col2,col3,col4 = st.columns(4,border=False,vertical_alignment = "center")

with col2:
    stop_btn =  st.button("Stop")
with col3:
    submit_btn = st.button("Submit")
with col4:
    load_btn = st.button("Load Next")

if stop_btn:
    st.warning("The APP stopped")
    st.stop()

if submit_btn:
    mp.add_new_mapping(text_from_image)
    st.session_state.image_to_show_path = mp.next_image_to_show()
    st.rerun()    

if load_btn:
    st.session_state.image_to_show_path = mp.next_image_to_show()
    st.rerun()