import supabase_utils.file_handling as sb_fh
import streamlit as st

PATH = "data/exercises.json"
NAME = "exercise_data"

def load_exercises():
    '''return all exercises in st state, download if empty'''

    if "all_exercises" not in st.session_state:

        st.session_state.all_exercises = sb_fh.download_data_from_supabase_bucket(PATH, NAME)

    return st.session_state.all_exercises

def write_exercise(data):
    '''wrapper for the file upload in supabase utils'''
    sb_fh.upload_data_to_supabase_bucket(data, PATH, NAME)
    st.session_state.all_exercises = data #  update the changes directly to st state

# return all exercises in json file, by specified type of exercise
def get_exercises_by_type(workout_type : str) -> list:
    
    data = load_exercises()

    for exercises in data["exercises"]:

        if exercises["type"] == workout_type:

            return exercises["names"]

def add_exercises(new_exercises, type):

    data = load_exercises()

    for exercises in data["exercises"]:
    
        if exercises["type"] == type:

            exercises["names"].extend(new_exercises)

    write_exercise(data)