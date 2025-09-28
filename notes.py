import streamlit as st
import sqlite3
import pandas as pd

# --- DATABASE SETUP ---

# Function to create a connection to the SQLite database
# It will create the database file if it doesn't exist
def get_db_connection():
    conn = sqlite3.connect('notes.db')
    conn.row_factory = sqlite3.Row # This allows accessing columns by name
    return conn

# Function to initialize the database and create the 'notes' table if it's not there
def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# --- CRUD FUNCTIONS (Create, Read, Update, Delete) ---

# Function to add a new note to the database
def add_note(title, content):
    conn = get_db_connection()
    conn.execute('INSERT INTO notes (title, content) VALUES (?, ?)', (title, content))
    conn.commit()
    conn.close()

# Function to retrieve all notes from the database
def view_all_notes():
    conn = get_db_connection()
    notes = conn.execute('SELECT id, title, content FROM notes ORDER BY id DESC').fetchall()
    conn.close()
    return notes

# Function to delete a note by its ID
def delete_note(note_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM notes WHERE id = ?', (note_id,))
    conn.commit()
    conn.close()


# --- STREAMLIT UI ---

def main():
    # Initialize the database on first run
    init_db()

    st.set_page_config(page_title="Simple Notes App", layout="centered")
    st.title("📝 Simple Notes App")
    st.write("A basic CRUD app using Streamlit and SQLite.")

    # --- 1. CREATE Section: Add a new note ---
    st.subheader("Add a New Note")
    with st.form("note_form", clear_on_submit=True):
        new_title = st.text_input("Title")
        new_content = st.text_area("Content")
        submitted = st.form_submit_button("Add Note")
        
        if submitted:
            if new_title and new_content:
                add_note(new_title, new_content)
                st.success("Note added successfully!")
                # st.rerun() is a good way to force a refresh after a database change
                st.rerun() 
            else:
                st.warning("Please fill in both the title and content.")

    # --- 2. READ Section: Display all notes ---
    st.subheader("Your Notes")
    
    all_notes = view_all_notes()

    if not all_notes:
        st.info("No notes found. Add one above!")
    else:
        # Create a list of note titles for the selectbox
        # We include the ID in the format "ID: Title" to uniquely identify notes
        note_options = {f"{note['id']}: {note['title']}": note for note in all_notes}
        selected_note_key = st.selectbox("Select a note to view or delete", options=note_options.keys())
        
        if selected_note_key:
            selected_note = note_options[selected_note_key]
            
            # Display the selected note in an expander
            with st.expander(f"**{selected_note['title']}**", expanded=True):
                st.write(selected_note['content'])
                
                # --- 3. DELETE Section ---
                if st.button("Delete Note", key=f"delete_{selected_note['id']}", type="primary"):
                    delete_note(selected_note['id'])
                    st.success(f"Note '{selected_note['title']}' deleted!")
                    st.rerun()

# This is the standard entry point for a Python script
if __name__ == '__main__':
    main()
