from flask import Flask, render_template, request, redirect
import mysql.connector
from dotenv import load_dotenv
import os

# Load password from .env file
load_dotenv()
app = Flask(__name__)

# Database connection function
def get_db():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password=os.getenv('MYSQL_PASSWORD'),
        database='todoapp'
    )

# HOME PAGE - Show all tasks
@app.route('/', methods=['GET', 'POST'])
def home():
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        # ADD NEW TASK
        content = request.form['content']
        cursor.execute("INSERT INTO tasks (content, status, completed_on) VALUES (%s, %s, %s)", (content, 'PENDING', None))
        conn.commit()
    
    # GET ALL TASKS
    cursor.execute("SELECT id, content, created_on, status, completed_on FROM tasks ORDER BY id DESC")
    tasks = cursor.fetchall()
    
    conn.close()
    return render_template('index.html', tasks=tasks)

#For status toggle - 'COMPLETED' / 'PENDING'
@app.route('/toggleStatus/<int:id>' , methods=['POST'])
def toggleStatus(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM tasks where id= %s",(id,))
    task = cursor.fetchone()

    if not task:
        conn.close()
        return redirect('/')  
    
    current_status = task[0]
    if current_status=='PENDING':
        toggled_status='COMPLETED'
        cursor.execute("UPDATE tasks SET status = %s, completed_on= NOW() WHERE id = %s", (toggled_status,id))
    else:
        toggled_status='PENDING'
        cursor.execute("UPDATE tasks SET status = %s, completed_on= NULL WHERE id = %s", (toggled_status,id))
    '''
    (OR)
    toggled_status = 'COMPLTED' if current_status == 'PENDING' else 'PENDING'
    if toggled_status=='COMPLETED':
        cursor.execute("UPDATE tasks SET status = %s, completed_on= NOW() WHERE id = %s", (toggled_status,id))
    else:
        cursor.execute("UPDATE tasks SET status = %s, completed_on= NULL WHERE id = %s", (toggled_status,id))
    '''
    conn.commit()
    conn.close()
    # for displaying the table again with updated values:- status and cmpltd_on
    return redirect('/')

# EDIT TASK - Show form OR save changes
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        # SAVE EDITED TASK -- 3)new content via edit.html 's input
        new_content = request.form['content']
        cursor.execute("UPDATE tasks SET content = %s WHERE id = %s", (new_content, id))
        conn.commit()
        conn.close()
        return redirect('/')
    
    # SHOW EDIT FORM (GET request) -- 1)first time when edit option is clicked fr a task
    cursor.execute("SELECT content FROM tasks WHERE id = %s", (id,))
    task = cursor.fetchone()
    conn.close()
    # 2)linking to edit.html by providingg the id and old content
    return render_template('edit.html', task_content=task[0] if task else '', task_id=id)

# DELETE TASK
@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = %s", (id,))
    conn.commit()
    conn.close()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
