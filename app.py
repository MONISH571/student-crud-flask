from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "secret_key_123"

# Database config
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users1.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# USER TABLE
class User1(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    dob = db.Column(db.String(20), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    institution = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), nullable=False)


# Create DB
with app.app_context():
    db.create_all()

# WELCOME PAGE
@app.route("/")
def welcome():
    return render_template("welcome.html")

# SIGN UP
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        fullname = request.form["fullname"]
        email = request.form["email"]
        password = request.form["password"]

        # check if email exists
        existing_user = User1.query.filter_by(email=email).first()
        if existing_user:
            flash("Email already registered")
            return redirect("/signup")

        hashed_password = generate_password_hash(password)

        new_user = User1(
            fullname=fullname,
            email=email,
            password=hashed_password
        )

        db.session.add(new_user)
        db.session.commit()

        flash("Account created successfully. Please login.")
        return redirect("/login")

    return render_template("signup.html")

# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User1.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            session["user_name"] = user.fullname
            return redirect("/dashboard")
        else:
            flash("Invalid email or password")
            return redirect("/login")

    return render_template("login.html")

# DASHBOARD (TEMP)
@app.route("/dashboard")
def dashboard():
    if "user_id" in session:
        return render_template(
            "dashboard.html",
            username=session.get("user_name")
        )
    return redirect("/login")

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ADD STUDENT
@app.route("/add-student", methods=["GET", "POST"])
def add_student():
    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":
        student = Student(
            name=request.form["name"],
            age=request.form["age"],
            gender=request.form["gender"],
            dob=request.form["dob"],
            department=request.form["department"],
            institution=request.form["institution"],
            email=request.form["email"],
            phone=request.form["phone"]
        )
        db.session.add(student)
        db.session.commit()
        flash("Student added successfully")
        return redirect("/students")

    return render_template("add_student.html")


# VIEW STUDENTS
@app.route("/students")
def students():
    if "user_id" not in session:
        return redirect("/login")

    students = Student.query.all()
    return render_template("students.html", students=students)


# EDIT STUDENT
@app.route("/edit-student/<int:id>", methods=["GET", "POST"])
def edit_student(id):
    if "user_id" not in session:
        return redirect("/login")

    student = Student.query.get_or_404(id)

    if request.method == "POST":
        student.name = request.form["name"]
        student.age = request.form["age"]
        student.gender = request.form["gender"]
        student.dob = request.form["dob"]
        student.department = request.form["department"]
        student.institution = request.form["institution"]
        student.email = request.form["email"]
        student.phone = request.form["phone"]

        db.session.commit()
        flash("Student updated successfully")
        return redirect("/students")

    return render_template("edit_student.html", student=student)


# DELETE STUDENT
@app.route("/delete-student/<int:id>")
def delete_student(id):
    if "user_id" not in session:
        return redirect("/login")

    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted successfully")
    return redirect("/students")





if __name__ == "__main__":
    app.run(debug=True)
