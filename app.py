# Eden Reviews — a local reviews app
#
# A place where anyone in town can log in and leave a review for any
# business or place in their zip code, so the whole town can see other
# people's comments and concerns about local businesses.
#
# **This is a DEMO.** All businesses, people and reviews are fictional
# sample data only. There are no real payments and no card fields
# anywhere in this project.

import os
import sqlite3
from flask import (
    Flask, g, render_template, request, redirect, url_for, session, flash
)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "eden-reviews-dev-key-change-this-before-going-live"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB = os.path.join(BASE_DIR, "eden_reviews.db")

CATEGORIES = [
    "Restaurants", "Shops", "Auto", "Salons",
    "Services", "Grocery", "Health", "Home",
]
CONCERNS = [
    "Food", "Service", "Cleanliness", "Price",
    "Wait time", "Quality", "Other",
]
ZIPS = ["27288", "27289", "27027"]

# ---------------------------------------------------------------- db ----
def get_db_path():
    return app.config.get("DATABASE", DEFAULT_DB)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(get_db_path())
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(get_db_path())
    db.row_factory = sqlite3.Row
    db.executescript("""
        DROP TABLE IF EXISTS users;
        DROP TABLE IF EXISTS businesses;
        DROP TABLE IF EXISTS reviews;

        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'reviewer'
        );

        CREATE TABLE businesses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            zip_code TEXT NOT NULL,
            address TEXT NOT NULL,
            phone TEXT NOT NULL,
            hours TEXT NOT NULL,
            description TEXT NOT NULL,
            owner_id INTEGER
        );

        CREATE TABLE reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            business_id INTEGER NOT NULL,
            author_name TEXT NOT NULL,
            user_id INTEGER,
            rating INTEGER NOT NULL,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            concern TEXT NOT NULL,
            helpful INTEGER NOT NULL DEFAULT 0,
            reported INTEGER NOT NULL DEFAULT 0,
            hidden INTEGER NOT NULL DEFAULT 0,
            owner_reply TEXT,
            created TEXT NOT NULL,
            FOREIGN KEY (business_id) REFERENCES businesses (id)
        );
    """)
    seed_users(db)
    seed_businesses(db)
    seed_reviews(db)
    db.commit()
    db.close()


def seed_users(db):
    users = [
        ("Demo Reviewer", "reviewer@eden.com", "reviewer123", "reviewer"),
        ("Demo Owner", "owner@eden.com", "owner123", "owner"),
        ("Demo Admin", "admin@eden.com", "admin123", "admin"),
    ]
    for name, email, password, role in users:
        db.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
            (name, email, generate_password_hash(password), role),
        )


