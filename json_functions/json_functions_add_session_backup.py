''' 
functions for json file which stores temporary session information
if the site would be excited in the middle of adding a new session
therefore each batch of exercises is added incrementally to this temp json, if applicable
'''
import supabase_utils.file_handling as sb_fh

PATH = "data/temporary_session_data.json"

NAME = "backup_session_data"

def load_temp_session_data():
    '''wrapper for the file download in supabase utils'''
    return sb_fh.download_data_from_supabase_bucket(PATH, NAME)

def write_temp_session_data(data):
    '''wrapper for the file upload in supabase utils'''
    sb_fh.upload_data_to_supabase_bucket(data, PATH, NAME)

def temp_data_exists():
    data = load_temp_session_data()
    return len(data["training_sessions"]) > 0

def clear_temp_data():
    # after session has been submitted, temp data can be cleared
    
    data = load_temp_session_data()
    if len(data["training_sessions"]) > 0: 

        empty_data = {"training_sessions": [], "workout_type": "None", "selected_date": "None"}
        write_temp_session_data(empty_data)

def add_temp_data(data):
    write_temp_session_data(data)