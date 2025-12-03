from flask import session, redirect, url_for, request
from functools import wraps
from cs50 import SQL
import bcrypt

db = SQL("sqlite:///diary.db")

# a wrapper function that lets the user proceed only if they are logged in
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login", next=request.url))
        return f(*args, **kwargs)
    return decorated_function

# a function that checks if the inputed credentials are valid 
def user_check(username, password):
    rows = db.execute("SELECT * from users WHERE username = ?;", username)
    if len(rows) == 1:
            stored_hash = rows[0]["hash"]
            if bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8")):
                 return True
    return False

