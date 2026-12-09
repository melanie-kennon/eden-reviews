# Eden Reviews — Eden, NC, Rockingham County
#
# A place where anyone in town can log in and leave a review for any
# business or place in Eden, NC, zip code 27288, Rockingham County,
# so the whole town can see other people's comments and concerns
# about local businesses.
#
# The listings are REAL Eden businesses — real names, real addresses,
# real phone numbers, checked on Places. Reviews come from real users.
# There are no made-up reviews here. Every listing starts empty until
# a real person reviews it.
#
# No real payments and no card fields anywhere in this project.

import os
import sqlite3
from flask import (
    Flask, g, render_template, request, redirect, url_for, session, flash,
    Response,
)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "eden-reviews-dev-key-change-this-before-going-live"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB = os.path.join(BASE_DIR, "eden_reviews.db")

CATEGORIES = [
    "Restaurants", "Shops", "Auto", "Salons",
    "Services", "Grocery", "Health", "Home",
    "Banks", "Gas", "Fitness", "Entertainment",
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
    db.commit()
    db.close()


def seed_users(db):
    users = [
        ("Demo Reviewer", "reviewer@eden.com", "reviewer123", "reviewer"),
        ("Demo Owner", "owner@eden.com", "owner123", "owner"),
        ("Melanie Kennon", "admin@eden.com", "admin123", "admin"),
    ]
    for name, email, password, role in users:
        db.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
            (name, email, generate_password_hash(password), role),
        )