def seed_businesses(db):
    # All fictional. No real Eden business names are used anywhere.
    businesses = [
        ("Maple Street Diner", "Restaurants", "27288",
         "123 Maple Street, Eden, NC", "(336) 555-0142",
         "Mon-Sat 7am-8pm, Sun 8am-2pm",
         "Family diner with breakfast all day and homemade pies."),
        ("Cedar Creek Auto Shop", "Auto", "27288",
         "45 Creek Road, Eden, NC", "(336) 555-0187",
         "Mon-Fri 8am-5pm",
         "Oil changes, brakes, tires and honest quotes."),
        ("The Corner Barber Shop", "Salons", "27288",
         "8 Main Street, Eden, NC", "(336) 555-0119",
         "Tue-Sat 9am-6pm",
         "Walk-ins welcome, hot towel shaves on Saturdays."),
        ("Eden Fresh Market", "Grocery", "27288",
         "200 Church Street, Eden, NC", "(336) 555-0163",
         "Daily 7am-9pm",
         "Local produce, meat counter and a small bakery."),
        ("Pine Hollow Hardware", "Home", "27288",
         "77 Bridge Street, Eden, NC", "(336) 555-0128",
         "Mon-Sat 8am-6pm",
         "Tools, paint, garden supplies and free advice."),
        ("Willow Bend Salon & Spa", "Salons", "27288",
         "310 Washington Street, Eden, NC", "(336) 555-0175",
         "Tue-Sat 10am-7pm",
         "Hair, nails and facials."),
        ("Blue Ridge Pizza Co.", "Restaurants", "27288",
         "19 Boone Road, Eden, NC", "(336) 555-0131",
         "Daily 11am-10pm",
         "Hand-tossed pizza, wings and subs."),
        ("Sunny Day Laundromat", "Services", "27288",
         "402 Hamilton Street, Eden, NC", "(336) 555-0196",
         "Daily 6am-10pm",
         "Wash, dry and fold, free Wi-Fi."),
        ("Oak Hill Pharmacy", "Health", "27289",
         "5 Oak Hill Drive, Eden, NC", "(336) 555-0154",
         "Mon-Fri 9am-6pm, Sat 9am-1pm",
         "Family pharmacy with drive-through pickup."),
        ("Green Valley Pet Grooming", "Services", "27027",
         "88 Green Valley Road, Eden, NC", "(336) 555-0171",
         "Tue-Sat 8am-5pm",
         "Baths, haircuts and nail trims for dogs and cats."),
    ]
    for row in businesses:
        db.execute(
            """INSERT INTO businesses
               (name, category, zip_code, address, phone, hours, description)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            row,
        )


def seed_reviews(db):
    # (business_id, author, rating, title, body, concern, helpful, date, owner_reply)
    reviews = [
        (1, "Tara M.", 5, "Best breakfast in town",
         "The pancakes are huge and the coffee never runs out. Our waitress remembered our order from last week.",
         "Food", 12, "2026-12-01", None),
        (1, "James L.", 5, "Pies worth the trip",
         "Got the apple pie to go and it was gone before we got home. Clean tables, friendly staff.",
         "Food", 8, "2026-11-28", None),
        (1, "Denise R.", 4, "Good food, slow on Sundays",
         "Food is always good but Sunday morning is packed and the wait can be 30 minutes.",
         "Wait time", 5, "2026-11-22",
         "Thanks Denise - we added a second cook on Sundays."),
        (1, "Marcus W.", 3, "Okay, a bit pricey",
         "Burger was good but $14 for a burger and fries feels high for Eden.",
         "Price", 2, "2026-11-15", None),
        (2, "Angela P.", 5, "Honest shop",
         "They showed me the old part and explained why it needed changing. No pressure to buy extra work.",
         "Service", 9, "2026-12-02", None),
        (2, "Robert K.", 4, "Fair price on brakes",
         "Brakes done in one day and the price matched the quote. Waiting room is small though.",
         "Price", 4, "2026-11-20", None),
        (2, "Lisa T.", 2, "Took three days for an oil change",
         "Booked an oil change and they kept the car three days waiting on a part they forgot to order.",
         "Wait time", 7, "2026-11-10",
         "Lisa, you are right and I am sorry. We changed how we order parts."),
        (3, "Chris D.", 5, "Best cut I have had in years",
         "Walked in, waited ten minutes, left looking sharp. Fair price too.",
         "Service", 6, "2026-12-03", None),
        (3, "Andre B.", 5, "Saturday shaves are the best",
         "Hot towel shave on Saturday is worth every penny.",
         "Service", 3, "2026-11-25", None),
        (3, "Sam H.", 4, "Good shop, cash only",
         "Great haircut but bring cash - they do not take cards.",
         "Price", 2, "2026-11-18", None),
        (4, "Grace N.", 4, "Fresh veggies",
         "The produce is fresh and the bakery bread is still warm in the morning.",
         "Food", 5, "2026-12-01", None),
        (4, "Paul E.", 3, "Prices went up",
         "Good store but the prices keep climbing. The meat counter is still the best around.",
         "Price", 3, "2026-11-21", None),
        (5, "Henry J.", 5, "They know their stuff",
         "Asked how to fix a leaky faucet and the man walked me through it and sold me the exact part.",
         "Service", 10, "2026-11-30", None),
        (5, "Carol F.", 4, "Small but has everything",
         "Smaller than the big stores but I always find what I need, and the staff actually help.",
         "Service", 4, "2026-11-19", None),
        (6, "Emily S.", 2, "Waited an hour past my time",
         "Booked for 2pm and did not get in the chair until 3. Nobody said sorry.",
         "Wait time", 8, "2026-12-02",
         "Emily, I am sorry. We are fixing our booking so this does not happen again."),
        (6, "Nicole G.", 3, "Nails were fine, price was not",
         "The manicure was good but $65 is too much. I will not be back every month.",
         "Price", 3, "2026-11-24", None),
        (6, "Rosa V.", 4, "Great hair color",
         "My color came out just right and the salon is clean and calm.",
         "Service", 6, "2026-11-27", None),
        (7, "Kevin M.", 5, "Friday night pizza",
         "Hot, fast and the crust is perfect. The wings are a must.",
         "Food", 11, "2026-12-04", None),
        (7, "Dana W.", 4, "Good pizza, loud inside",
         "Pizza is great but it gets loud when the kids' teams come in after games.",
         "Service", 2, "2026-11-26", None),
        (7, "Tyler B.", 5, "Best subs in Eden",
         "The meatball sub is huge. Delivery was 25 minutes.",
         "Food", 7, "2026-11-29", None),
        (8, "Maria C.", 3, "Clean but half the dryers were down",
         "The place is clean and the Wi-Fi works, but four dryers had out-of-order signs.",
         "Cleanliness", 4, "2026-12-01", None),
        (8, "Jerome D.", 2, "Machines ate my quarters",
         "Two washers took my money and did not start. No attendant on site to help.",
         "Service", 9, "2026-11-16",
         "Jerome, come by and I will refund you. We are adding a call button on the wall."),
        (9, "Betty A.", 4, "Fast drive-through",
         "Drive-through pickup is quick and they call when my medicine is ready.",
         "Service", 5, "2026-11-28", None),
        (10, "Hannah Q.", 5, "My dog loves it here",
         "My beagle actually gets excited when we pull in. Gentle with him and the cut is perfect.",
         "Service", 8, "2026-12-03", None),
        (10, "Omar S.", 5, "Great with nervous cats",
         "My cat hates everyone but she came home calm. They texted me photos during the groom.",
         "Service", 6, "2026-11-22", None),
    ]
    for row in reviews:
        db.execute(
            """INSERT INTO reviews
               (business_id, author_name, rating, title, body, concern,
                helpful, created, owner_reply)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8]),
        )


