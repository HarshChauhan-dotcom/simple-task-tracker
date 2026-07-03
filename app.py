import streamlit as st
import sqlite3

# connect to database file
db = sqlite3.connect("tasks.db", check_same_thread=False)
cursor = db.cursor()

# make table if it's not there
cursor.execute("""
    CREATE TABLE IF NOT EXISTS my_tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        task_text TEXT, 
        status TEXT
    )
""")
db.commit()

st.title("📝 Simple Task Tracker")

# get all tasks for the stats at the top
cursor.execute("SELECT * FROM my_tasks")
all_tasks = cursor.fetchall()

# count tasks manually
total = len(all_tasks)
done = 0
for t in all_tasks:
    if t[2] == "Completed":
        done = done + 1
pending = total - done

# show stats in columns
m1, m2, m3 = st.columns(3)
m1.metric("Total Tasks", total)
m2.metric("Pending", pending)
m3.metric("Done", done)

# show progress bar if there are tasks
if total > 0:
    pct = done / total
    st.progress(pct, text=f"{int(pct*100)}% finished")

st.write("---")

# This function runs when you click "Add Task"
# It saves the task, then completely clears the input box
def save_task():
    text = st.session_state.my_input_box
    if text != "":
        cursor.execute("INSERT INTO my_tasks (task_text, status) VALUES (?, ?)", (text, "Pending"))
        db.commit()
    # This line clears the text box instantly
    st.session_state.my_input_box = ""

# The input box uses a 'key' so we can clear it in the function above
st.text_input("What is the next task?", key="my_input_box", on_change=save_task)
st.button("Add Task", on_click=save_task)

st.write("---")

# show the list of tasks
for row in all_tasks:
    tid = row[0]
    tname = row[1]
    tstatus = row[2]
    
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        if tstatus == "Completed":
            st.write(f"~~{tname}~~")
        else:
            st.write(tname)
            
    with col2:
        if tstatus == "Pending":
            if st.button("Complete", key=f"c_{tid}"):
                cursor.execute("UPDATE my_tasks SET status = 'Completed' WHERE id = ?", (tid,))
                db.commit()
                st.rerun()
        else:
            st.write("✅")
            
    with col3:
        if st.button("Delete", key=f"d_{tid}"):
            cursor.execute("DELETE FROM my_tasks WHERE id = ?", (tid,))
            db.commit()
            st.rerun()