def seed_businesses(db):
    # All REAL Eden, NC businesses in zip code 27288, Rockingham County.
    # Names, addresses, phones and hours checked on Places. No made-up
    # businesses. A blank phone or hours means Places did not list one.
    businesses = [
        ("Fisherman's Galley", "Restaurants", "27288",
         "130 E Meadow Rd, Eden, NC", "(336) 623-2220", "Wed-Sat 3pm - 9pm; Sun 12pm - 9pm",
         "Seafood, steaks and chicken. Family style dining."),
        ("Hardee's", "Restaurants", "27288",
         "262 W Kings Hwy, Eden, NC", "(336) 627-1268", "Mon-Sat 5am - 9pm; Sun 6am - 9pm",
         "Burgers, chicken sandwiches and breakfast biscuits."),
        ("Biscuitville", "Restaurants", "27288",
         "114 W Kings Hwy, Eden, NC", "(336) 627-0267", "Daily 5am - 2pm",
         "Breakfast biscuits, sandwiches and coffee."),
        ("Burger King", "Restaurants", "27288",
         "221 W Kings Hwy, Eden, NC", "(336) 627-5700", "Daily 6am - 10pm",
         "Burgers, fries and drive-through."),
        ("McDonald's", "Restaurants", "27288",
         "640 S Van Buren Rd, Eden, NC", "(336) 612-2235", "",
         "Burgers, fries and drive-through."),
        ("Wendy's", "Restaurants", "27288",
         "639 S Van Buren Rd, Eden, NC", "(336) 627-5085", "Daily 10am - 12am",
         "Burgers, chicken and Frostys."),
        ("KFC", "Restaurants", "27288",
         "123 N. Van Buren Road, Eden, NC", "(336) 623-8414", "Daily 10am - 11pm",
         "Fried chicken, sides and family meals."),
        ("Bojangles", "Restaurants", "27288",
         "631 S Van Buren Road, Eden, NC", "(336) 623-6404", "Daily 5am - 10pm",
         "Chicken, biscuits and breakfast."),
        ("Cook Out", "Restaurants", "27288",
         "659 S Van Buren Rd, Eden, NC", "(866) 547-0011", "Mon-Thu 10:30am - 3am; Fri 10:30am - 4am; Sat 10:30am - 12am; Sun 12am - 4am, 10:30am - 3am",
         "Burgers, barbecue and milkshakes."),
        ("Pizza Hut", "Restaurants", "27288",
         "734 Linden Dr, Eden, NC", "(336) 623-3333", "Mon-Thu 10am - 11pm; Fri-Sat 10am - 12am; Sun 10am - 11pm",
         "Pizza, wings and pasta."),
        ("Papa Johns Pizza", "Restaurants", "27288",
         "659 S. Van Buren Road, Eden, NC", "(336) 623-3737", "Mon-Thu 10:30am - 11pm; Fri-Sat 10:30am - 12am; Sun 10:30am - 11pm",
         "Pizza delivery and carryout."),
        ("Chuck and Charlies Pizza Station 3.0", "Restaurants", "27288",
         "708 Washington St, Eden, NC", "(336) 635-9140", "Tue-Sat 11am - 9pm",
         "Pizza and subs."),
        ("Church Street Station", "Restaurants", "27288",
         "715 Church St, Eden, NC", "(336) 612-2397", "Mon-Fri 6am - 8pm; Sat 6am - 2pm",
         "Local restaurant in Eden."),
        ("One Way Cafe", "Restaurants", "27288",
         "326 E Stadium Dr, Eden, NC", "(336) 623-1545", "",
         "Local cafe in Eden."),
        ("Circle Drive In", "Restaurants", "27288",
         "111 Boone Rd, Eden, NC", "(336) 623-8854", "",
         "Drive-in burgers and shakes."),
        ("629 Pearls and Pours", "Restaurants", "27288",
         "629 Monroe St, Eden, NC", "(336) 589-0851", "",
         "Wine bar and small plates."),
        ("Walmart Supercenter", "Grocery", "27288",
         "304 E Arbor Ln, Eden, NC", "(336) 623-8981", "Daily 6am - 11pm",
         "Groceries, household goods and more."),
        ("Food Lion", "Grocery", "27288",
         "205 E Meadow Rd, Eden, NC", "(336) 623-3294", "Daily 7am - 11pm",
         "Grocery store with meat, produce and bakery."),
        ("Goraya Food Land", "Grocery", "27288",
         "713 Church St, Eden, NC", "(336) 623-2981", "Mon-Fri 7am - 10pm; Sat-Sun 8am - 10pm",
         "Neighborhood grocery store."),
        ("Well Nourished Market", "Grocery", "27288",
         "610 Washington St, Eden, NC", "(336) 656-2800", "",
         "Local market in Eden."),
        ("Advance Auto Parts", "Auto", "27288",
         "735 S Van Buren Rd, Eden, NC", "(336) 627-7060", "Mon-Sat 7:30am - 9pm; Sun 9am - 8pm",
         "Auto parts, batteries and tools."),
        ("AutoZone", "Auto", "27288",
         "640 S Van Buren Rd 6, Eden, NC", "(336) 623-3000", "Mon-Sat 7:30am - 9pm; Sun 8am - 9pm",
         "Auto parts and accessories."),
        ("O'Reilly Auto Parts", "Auto", "27288",
         "239 W Kings Hwy, Eden, NC", "(336) 623-2664", "Mon-Sat 7:30am - 9pm; Sun 9am - 8pm",
         "Auto parts and accessories."),
        ("NAPA Auto Parts - Tires Unlimited", "Auto", "27288",
         "730 S Van Buren Rd, Eden, NC", "(336) 623-8478", "Mon-Fri 7:30am - 5:30pm; Sat 7:30am - 12pm",
         "Auto parts and tires."),
        ("Chatman's Garage", "Auto", "27288",
         "424 Early Ave, Eden, NC", "(336) 623-8739", "Mon-Fri 8am - 5:30pm",
         "Auto repair shop."),
        ("First Choice Tire and Automotive", "Auto", "27288",
         "311 S Van Buren Rd, Eden, NC", "(336) 612-2884", "Mon-Fri 8am - 5pm",
         "Tires and auto repair."),
        ("Scott Automotive", "Auto", "27288",
         "613 Boone Rd, Eden, NC", "(336) 623-9946", "Mon-Fri 8am - 5pm",
         "Auto repair shop."),
        ("Lily Nails", "Salons", "27288",
         "230 W Kings Hwy, Eden, NC", "(336) 623-4043", "Mon-Sat 10am - 6pm",
         "Nail salon."),
        ("Red Nails", "Salons", "27288",
         "660 S Pierce St Ste D, Eden, NC", "(336) 623-3344", "Mon-Sat 10am - 6pm",
         "Nail salon."),
        ("Capelli Salon", "Salons", "27288",
         "7845 Old NC-770, Eden, NC", "(336) 627-6633", "Tue-Thu 9am - 6:30pm; Fri 9am - 2pm",
         "Hair salon."),
        ("Platinum Kutz", "Salons", "27288",
         "201 E Meadow Rd Ste 141, Eden, NC", "(336) 635-9049", "Tue-Fri 9am - 6pm; Sat 9am - 4pm",
         "Barber shop."),
        ("Sally Beauty", "Salons", "27288",
         "660 S Pierce St Ste L, Eden, NC", "(336) 627-1548", "Mon-Fri 10am - 8pm; Sat 10am - 7pm; Sun 11am - 6pm",
         "Beauty supplies."),
        ("Walgreens", "Health", "27288",
         "109 S Van Buren Rd, Eden, NC", "(336) 623-9026", "Mon-Sat 9am - 1:30pm, 2pm - 9pm; Sun 9am - 9pm",
         "Pharmacy and drugstore."),
        ("Eden Drug", "Health", "27288",
         "103 W Stadium Dr, Eden, NC", "(336) 627-4854", "Mon-Fri 8am - 7pm; Sat 8am - 5pm; Sun 1pm - 5pm",
         "Local pharmacy."),
        ("Joe Chandler Pharmacy", "Health", "27288",
         "407 S Van Buren Rd #2, Eden, NC", "(336) 627-0027", "Mon-Fri 9am - 6pm; Sat 10am - 2pm",
         "Local pharmacy."),
        ("Carolina QuickCare - Eden Urgent Care", "Health", "27288",
         "529 S Van Buren Rd, Eden, NC", "(336) 510-5300", "Mon-Sat 8am - 8pm; Sun 9am - 6pm",
         "Urgent care clinic."),
        ("Eden Compounding Lab", "Health", "27288",
         "103 W Stadium Dr, Eden, NC", "(336) 627-0043", "",
         "Compounding pharmacy."),
        ("Tractor Supply Co.", "Home", "27288",
         "842a S Van Buren Rd, Eden, NC", "(336) 623-1353", "Mon-Sat 8am - 9pm; Sun 9am - 7pm",
         "Farm, hardware and outdoor supplies."),
        ("Harbor Freight", "Home", "27288",
         "640 S Van Buren Rd, Eden, NC", "(336) 864-6970", "Mon-Sat 8am - 8pm; Sun 9am - 6pm",
         "Tools and hardware."),
        ("H & B Hardware", "Home", "27288",
         "137 Cox St., Eden, NC", "(336) 623-3194", "Mon-Fri 8am - 5pm; Sat 8am - 1pm",
         "Local hardware store."),
        ("Eden Lawnmower, LLC", "Home", "27288",
         "100 E Aiken Rd, Eden, NC", "(336) 623-3902", "Mon-Thu 8am - 6pm; Fri 8am - 7pm; Sat 10am - 7pm",
         "Lawnmower sales and repair."),
        ("Dollar General", "Shops", "27288",
         "640 S Van Buren Rd Unit P, Eden, NC", "(336) 864-0625", "Daily 8am - 9pm",
         "Discount store."),
        ("Dollar Tree", "Shops", "27288",
         "220 West Kings Hwy Suite N, Eden, NC", "(743) 962-0605", "Daily 8am - 10pm",
         "Discount store."),
        ("Family Dollar", "Shops", "27288",
         "924 Washington St, Eden, NC", "(743) 400-7060", "Daily 9am - 10pm",
         "Discount store."),
        ("Roses Discount Store", "Shops", "27288",
         "640 S Van Buren Rd, Eden, NC", "(336) 589-6320", "Mon-Sat 9am - 8pm; Sun 12pm - 6pm",
         "Discount department store."),
        ("The Salvation Army Eden Family Store", "Shops", "27288",
         "346 W Kings Hwy, Eden, NC", "(336) 627-8153", "Mon-Sat 10am - 5pm",
         "Thrift store."),
        ("Bargains On The Boulevard", "Shops", "27288",
         "215 The Blvd, Eden, NC", "(336) 612-2081", "Thu-Sat 10am - 5pm; Sun 10am - 4pm",
         "Discount store."),
        ("Eden Flea Market", "Shops", "27288",
         "122 N Van Buren Rd, Eden, NC", "(336) 627-9440", "Fri 10:30am - 3pm; Sat-Sun 8am - 5pm",
         "Flea market with local vendors."),
        ("Eden Jewelry & Repair", "Shops", "27288",
         "234 E Meadow Rd, Eden, NC", "(336) 623-1511", "Mon-Fri 10am - 6pm; Sat 10am - 4pm",
         "Jewelry sales and repair."),
        ("Bubble Palace Laundry Co.", "Services", "27288",
         "405 N Bridge St, Eden, NC", "(336) 451-6571", "",
         "Laundromat."),
        ("Quality Cleaners", "Services", "27288",
         "712 Church St, Eden, NC", "(336) 627-7517", "Mon-Fri 8am - 6pm; Sat 8:30am - 1pm",
         "Dry cleaning."),
        ("Young's Cleaners & Alterations", "Services", "27288",
         "323 E Meadow Rd, Eden, NC", "(336) 623-3360", "Mon-Fri 8:30am - 5pm; Sat 8:30am - 12pm",
         "Dry cleaning and alterations."),
        ("Wash Tub Laundry", "Services", "27288",
         "403 W Kings Hwy G, Eden, NC", "(336) 707-0107", "",
         "Laundromat."),
        ("Happy Tails Pet Salon", "Services", "27288",
         "140 The Blvd, Eden, NC", "(336) 344-4989", "Wed-Fri 9am - 5pm; Sat 9am - 4pm",
         "Pet grooming."),
        ("The Dapper Dog", "Services", "27288",
         "600A Monroe St, Eden, NC", "(336) 635-9389", "Mon-Fri 9am - 4pm",
         "Pet grooming."),
        ("Macy J's Grooming Boutique", "Services", "27288",
         "420 W Kings Hwy, Eden, NC", "(336) 623-4246", "",
         "Pet grooming."),
        ("Eden Inn Motel", "Services", "27288",
         "213 S Van Buren Rd, Eden, NC", "(336) 623-9161", "",
         "Motel in Eden."),
        ("Truist", "Banks", "27288",
         "680 S Van Buren Rd, Eden, NC", "(336) 623-8421", "Mon-Thu 9am - 5pm; Fri 9am - 6pm",
         "Bank branch."),
        ("Wells Fargo", "Banks", "27288",
         "665 S Van Buren Rd, Eden, NC", "(336) 623-9176", "Mon-Fri 9am - 5pm",
         "Bank branch."),
        ("HomeTrust Bank", "Banks", "27288",
         "106 S Van Buren Rd, Eden, NC", "(336) 623-8427", "Mon-Fri 9am - 5pm",
         "Bank branch."),
        ("Carter Bank and Trust", "Banks", "27288",
         "630 Fagg Dr, Eden, NC", "(336) 623-3330", "Mon-Fri 9am - 5pm",
         "Bank branch."),
        ("Piedmont Advantage Credit Union", "Banks", "27288",
         "212 E Kings Hwy, Eden, NC", "(800) 433-7228", "Mon-Thu 9am - 5pm; Fri 9am - 6pm",
         "Credit union."),
        ("Citgo", "Gas", "27288",
         "315 S Van Buren Rd, Eden, NC", "(336) 627-4089", "Mon 7am - 9pm; Tue-Sat 6am - 11pm; Sun 8am - 11pm",
         "Gas station."),
        ("Shell", "Gas", "27288",
         "343 W Kings Hwy, Eden, NC", "(336) 612-2092", "Open 24 hours",
         "Gas station."),
        ("One Stop Shop", "Gas", "27288",
         "323 E Meadow Rd, Eden, NC", "(336) 635-9001", "Mon-Fri 6:30am - 10pm; Sat-Sun 7am - 10pm",
         "Gas station and convenience store."),
        ("Planet Fitness", "Fitness", "27288",
         "220 W Kings Hwy, Eden, NC", "(336) 279-5603", "Mon-Thu 5am - 11pm; Fri 5am - 9pm; Sat-Sun 7am - 7pm",
         "Gym and fitness center."),
        ("Eden Family YMCA", "Fitness", "27288",
         "301 S Kennedy St, Eden, NC", "(336) 623-8496", "Mon-Thu 5am - 8pm; Fri 5am - 7pm; Sat 8am - 2pm",
         "Gym, pool and community programs."),
        ("Fitness For Women", "Fitness", "27288",
         "660 S Pierce St, Eden, NC", "(336) 623-6322", "",
         "Fitness center."),
        ("Eden Drive-In Twin", "Entertainment", "27288",
         "106 Fireman Club Rd, Eden, NC", "(336) 623-9669", "Fri 6:30pm - 3am; Sat 6:30pm - 12am; Sun 12am - 2am, 6:30pm - 2am",
         "Drive-in movie theater."),
        ("K & P Hair and More", "Salons", "27288",
         "307 W Meadow Rd, Eden, NC", "(336) 635-9437", "Tue-Sat 11am - 4pm",
         "Hair salon."),
    ]
    for row in businesses:
        db.execute(
            """INSERT INTO businesses
               (name, category, zip_code, address, phone, hours, description)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            row,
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
@app.route("/robots.txt")
def robots_txt():
    # Lets search engines crawl the whole site, and points them
    # at the sitemap so they can find every business page.
    text = (
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {request.url_root}sitemap.xml\n"
    )
    return Response(text, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap_xml():
    # Every public page: the home page, the sign-up and log-in
    # pages, the add-a-business page, and one page per business.
    db = get_db()
    paths = ["/", "/register", "/login", "/business/new"]
    for row in db.execute("SELECT id FROM businesses ORDER BY id"):
        paths.append(f"/business/{row['id']}")
    root = request.url_root.rstrip("/")
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for path in paths:
        lines.append("  <url>")
        lines.append(f"    <loc>{root}{path}</loc>")
        lines.append("    <changefreq>weekly</changefreq>")
        lines.append("    <priority>0.8</priority>")
        lines.append("  </url>")
    lines.append("</urlset>")
    return Response("\n".join(lines), mimetype="application/xml")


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
        [b for b in all_businesses if b["review_count"] >= 1],
        key=lambda b: -b["review_count"]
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


# Also seed on import, so the app works when run under gunicorn on a host
# (where the __main__ block below never runs).
if not os.path.exists(get_db_path()):
    with app.app_context():
        init_db()


if __name__ == "__main__":
    if not os.path.exists(get_db_path()):
        with app.app_context():
            init_db()
    app.run(debug=True)
