import streamlit as st

import json_functions.json_functions_exercises as jf_exercises
import json_functions.json_functions_sessions as jf_session
import json_functions.json_functions_add_session_backup as jf_backup

import navigation as nav
from datetime import date

def select_exercise_type():

    st.subheader(f"{st.session_state.workout_type.capitalize()} session {st.session_state.selected_date}")
    
    # if previous exercises are selected, remove option to select them again
    
    available_exercises = jf_exercises.get_exercises_by_type(st.session_state.workout_type)
    available_exercises = filter_out_options()

    exercises = st.multiselect(
    "Select exercises",
    [*available_exercises], 
    accept_new_options=True,
    )
    new_exercises = [name for name in exercises if name not in available_exercises] # if new exercise is added, put in exercises.json


    with st.container(horizontal=True):
            st.button("Add selected exercises", on_click=add_exercises_to_session, args=(exercises,new_exercises), disabled=not exercises)
            # canceling in the exercise selection clears existing temp data and then returns home
            st.button("Cancel", on_click=confirm_cancel)

            if "confirmed_cancel" not in st.session_state:
                st.session_state.confirmed_cancel = False
            
            if st.session_state.confirmed_cancel:
                st.session_state.confirmed_cancel = False
                cancel_submission()


    # if selected exercise, show currently selected
    if len(st.session_state.results) > 0:
        
        st.subheader("Current exercises:")
        show_currently_selected_exercises() 

        # pressing submit calls confirmation dialog which sets the confirmed states
        st.button("Submit Exercises", on_click=confirm_submission)

        if "confirmed_submit" not in st.session_state:
            st.session_state.confirmed_submit = False

        if st.session_state.confirmed_submit:
            st.session_state.confirmed_submit = False
            submit_exercises()
           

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
        
def add_exercises_to_session(exercises, new_exercises):

    #Add empty exercises and return to select exercises page

    # add any new exercises to database
    jf_exercises.add_exercises(new_exercises, st.session_state.workout_type)
    
    for exercise in exercises:
         st.session_state.results.append(
                {
                    "exercise_name" : exercise,
                    # default placeholder set
                    "sets": [
                        {
                            "weight": 20.0,
                            "reps": 10
                        },
                    ]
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

    # should need rerun to show the added exercises
    st.rerun()
   
def show_currently_selected_exercises(): 

    for exercise in st.session_state.results:

        col1, col2 = st.columns([1,1])

        with col1:
            l = len(exercise["sets"])
            if l == 1: 
                st.write(f"{exercise["exercise_name"]}, 1 set")
            else:
                st.write(f"{exercise["exercise_name"]}, {l} sets")

        with col2:
            if st.button("Edit", key=f"edit_{exercise['exercise_name']}"):
                nav.go_to_edit_weight_and_reps(
                    exercise["exercise_name"]
                )

        st.divider()
  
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
    st.rerun()

# in order to be able to cancel temp data must be cleared otherwise we will just return back to select exercises
def cancel_submission():
    jf_backup.clear_temp_data()
    nav.go_to_home()
    st.rerun()

def edit_exercise():
    name = st.session_state.edit_exercise
    for exercise in st.session_state.results:
        if exercise["exercise_name"] == name:
            sets = exercise["sets"]
            break

    edited_sets = [] # empty sets, that will be filled out by previous values + any new changes

    number_of_sets = st.number_input(
        "Number of sets",
        min_value=1,
        max_value=20,
        value=len(sets),
        step=1,
        key=f"number_of_sets_{name}"
    )

    st.caption("Edit sets")

    for i in range(number_of_sets):

# Use existing values if the set already exists
        if i < len(sets):
            default_weight = float(sets[i]["weight"])
            default_reps = int(sets[i]["reps"])
        else:
            default_weight = 0.0
            default_reps = 10

        st.write(f"**Set {i+1}**")

        col1, col2 = st.columns(2)

        with col1:
            weight = st.number_input(
                "Weight",
                min_value=0.0,
                step=0.5,
                value=default_weight,
                key=f"weight_{name}_{i}"
            )

        with col2:
            reps = st.number_input(
                "Reps",
                min_value=1,
                value=default_reps,
                key=f"reps_{name}_{i}"
            )

        # any values edited or not are saved 
        edited_sets.append({
            "weight": weight,
            "reps": reps
        })

    with st.container(horizontal=True, vertical_alignment="center"):
        # if done exercise sets are updated which points to the same ones as in session results
        if st.button("Done", key=f"done_{name}"):

            exercise["sets"] = edited_sets

            # add session backup, will overwrite current backup with each new result
            # also need to backup which current type of session is being added, and the date
            backup_data = {"training_sessions": st.session_state.results, 
                        "workout_type": st.session_state.workout_type,
                        "selected_date": st.session_state.selected_date}
                    
            jf_backup.add_temp_data(backup_data)

            nav.go_to_select_exercises(st.session_state.workout_type, st.session_state.selected_date)

            st.rerun()

    
        if st.button("Cancel", key=f"cancel_{name}"):

            nav.go_to_select_exercises(st.session_state.workout_type, st.session_state.selected_date)

            st.rerun()

def filter_out_options():

    ''' filters out selection options based on already selected ones '''

    result = jf_exercises.get_exercises_by_type(
        st.session_state.workout_type
    )

    # Get existing exercise names
    existing_exercises = {
        exercise["exercise_name"]
        for exercise in st.session_state.get("results", [])
    }

    # Filter out already selected exercises
    available_exercises = [
        name for name in result
        if name not in existing_exercises
    ]

    return available_exercises

# confirmation for submiting session
@st.dialog("Confirm Submission")
def confirm_submission():
    st.write("Are you sure you want to submit?")

    if st.button("Submit", type="primary"):
        st.session_state.confirmed_submit = True
        st.rerun()

    if st.button("Cancel"):
        st.rerun()

# confirmation for submiting session
@st.dialog("Confirm Cancel")
def confirm_cancel():
    st.write("Are you sure you want to remove session?")

    if st.button("Submit", type="primary"):
        st.session_state.confirmed_cancel = True
        st.rerun()

    if st.button("Cancel"):
        st.rerun()