# ------------------------------------------------------------ helpers ----
def current_user():
    if "user_id" in session:
        db = get_db()
        return db.execute(
            "SELECT * FROM users WHERE id = ?", (session["user_id"],)
        ).fetchone()
    return None


def business_stats(business_id):
    db = get_db()
    row = db.execute(
        """SELECT COUNT(*) AS count, AVG(rating) AS avg
           FROM reviews WHERE business_id = ? AND hidden = 0""",
        (business_id,),
    ).fetchone()
    count = row["count"] or 0
    avg = round(row["avg"], 1) if row["avg"] is not None else None
    return count, avg


def with_stats(businesses):
    out = []
    for b in businesses:
        d = dict(b)
        count, avg = business_stats(b["id"])
        d["review_count"] = count
        d["avg_rating"] = avg
        out.append(d)
    return out


def stars(avg):
    if avg is None:
        return "No reviews yet"
    full = int(round(avg))
    return "★" * full + "☆" * (5 - full)


app.jinja_env.globals["stars"] = stars

# ------------------------------------------------------------- routes ----
@app.route("/")
def index():
    db = get_db()
    q = request.args.get("q", "").strip()
    zip_code = request.args.get("zip", "").strip()
    category = request.args.get("category", "").strip()

    sql = "SELECT * FROM businesses WHERE 1=1"
    params = []
    if q:
        sql += " AND (name LIKE ? OR description LIKE ? OR address LIKE ?)"
        params += [f"%{q}%", f"%{q}%", f"%{q}%"]
    if zip_code:
        sql += " AND zip_code = ?"
        params.append(zip_code)
    if category:
        sql += " AND category = ?"
        params.append(category)
    sql += " ORDER BY name"
    businesses = with_stats(db.execute(sql, params).fetchall())

    all_businesses = with_stats(
        db.execute("SELECT * FROM businesses ORDER BY name").fetchall()
    )
    top_rated = sorted(
        [b for b in all_businesses if b["review_count"] >= 2 and b["avg_rating"] is not None and b["avg_rating"] >= 4],
        key=lambda b: (-b["avg_rating"], -b["review_count"]),
    )[:5]
    most_reviewed = sorted(
        all_businesses, key=lambda b: -b["review_count"]
    )[:5]
    concerns = db.execute(
        """SELECT r.*, b.name AS business_name
           FROM reviews r JOIN businesses b ON b.id = r.business_id
           WHERE r.rating <= 2 AND r.hidden = 0
           ORDER BY r.created DESC LIMIT 5"""
    ).fetchall()

    return render_template(
        "index.html",
        businesses=businesses,
        categories=CATEGORIES,
        zips=ZIPS,
        q=q, zip_code=zip_code, category=category,
        top_rated=top_rated,
        most_reviewed=most_reviewed,
        concerns=concerns,
        user=current_user(),
    )


