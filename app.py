import sqlite3
from flask import Flask, render_template, request

app = Flask(__name__)
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            roll TEXT,
            dept TEXT,
            year TEXT
        )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS marks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      roll TEXT,
      subject TEXT,
      marks INTEGER
    )
    ''')


    cursor.execute('''
    CREATE TABLE IF NOT EXISTS courses (
     id INTEGER PRIMARY KEY AUTOINCREMENT,
     course_name TEXT UNIQUE

    )
    ''')

    conn.commit()
    conn.close()

init_db()

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']




        if username == 'admin' and password == '1234':
          return render_template('dashboard.html')


        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE roll=?", (username,))
        student = cursor.fetchone()

        conn.close()

        if student and password == username:
         conn = sqlite3.connect('database.db')
         cursor = conn.cursor()


         cursor.execute("SELECT subject, marks FROM marks WHERE roll=?", (username,))
         marks = cursor.fetchall()

         total = sum([m[1] for m in marks])
         percentage = total / len(marks) if marks else 0

         conn.close()

         return render_template(
         'student_dashboard.html',
          student=student,
          marks=marks,
          total=total,
          percentage=percentage
         )

        else:
         return "Invalid Credentials"    


    return render_template('login.html')
@app.route('/add_student', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form['name']
        roll = request.form['roll']
        dept = request.form['dept']
        year = request.form['year']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO students (name, roll, dept, year) VALUES (?, ?, ?, ?)",
            (name, roll, dept, year)
        )

        conn.commit() 

        return render_template('success.html', message=f"Student {name} added successfully!")

    return render_template('add_student.html')

@app.route('/view_students')
def view_students():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()
    conn.close()
    return render_template('view_students.html', students=data)

@app.route('/add_course', methods=['GET', 'POST'])
def add_course():
    if request.method == 'POST':
        course = request.form['course']

        try:
            with sqlite3.connect('database.db') as conn:
                 cursor = conn.cursor()
                 cursor.execute("INSERT INTO courses (course_name) VALUES (?)", (course,))
                 conn.commit()

            return render_template('success.html', message="Course added successfully!")

        except sqlite3.IntegrityError:
            return render_template('add_course.html', error="⚠️ Course already exists!")

    return render_template('add_course.html')


@app.route('/view_courses')
def view_courses():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM courses")
    courses = cursor.fetchall()

    conn.close()

    return render_template('view_courses.html', courses=courses)

@app.route('/add_marks', methods=['GET', 'POST'])
def add_marks():
    if request.method == 'POST':
        roll = request.form['roll']
        subject = request.form['subject']
        marks = request.form['marks']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO marks (roll, subject, marks) VALUES (?, ?, ?)",
            (roll, subject, marks)
        )

        conn.commit()
        conn.close()

        return "Marks added successfully!"

    return render_template('add_marks.html')


@app.route('/delete_student/<int:id>')
def delete_student(id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return render_template('delete_success.html')

@app.route('/edit_student/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        name = request.form['name']
        roll = request.form['roll']
        dept = request.form['dept']
        year = request.form['year']

        cursor.execute(
            "UPDATE students SET name=?, roll=?, dept=?, year=? WHERE id=?",
            (name, roll, dept, year, id)
        )

        conn.commit()
        conn.close()

        return "Student updated successfully!"

    cursor.execute("SELECT * FROM students WHERE id=?", (id,))
    student = cursor.fetchone()
    conn.close()

    return render_template('edit_student.html', student=student)


@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')





if __name__ == '__main__':
    app.run(debug=True)

