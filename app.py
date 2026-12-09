import streamlit as st

import add_traning_session_ui as add_session
import home
import exercise_details_ui as ex_det
import session_page as sp

st.set_page_config(layout="wide")

# CSS styling to remove toolbars
st.markdown("""
    <style>
        [data-testid="stElementToolbar"] {
            display: none !important;
        }
    </style>
""", unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "home"

# dictionary that maps a page name to a function
PAGES = {
    "home": home.home,
    "add_new_session_form": add_session.add_new_session_form,
    "select_exercise_type": add_session.select_exercise_type,
    "select_weight_and_reps": add_session.select_weight_and_reps,
    "exercise_details": ex_det.exercise_details,
    "edit_weight_and_reps": add_session.edit_exercise,
    "session_page": sp.session_page,
}

PAGES[st.session_state.page]()

    
