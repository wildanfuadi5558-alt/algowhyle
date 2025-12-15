from flask import session, flash, redirect, url_for
from functools import wraps

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Silakan login terlebih dahulu.", "error")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper
