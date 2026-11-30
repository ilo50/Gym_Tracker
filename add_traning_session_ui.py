import streamlit as st

import json_functions.json_functions_exercises as jf_exercises
import json_functions.json_functions_sessions as jf_session
import json_functions.json_functions_add_session_backup as jf_backup

import navigation as nav
from datetime import date
import pandas as pd

def select_exercise_type():

    '''contains multiselect for exercises, done and cancel, and if exercises are not empty, 
    offers option to add more with "add another exercise button"
    '''
    
    result = jf_exercises.get_exercises_by_type(st.session_state.workout_type)
    exercises = st.multiselect(
    "Select exercises",
    [*result], 
    accept_new_options=True
    )
    new_exercises = [name for name in exercises if name not in result] # if new exercise is added, put in exercises.json


    with st.container(horizontal=True):
            st.button("Fill out selected exercises", on_click=nav.go_to_select_weight_and_reps, args=(exercises,new_exercises), disabled=not exercises)
            # canceling in the exercise selection clears existing temp data and then returns home
            st.button("Cancel", on_click=cancel_submission)

    # if selected exercise, show currently selected
    if len(st.session_state.results) > 0:
        st.write("Currently selected exercises:")
        show_currently_selected_exercises() 
        st.button("Done", on_click=submit_exercises)
    

def add_new_session_form():

    st.session_state.results = []
    workout_type = st.selectbox(
    "Select workout type",
    ("push", "pull", "legs"), 
    )

    selected_date = st.date_input("Select date", date.today().isoformat())
    
    with st.container(horizontal=True):
        st.button(key="session_form_button", label="Done", on_click=nav.go_to_select_exercises, args=(workout_type,selected_date))
        st.button("Cancel", on_click=nav.go_to_home)

def next_exercise(exercise, sets_data):

    '''handles what is done after weight and resps are filled out for an exercise'''

    # add the new exercise data to results
    st.session_state.results.append(
        {
            "exercise_name" : exercise,
            "sets" : sets_data
        }
    )

    # wrap the list in "st.session_state.results" into valid dict
    # add session backup, will overwrite current backup with each new result
    # also need to backup which current type of session is being added, and the date
    backup_data = {"training_sessions": st.session_state.results, 
                   "workout_type": st.session_state.workout_type,
                   "selected_date": st.session_state.selected_date
                   }
    
    jf_backup.add_temp_data(backup_data)
    
    st.session_state.exercise_index += 1

    if len(st.session_state.exercises) == st.session_state.exercise_index:

        # go back to select page, to offer more exercises be added
        nav.go_to_select_exercises(st.session_state.workout_type, st.session_state.selected_date)
        
def select_weight_and_reps():

    exercises = st.session_state.exercises
    index = st.session_state.exercise_index 
    exercise = exercises[index]
    st.subheader(exercise)

    nr_of_sets = st.number_input(
                "Select the amount of sets for the exercise", 
                value=3, 
                min_value=1,
                max_value=5,
                placeholder="amount of sets", 
                key=f"sets_{exercise}"
                )

    st.caption("Select the weight and reps for each set, top to bottom")
    
    set_data = [] #store weight and reps across iterations

    for n in range(nr_of_sets):

        st.markdown(f"**Set {n+1}**")
        col1, col2 = st.columns(2, gap="small")

        with col1:
            st.caption("Weight")
            weight = st.number_input(
                "Weight",
                min_value=1.0,
                max_value=200.0,
                value=20.0,
                step=0.5,
                format="%.1f",
                key=f"weight_{exercise}_{n}",
                label_visibility="collapsed",
            )

        with col2:
            st.caption("Repetitions")
            reps = st.number_input(
                "Reps",
                min_value=1,
                max_value=30,
                value=10,
                key=f"reps_{exercise}_{n}",
                label_visibility="collapsed",
            )

        set_data.append({"weight": weight, "reps": reps})

    with st.container(horizontal=True):
        st.button(key="session_form_button", label="Done", on_click=next_exercise, args=(exercise, set_data))
        # if canceling in the exercise fillout form, simply return to exercise selection
        st.button("Cancel", on_click=nav.go_to_select_exercises, args=(st.session_state.workout_type, st.session_state.selected_date))

def show_currently_selected_exercises():

    exercise_names = [
    exercise["exercise_name"]
    for exercise in st.session_state.results
    ]

    st.dataframe(
        pd.DataFrame(exercise_names, columns=["Exercise"]),
        use_container_width=True,
        hide_index=True
    )

def submit_exercises():

    jf_session.add_training_session(st.session_state.results, st.session_state.workout_type, st.session_state.selected_date)

    # after session is added, backup data can be cleared
    jf_backup.clear_temp_data()
    
    # after session is added update which session to show details of
    # since it will most likely be this new one

    # if page is refreshed session_filter will not be initialized so default it back to all
    if "session_filter" not in st.session_state: 
        st.session_state.session_filter = "all"
    
    most_recent_session = jf_session.get_training_sessions(1, st.session_state.session_filter)
    if len(most_recent_session)!=0:
        most_recent_session_date = most_recent_session[0]["date"]
        st.session_state.show_details_of_session = most_recent_session_date
    else:
        st.session_state.show_details_of_session = None

    # go to home page after submission
    nav.go_to_home()

# in order to be able to cancel temp data must be cleared otherwise we will just return back to select exercises
def cancel_submission():
    jf_backup.clear_temp_data()
    nav.go_to_home()