from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)


def init_db():
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            course TEXT,
            marks INTEGER,
            attendance INTEGER
        )
    """)

    conn.commit()
    conn.close()


init_db()


@app.route("/")
def home():
    search = request.args.get("search", "")

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    if search:
        cursor.execute(
            "SELECT * FROM students WHERE name LIKE ?",
            ("%" + search + "%",)
        )
    else:
        cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(marks) FROM students")
    average_marks = cursor.fetchone()[0] or 0

    cursor.execute("SELECT AVG(attendance) FROM students")
    average_attendance = cursor.fetchone()[0] or 0

    conn.close()

    return render_template(
        "index.html",
        students=students,
        total_students=total_students,
        average_marks=round(average_marks, 1),
        average_attendance=round(average_attendance, 1),
        search=search
    )


@app.route("/add", methods=["POST"])
def add_student():
    name = request.form["name"]
    course = request.form["course"]
    marks = request.form["marks"]
    attendance = request.form["attendance"]

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO students (name, course, marks, attendance) VALUES (?, ?, ?, ?)",
        (name, course, marks, attendance)
    )

    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/delete/<int:id>")
def delete_student(id):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE id = ?", (id,))

    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        course = request.form["course"]
        marks = request.form["marks"]
        attendance = request.form["attendance"]

        cursor.execute("""
            UPDATE students
            SET name = ?, course = ?, marks = ?, attendance = ?
            WHERE id = ?
        """, (name, course, marks, attendance, id))

        conn.commit()
        conn.close()

        return redirect("/")

    cursor.execute("SELECT * FROM students WHERE id = ?", (id,))
    student = cursor.fetchone()

    conn.close()

    return render_template("edit.html", student=student)

@app.route("/performance/<int:id>")
def performance(id):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students WHERE id = ?", (id,))
    student = cursor.fetchone()

    conn.close()

    marks = student[3]
    attendance = student[4]

    if marks >= 80 and attendance >= 75:
        performance = "Excellent Performance 🌟"
        suggestion = "Keep up the great work! Continue regular revision and practice."

    elif marks >= 60 and attendance >= 60:
        performance = "Good Performance 👍"
        suggestion = "Your performance is good. Focus more on weak subjects and maintain attendance."

    else:
        performance = "Needs Improvement 📚"
        suggestion = "Increase study time, revise regularly, and improve attendance."

    return render_template(
        "performance.html",
        student=student,
        performance=performance,
        suggestion=suggestion
    )
if __name__ == "__main__":
    app.run(debug=True)