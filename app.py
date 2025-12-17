from flask import Flask, render_template, request, redirect, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "super_secret_key"

def get_db_connection():
    conn = sqlite3.connect("hospital.db")
    conn.row_factory = sqlite3.Row
    return conn

def login_required():
    return session.get("admin_logged_in")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        cur = conn.cursor()

        admin = cur.execute(
            "SELECT * FROM admin WHERE username = ? AND password = ?",
            (username, password)
        ).fetchone()

        conn.close()

        if admin:
            session["admin_logged_in"] = True
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/")
def home():
    return redirect("/login")

@app.route("/dashboard")
def dashboard():
    if not login_required():
        return redirect("/login")

    conn = get_db_connection()
    cur = conn.cursor()

    total_patients = cur.execute(
        "SELECT COUNT(*) FROM patients"
    ).fetchone()[0]

    total_doctors = cur.execute(
        "SELECT COUNT(*) FROM doctors"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        total_patients=total_patients,
        total_doctors=total_doctors
    )

@app.route("/patients")
def patients():
    if not login_required():
        return redirect("/login")

    conn = get_db_connection()
    cur = conn.cursor()
    patients = cur.execute("SELECT * FROM patients").fetchall()
    conn.close()
    return render_template("patients.html", patients=patients)

@app.route("/add-patient", methods=["POST"])
def add_patient():
    if not login_required():
        return redirect("/login")

    name = request.form["name"].strip()
    age = request.form["age"]
    gender = request.form["gender"].strip()

    conn = get_db_connection()
    cur = conn.cursor()

    # 🔍 Check for duplicate
    existing = cur.execute(
        "SELECT * FROM patients WHERE name = ? AND age = ? AND gender = ?",
        (name, age, gender)
    ).fetchone()

    if existing:
        conn.close()
        flash("Patient already exists", "error")
        return redirect("/patients")

    # ✅ Insert only if not exists
    cur.execute(
        "INSERT INTO patients (name, age, gender) VALUES (?, ?, ?)",
        (name, age, gender)
    )

    conn.commit()
    conn.close()

    flash("Patient added successfully", "success")
    return redirect("/patients")


@app.route("/delete/<int:id>")
def delete_patient(id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM patients WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    
    return redirect("/patients")

@app.route("/edit/<int:id>")
def edit_patient(id):
    conn = get_db_connection()
    cur = conn.cursor()

    patient = cur.execute(
        "SELECT * FROM patients WHERE id = ?", (id,)
    ).fetchone()

    conn.close()
    return render_template("edit_patient.html", patient=patient)

@app.route("/update/<int:id>", methods=["POST"])
def update_patient(id):
    name = request.form["name"]
    age = request.form["age"]
    gender = request.form["gender"]

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "UPDATE patients SET name = ?, age = ?, gender = ? WHERE id = ?",
        (name, age, gender, id)
    )

    conn.commit()
    conn.close()

    return redirect("/patients")

@app.route("/doctors")
def doctors():
    if not login_required():
        return redirect("/login")

    conn = get_db_connection()
    cur = conn.cursor()

    doctors = cur.execute("SELECT * FROM doctors").fetchall()
    conn.close()

    return render_template("doctors.html", doctors=doctors)

@app.route("/add-doctor", methods=["POST"])
def add_doctor():
    if not login_required():
        return redirect("/login")

    name = request.form["name"].strip()
    specialization = request.form["specialization"].strip()
    experience = request.form["experience"]

    conn = get_db_connection()
    cur = conn.cursor()

    # 🔍 Check duplicate
    existing = cur.execute(
        "SELECT * FROM doctors WHERE name = ? AND specialization = ?",
        (name, specialization)
    ).fetchone()

    if existing:
        conn.close()
        flash("Doctor already exists", "error")
        return redirect("/doctors")

    cur.execute(
        "INSERT INTO doctors (name, specialization, experience) VALUES (?, ?, ?)",
        (name, specialization, experience)
    )

    conn.commit()
    conn.close()

    flash("Doctor added successfully", "success")
    return redirect("/doctors")


@app.route("/delete-doctor/<int:id>")
def delete_doctor(id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM doctors WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return redirect("/doctors")



if __name__ == "__main__":
    app.run(debug=True)
