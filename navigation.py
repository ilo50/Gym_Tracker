import streamlit as st
import json_functions.json_functions_exercises as jf_exercises

def go_to_session_page():
    st.session_state.page = "session_page"

def go_to_select_weight_and_reps(exercises, new_exercises):
    st.session_state.exercises = exercises
    st.session_state.exercise_index = 0
    st.session_state.page = "select_weight_and_reps"

    if len(new_exercises) != 0:
         
        jf_exercises.add_exercises(new_exercises, st.session_state.workout_type)

def go_to_edit_weight_and_reps(exercise_name):
    st.session_state.page = "edit_weight_and_reps"
    st.session_state.edit_exercise = exercise_name
    st.rerun()

def go_to_add_new_session():
    st.session_state.page = "add_new_session_form"
    st.rerun()

def go_to_select_exercises(workout_type, dateinput):
    st.session_state.workout_type = workout_type
    st.session_state.page = "select_exercise_type"
    st.session_state.selected_date = dateinput

def go_to_home():
    st.session_state.page = "home"

def go_to_exercise_details():
    st.session_state.page = "exercise_details"