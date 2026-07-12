from flask import Flask,render_template,url_for,redirect,request
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"]= "mysql+pymysql://root:root123@127.0.0.1/librarysystem"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False
db = SQLAlchemy(app)

class Students(db.Model):
    student_id= db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    mobile = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    address = db.Column(db.String(100), nullable=False)
    birthday = db.Column(db.Date)

class Books(db.Model):
    book_id = db.Column(db.Integer, primary_key=True)
    title= db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    genre = db.Column(db.String(50), nullable=False)
    publication_year= db.Column(db.Date)

class Borrowed_Books(db.Model):
    borrow_id= db.Column(db.Integer, primary_key=True)
    student_id =db.Column(db.Integer, db.ForeignKey('students.student_id'), nullable = False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.book_id'), nullable = False)
    borrow_date = db.Column(db.Date, default = datetime.utcnow)
    return_date = db.Column(db.Date)

with app.app_context():
    db.create_all()



@app.route("/")
def index():

    records = db.session.query(
        Borrowed_Books,
        Students,
        Books
    ).join(
        Students,
        Borrowed_Books.student_id == Students.student_id
    ).join(
        Books,
        Borrowed_Books.book_id == Books.book_id
    ).all()

    return render_template(
        "index.html",
        records=records
    )

@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        student = Students(
            student_id=request.form["student_id"],
            name=request.form["name"],
            email=request.form["email"],
            mobile=request.form["mobile"],
            gender=request.form["gender"],
            address=request.form["address"],
            birthday=request.form["birthday"]
        )

        db.session.add(student)
        db.session.flush()

        # This is book info

        book = Books(
            book_id=request.form["book_id"],
            title=request.form["title"],
            author=request.form["author"],
            genre=request.form["genre"],
            publication_year=request.form["publication_year"]
        )

        db.session.add(book)
        db.session.flush()
        ## this is for borrow details

        borrow = Borrowed_Books(
            student_id=request.form["student_id"],
            book_id=request.form["book_id"],
            borrow_date=request.form["borrow_date"],
            return_date=request.form["return_date"]
        )

        db.session.add(borrow)
        db.session.add(student)
        db.session.add(book)

        ## this is for saving content
        db.session.commit()

        return redirect(url_for("index"))
    return render_template("add.html")

@app.route("/edit/<int:borrow_id>", methods=["GET","POST"])
def edit(borrow_id):
    borrow = Borrowed_Books.query.get_or_404(borrow_id)
    student = Students.query.get_or_404(borrow.student_id)
    book = Books.query.get_or_404(borrow.book_id)

    if request.method == "POST":

        student.name = request.form["name"]
        student.email = request.form["email"]
        student.mobile = request.form["mobile"]
        student.gender = request.form["gender"]
        student.address = request.form["address"]
        student.birthday = request.form["birthday"]

        book.title = request.form["title"]
        book.author = request.form["author"]
        book.genre = request.form["genre"]
        book.publication_year = request.form["publication_year"]

        borrow.borrow_date = request.form["borrow_date"]
        borrow.return_date = request.form["return_date"]

        db.session.commit()

        return redirect(url_for("index"))

    return render_template(
        "edit.html",
        student=student,
        book=book,
        borrow=borrow
    )

@app.route("/delete/<int:borrow_id>")
def delete(borrow_id):
    record = Borrowed_Books.query.get_or_404(borrow_id)
    db.session.delete(record)
    db.session.commit()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)