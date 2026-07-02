from flask import Flask, render_template, request, redirect
from flask_mysqldb import MySQL

app = Flask(__name__)

# -----------------------------
# MySQL Configuration
# -----------------------------
app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = "root"
app.config["MYSQL_DB"] = "attendance_db"

mysql = MySQL(app)

# -----------------------------
# Home
# -----------------------------
@app.route("/")
def home():
    return render_template("index.html")


# -----------------------------
# Register Employee
# -----------------------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        department = request.form["department"]
        designation = request.form["designation"]
        email = request.form["email"]
        phone = request.form["phone"]

        cursor = mysql.connection.cursor()

        cursor.execute("""
            INSERT INTO employees
            (name, department, designation, email, phone)
            VALUES (%s,%s,%s,%s,%s)
        """, (name, department, designation, email, phone))

        mysql.connection.commit()
        cursor.close()

        return redirect("/employees")

    return render_template("register.html")


# -----------------------------
# Employee List
# -----------------------------


@app.route("/employees")
def employees():

    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM employees")

    employee_data = cursor.fetchall()

    cursor.close()

    return render_template("employees.html",
                           employees=employee_data)


# -----------------------------
# Edit Employee
# -----------------------------

@app.route("/edit/<int:id>")
def edit(id):

    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM employees WHERE id=%s", (id,))

    employee = cursor.fetchone()

    cursor.close()

    return render_template("edit.html",
                           employee=employee)


# -----------------------------
# Update Employee
# -----------------------------
@app.route("/update/<int:id>", methods=["POST"])
def update(id):

    name = request.form["name"]
    department = request.form["department"]
    designation = request.form["designation"]
    email = request.form["email"]
    phone = request.form["phone"]

    cursor = mysql.connection.cursor()

    cursor.execute("""
        UPDATE employees
        SET
            name=%s,
            department=%s,
            designation=%s,
            email=%s,
            phone=%s
        WHERE id=%s
    """, (name, department, designation, email, phone, id))

    mysql.connection.commit()

    cursor.close()

    return redirect("/employees")


# -----------------------------
# Delete Employee
# -----------------------------
@app.route("/delete/<int:id>")
def delete(id):

    cursor = mysql.connection.cursor()

    cursor.execute("DELETE FROM employees WHERE id=%s", (id,))

    mysql.connection.commit()

    cursor.close()

    return redirect("/employees")


# -----------------------------
# Mark Attendance Page
# -----------------------------
@app.route("/attendance/<int:id>")
def mark_attendance(id):

    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM employees WHERE id=%s", (id,))

    employee = cursor.fetchone()

    cursor.close()

    if employee is None:
        return "Employee Not Found"

    return render_template("attendance.html",
                           employee=employee)


# -----------------------------
# Save Attendance
# -----------------------------
@app.route("/save_attendance", methods=["POST"])
def save_attendance():

    employee_id = request.form["employee_id"]
    date = request.form["date"]
    status = request.form["status"]

    cursor = mysql.connection.cursor()

    cursor.execute("""
        INSERT INTO attendance
        (employee_id, date, status)
        VALUES (%s,%s,%s)
    """, (employee_id, date, status))

    mysql.connection.commit()

    cursor.close()

    return redirect("/attendance_list")




# -----------------------------
# Attendance Report
# -----------------------------
@app.route("/attendance_list")
def attendance_list():

    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT
            attendance.id,
            employees.name,
            attendance.date,
            attendance.status
        FROM attendance
        INNER JOIN employees
        ON employees.id = attendance.employee_id
        ORDER BY attendance.date DESC
    """)

    attendance_data = cursor.fetchall()

    cursor.close()

    return render_template("attendance_list.html",
                           attendance=attendance_data)


# -----------------------------
# Delete Attendance
# -----------------------------
@app.route("/delete_attendance/<int:id>")
def delete_attendance(id):

    cursor = mysql.connection.cursor()

    cursor.execute("DELETE FROM attendance WHERE id=%s", (id,))

    mysql.connection.commit()

    cursor.close()

    return redirect("/attendance_list")


# -----------------------------
# Run Application
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)