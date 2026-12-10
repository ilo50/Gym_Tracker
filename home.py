import streamlit as st
import navigation as nav

import json_functions.json_functions_add_session_backup as jf_backup

import add_traning_session_ui as add_se

from datetime import date


def home():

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
        nav.go_to_select_exercises(workout_type, selected_date)

        st.rerun()

    # no session under editing normal homepage
    else:
        st.title("Gym Tracker")

        st.markdown("""
        <style>
        @media (max-width: 600px) {
            /* Mobile layout */
        }

        @media (min-width: 601px) {
            [data-testid="stImage"] img {
            max-height: 300px;
        }
        }
        </style>
        """, unsafe_allow_html=True)
        
        st.image("media/gifs/Home_page_gif.gif", width="stretch")

    with st.container(horizontal=True, horizontal_alignment="distribute"):
        st.button("Dashboard", on_click=nav.go_to_session_page)
        st.button("Add new session", on_click=nav.go_to_add_new_session)
            
      