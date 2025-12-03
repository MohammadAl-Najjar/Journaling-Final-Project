from helpers import login_required, user_check
from flask import Flask, render_template, session, request, redirect, url_for, flash
from flask_session import Session
from cs50 import SQL
import secrets
import bcrypt

app = Flask(__name__)

# app configuration
app.secret_key = secrets.token_hex(16)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
app.debug = True

# session start 
Session()

# database start
db = SQL("sqlite:///diary.db")

@app.route("/")
@login_required
def index():
    name = db.execute("SELECT username FROM users WHERE id = ?;", session["user_id"])[0]["username"]
    return render_template("index.html", name=name)

@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        # checks for username and password input
        if not username or not password:
            flash("Please enter both username and password")
            return render_template("login.html")
        # the user exists in the database
        if user_check(username, password):
            session["user_id"] = db.execute("SELECT id FROM users WHERE username = ?;", username)[0]["id"]
            return redirect(url_for("index"))
        # the user doesnt exist in the database
        else:
            flash("Incorrect username or password")
    return render_template("login.html")

@app.route("/register", methods=["POST","GET"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        # checks that the user enters all required fields
        if not username or not password or not confirmation:
            flash("Please enter all required fields")
            return render_template("register.html")
        
        # checks that the password matches the confirmation
        if password != confirmation:
            flash("The password doesn't match the confirmation")
            return render_template("register.html")
        
        # inserting the user into the database
        try:
            hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            db.execute("INSERT INTO users(username, hash) VALUES(?,?);",username, hash)
            session["user_id"] = db.execute("SELECT id FROM users WHERE username = ?;", username)[0]["id"]
            return redirect(url_for("index"))
        
        # returns an alert if the user already exists
        except Exception:
            flash("This username is already used")
            return render_template("register.html")

    return render_template("register.html")

@app.route("/journal", methods=["POST", "GET"])
@login_required
def journal():

    if request.method == "POST":
        
        # get the submitted journal and mood  
        journal = request.form.get("journal")
        mood = request.form.get("mood")

        # check if both journal and mood are inputed
        if not journal or not mood:
            flash("Please fill out the required fields", "danger")
            return render_template("journal.html", name=db.execute("SELECT username FROM users WHERE id = ?;", session["user_id"])[0]["username"])
        
        # insert into journals table inside db 
        try:
            db.execute("INSERT INTO journals(journal, user_id, mood) VALUES(?,?,?);", journal, session["user_id"], mood)
            flash("Jouranl successfully saved", "success")
        except Exception:
            flash("Something went wrong, please try again", "danger")
            return render_template("journal.html", name=db.execute("SELECT username FROM users WHERE id = ?;", session["user_id"])[0]["username"])

    return render_template("journal.html", name=db.execute("SELECT username FROM users WHERE id = ?;", session["user_id"])[0]["username"])

@app.route("/history")
@login_required
def history():
    journals = db.execute("SELECT * FROM journals WHERE user_id = ?;", session["user_id"])
    return render_template("history.html", journals=journals, name=db.execute("SELECT username FROM users WHERE id = ?;", session["user_id"])[0]["username"])

if __name__ == "__main__":
    app.run(debug=True)