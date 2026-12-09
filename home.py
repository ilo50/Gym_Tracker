import streamlit as st
import navigation as nav
import gym_session_overview_ui as gso

import json_functions.json_functions_sessions as jfs
import json_functions.json_functions_add_session_backup as jf_backup

import add_traning_session_ui as add_se
from ascii_art import ascii_home_page_figure as ascii_fig

from datetime import date


def home():

    st.title("Gym Tracker")
    st.markdown("""
    <style>
    /* Hide code block copy buttons */
    [data-testid="stCode"] button,
    [data-testid="stCodeCopyButton"],
    button[aria-label="Copy to clipboard"],
    button[title="Copy to clipboard"] {
        display: none !important;
        visibility: hidden !important;
    }

    /* Hide element toolbar */
    [data-testid="stElementToolbar"] {
        display: none !important;
    }

    /* Static code display */
    [data-testid="stCode"] pre {
        overflow: hidden !important;
        white-space: pre !important;
    }
    [data-testid="stCode"] {
        background-color: #111827 !important;
        border: 1px solid #374151;
        border-radius: 8px;
    }
    [data-testid="stCode"],
    [data-testid="stCode"] pre,
    [data-testid="stCode"] code {
    background: transparent !important;
    color: black !important;
    border: none !important;
}
    </style>
    """, unsafe_allow_html=True)

    st.code(ascii_fig, language=None)

    # if a temporary session backup is present, restore it in results session state, then go to add_new_session.
    if jf_backup.temp_data_exists():

        temp_data = jf_backup.load_temp_session_data()
        sessions = temp_data["training_sessions"]
        workout_type = temp_data["workout_type"]
        selected_date = date.fromisoformat(temp_data["selected_date"])
        
        st.session_state.results = sessions
        st.session_state.workout_type = workout_type
        st.session_state.selected_date = selected_date

        # go straight back to the menu to select more exercises or confirm 
        # the already selected exercises in session_state is not saved, 
        # only already filled out exercises can be seen
        add_se.select_exercise_type()
        return # exit this function
    with st.container(horizontal=True, vertical_alignment="distribute"):
        st.button("Dashboard", on_click=nav.go_to_session_page) 
        st.button("Add new session", on_click=nav.go_to_add_new_session) 
         
      