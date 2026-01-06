from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'secret'

db = SQLAlchemy(app)

# ---------------- MODELS ----------------
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    roll_no = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100))
    dob = db.Column(db.String(20))

class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer)
    sub1 = db.Column(db.Integer)
    sub2 = db.Column(db.Integer)
    sub3 = db.Column(db.Integer)

# ---------------- ADMIN LOGIN ----------------
@app.route('/', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form['username'] == 'admin' and request.form['password'] == 'admin':
            return redirect('/dashboard')
    return render_template('admin_login.html')

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    students = Student.query.all()
    data = []

    for s in students:
        r = Result.query.filter_by(student_id=s.id).first()
        data.append({
            'id': s.id,            # <--- use student.id for reliable Edit/Delete
            'roll': s.roll_no,
            'name': s.name,
            'dob': s.dob,
            'sub1': r.sub1 if r else '',
            'sub2': r.sub2 if r else '',
            'sub3': r.sub3 if r else '',
            'total': (r.sub1 + r.sub2 + r.sub3) if r else ''
        })

    return render_template('admin_dashboard.html', data=data)


# ---------------- ADD STUDENT ----------------
@app.route('/add-student', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        s = Student(
            roll_no=request.form['roll_no'],
            name=request.form['name'],
            dob=request.form['dob']
        )
        db.session.add(s)
        db.session.commit()
        return redirect('/dashboard')
    return render_template('add_student.html')

# ---------------- ADD RESULT ----------------
@app.route('/add-result', methods=['GET', 'POST'])
def add_result():
    if request.method == 'POST':
        student = Student.query.filter_by(roll_no=request.form['roll_no']).first()
        if student:
            r = Result(
                student_id=student.id,
                sub1=int(request.form['sub1']),
                sub2=int(request.form['sub2']),
                sub3=int(request.form['sub3'])
            )
            db.session.add(r)
            db.session.commit()
        return redirect('/dashboard')
    return render_template('add_result.html')
# ---------------- STUDENT LOGIN ----------------
@app.route('/student', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        roll = request.form['roll_no']
        dob = request.form['dob']

        student = Student.query.filter_by(roll_no=roll, dob=dob).first()
        if not student:
            return "Invalid Roll No or DOB"

        result = Result.query.filter_by(student_id=student.id).first()
        return render_template('student_result.html',
                               student=student,
                               result=result)

    return render_template('student_login.html')
# ---------------- DELETE STUDENT ----------------
# ---------------- DELETE STUDENT ----------------
@app.route('/delete-student/<int:student_id>')
def delete_student(student_id):
    student = Student.query.get(student_id)
    if student:
        # Student ke saare results delete kar do
        Result.query.filter_by(student_id=student.id).delete()
        db.session.delete(student)
        db.session.commit()
    return redirect('/dashboard')

# ---------------- EDIT STUDENT ----------------
# @app.route('/edit-student/<int:student_id>', methods=['GET', 'POST'])
# def edit_student(student_id):
#     student = Student.query.get(student_id)
#     if request.method == 'POST':
#         student.name = request.form['name']
#         student.dob = request.form['dob']
#         db.session.commit()
#         return redirect('/dashboard')
#     return render_template('edit_student.html', student=student)

# ---------------- EDIT STUDENT ----------------
@app.route('/edit-student/<int:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):
    student = Student.query.get(student_id)
    if not student:
        return "Student not found"

    # Get existing result if available
    result = Result.query.filter_by(student_id=student.id).first()

    if request.method == 'POST':
        # Update student info
        student.roll_no = request.form['roll_no']
        student.name = request.form['name']
        student.dob = request.form['dob']
        
        # Update result info
        if result:
            result.sub1 = int(request.form['sub1'])
            result.sub2 = int(request.form['sub2'])
            result.sub3 = int(request.form['sub3'])
        else:
            # Agar result nahi hai to naya create karo
            r = Result(
                student_id=student.id,
                sub1=int(request.form['sub1']),
                sub2=int(request.form['sub2']),
                sub3=int(request.form['sub3'])
            )
            db.session.add(r)

        db.session.commit()
        return redirect('/dashboard')

    # GET request -> show edit page
    return render_template('edit_student.html', student=student, result=result)



# ---------------- RUN ----------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
