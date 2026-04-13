from flask import Flask, render_template, request, redirect, session
import json
from datetime import datetime, timedelta
import os
app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

app = Flask(__name__)
app.secret_key = "secret123"

# Load data
def load_books():
    with open("books.json") as f:
        return json.load(f)

def save_books(data):
    with open("books.json", "w") as f:
        json.dump(data, f, indent=4)

# HOME PAGE
@app.route("/")
def home():
    books = load_books()
    query = request.args.get("search")

    if query:
        books = [b for b in books if query.lower() in b["title"].lower()]

    return render_template("index.html", books=books)

# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        session["user"] = user
        return redirect("/")
    return render_template("login.html")

# HOLD BOOK
@app.route("/hold/<int:id>")
def hold(id):
    books = load_books()
    for b in books:
        if b["id"] == id:
            if b["stock"] > 0:
                b["stock"] -= 1
                b["return_date"] = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
                b["holders"].append(session.get("user", "guest"))
    save_books(books)
    return redirect("/")

# DONATE BOOK
@app.route("/donate", methods=["POST"])
def donate():
    books = load_books()
    new_book = {
        "id": len(books) + 1,
        "title": request.form["title"],
        "subject": request.form["subject"],
        "stock": 1,
        "return_date": "",
        "holders": []
    }
    books.append(new_book)
    save_books(books)
    return redirect("/")

# SUGGEST BOOKS
@app.route("/suggest")
def suggest():
    books = load_books()
    return {"suggestions": books[:3]}

app.run(debug=True)