@app.route("/business/<int:business_id>")
def business_detail(business_id):
    db = get_db()
    business = db.execute(
        "SELECT * FROM businesses WHERE id = ?", (business_id,)
    ).fetchone()
    if business is None:
        return "Business not found", 404
    reviews = db.execute(
        """SELECT * FROM reviews
           WHERE business_id = ? AND hidden = 0
           ORDER BY created DESC""",
        (business_id,),
    ).fetchall()
    count, avg = business_stats(business_id)
    return render_template(
        "business.html",
        business=business,
        reviews=reviews,
        review_count=count,
        avg_rating=avg,
        user=current_user(),
    )


@app.route("/business/new", methods=["GET", "POST"])
def add_business():
    user = current_user()
    if user is None:
        flash("Log in first to add a business.")
        return redirect(url_for("login"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        zip_code = request.form.get("zip_code", "").strip()
        address = request.form.get("address", "").strip()
        phone = request.form.get("phone", "").strip()
        hours = request.form.get("hours", "").strip()
        description = request.form.get("description", "").strip()
        if not name or category not in CATEGORIES or not zip_code or not address:
            flash("Fill in the name, category, zip code and address.")
            return render_template(
                "add_business.html", categories=CATEGORIES, user=user
            )
        db = get_db()
        cur = db.execute(
            """INSERT INTO businesses
               (name, category, zip_code, address, phone, hours, description, owner_id)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, category, zip_code, address, phone, hours, description, user["id"]),
        )
        db.commit()
        flash("Business added. Now it can get reviews.")
        return redirect(url_for("business_detail", business_id=cur.lastrowid))
    return render_template("add_business.html", categories=CATEGORIES, user=user)


@app.route("/business/<int:business_id>/review/new", methods=["GET", "POST"])
def add_review(business_id):
    user = current_user()
    if user is None:
        flash("Log in first to leave a review.")
        return redirect(url_for("login"))
    db = get_db()
    business = db.execute(
        "SELECT * FROM businesses WHERE id = ?", (business_id,)
    ).fetchone()
    if business is None:
        return "Business not found", 404
    if request.method == "POST":
        try:
            rating = int(request.form.get("rating", "0"))
        except ValueError:
            rating = 0
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "").strip()
        concern = request.form.get("concern", "").strip()
        if rating < 1 or rating > 5 or not title or not body or concern not in CONCERNS:
            flash("Give 1 to 5 stars, a title, a written review and a concern.")
            return render_template(
                "add_review.html", business=business,
                concerns=CONCERNS, user=user,
            )
        from datetime import date as _date
        db.execute(
            """INSERT INTO reviews
               (business_id, author_name, user_id, rating, title, body,
                concern, created)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (business_id, user["name"], user["id"], rating, title, body,
             concern, _date.today().isoformat()),
        )
        db.commit()
        flash("Thanks — your review is up for the town to see.")
        return redirect(url_for("business_detail", business_id=business_id))
    return render_template(
        "add_review.html", business=business, concerns=CONCERNS, user=user
    )


@app.route("/review/<int:review_id>/helpful", methods=["POST"])
def mark_helpful(review_id):
    db = get_db()
    review = db.execute(
        "SELECT * FROM reviews WHERE id = ?", (review_id,)
    ).fetchone()
    if review is None:
        return "Review not found", 404
    db.execute(
        "UPDATE reviews SET helpful = helpful + 1 WHERE id = ?", (review_id,)
    )
    db.commit()
    return redirect(url_for("business_detail", business_id=review["business_id"]))


@app.route("/review/<int:review_id>/report", methods=["POST"])
def report_review(review_id):
    db = get_db()
    review = db.execute(
        "SELECT * FROM reviews WHERE id = ?", (review_id,)
    ).fetchone()
    if review is None:
        return "Review not found", 404
    db.execute(
        "UPDATE reviews SET reported = 1 WHERE id = ?", (review_id,)
    )
    db.commit()
    flash("Thanks — the admin will check this review.")
    return redirect(url_for("business_detail", business_id=review["business_id"]))


@app.route("/review/<int:review_id>/reply", methods=["POST"])
def owner_reply(review_id):
    user = current_user()
    if user is None or user["role"] not in ("owner", "admin"):
        flash("Only a business owner or admin can reply.")
        return redirect(url_for("login"))
    db = get_db()
    review = db.execute(
        "SELECT * FROM reviews WHERE id = ?", (review_id,)
    ).fetchone()
    if review is None:
        return "Review not found", 404
    reply = request.form.get("reply", "").strip()
    if not reply:
        flash("Write a reply first.")
        return redirect(url_for("business_detail", business_id=review["business_id"]))
    db.execute(
        "UPDATE reviews SET owner_reply = ? WHERE id = ?", (reply, review_id)
    )
    db.commit()
    flash("Reply posted.")
    return redirect(url_for("business_detail", business_id=review["business_id"]))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "reviewer")
        if role not in ("reviewer", "owner"):
            role = "reviewer"
        if not name or not email or len(password) < 6:
            flash("Give your name, an email, and a password of 6 letters or more.")
            return render_template("register.html", user=current_user())
        db = get_db()
        try:
            cur = db.execute(
                "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
                (name, email, generate_password_hash(password), role),
            )
            db.commit()
        except sqlite3.IntegrityError:
            flash("That email is already signed up. Log in instead.")
            return render_template("register.html", user=current_user())
        session["user_id"] = cur.lastrowid
        flash("Welcome to Eden Reviews.")
        return redirect(url_for("index"))
    return render_template("register.html", user=current_user())


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Wrong email or password.")
            return render_template("login.html", user=current_user())
        session["user_id"] = user["id"]
        flash("You are logged in.")
        return redirect(url_for("index"))
    return render_template("login.html", user=current_user())


@app.route("/logout")
def logout():
    session.clear()
    flash("You are logged out.")
    return redirect(url_for("index"))


@app.route("/admin")
def admin():
    user = current_user()
    if user is None or user["role"] != "admin":
        flash("Admins only.")
        return redirect(url_for("login"))
    db = get_db()
    reported = db.execute(
        """SELECT r.*, b.name AS business_name
           FROM reviews r JOIN businesses b ON b.id = r.business_id
           WHERE r.reported = 1 AND r.hidden = 0
           ORDER BY r.created DESC"""
    ).fetchall()
    hidden = db.execute(
        """SELECT r.*, b.name AS business_name
           FROM reviews r JOIN businesses b ON b.id = r.business_id
           WHERE r.hidden = 1
           ORDER BY r.created DESC"""
    ).fetchall()
    all_reviews = db.execute(
        """SELECT r.*, b.name AS business_name
           FROM reviews r JOIN businesses b ON b.id = r.business_id
           ORDER BY r.created DESC"""
    ).fetchall()
    return render_template(
        "admin.html", reported=reported, hidden=hidden,
        all_reviews=all_reviews, user=user,
    )


@app.route("/admin/review/<int:review_id>/hide", methods=["POST"])
def admin_hide(review_id):
    user = current_user()
    if user is None or user["role"] != "admin":
        return redirect(url_for("login"))
    db = get_db()
    db.execute(
        "UPDATE reviews SET hidden = 1, reported = 0 WHERE id = ?", (review_id,)
    )
    db.commit()
    flash("Review hidden.")
    return redirect(url_for("admin"))


@app.route("/admin/review/<int:review_id>/keep", methods=["POST"])
def admin_keep(review_id):
    user = current_user()
    if user is None or user["role"] != "admin":
        return redirect(url_for("login"))
    db = get_db()
    db.execute(
        "UPDATE reviews SET reported = 0 WHERE id = ?", (review_id,)
    )
    db.commit()
    flash("Review kept — report cleared.")
    return redirect(url_for("admin"))


if __name__ == "__main__":
    if not os.path.exists(get_db_path()):
        with app.app_context():
            init_db()
    app.run(debug=True)
