# Eden Reviews — Local Reviews for Our Town

A place where anyone in town can log in and leave a review for any
business or place in their zip code, so the whole town can see other
people's comments and concerns about local businesses.

Big companies ignore complaints. This app makes sure everyone in town
sees them — the good ones and the bad ones.

**This is a DEMO.** All businesses, people and reviews are fictional
sample data only. No real Eden business names are used, and no review
here is about a real business. There are no real payments and no card
fields anywhere in this project.

## What it does

- **Search by zip code, category, or name** — start with 27288 (Eden, NC)
  and nearby zips 27289 and 27027
- **Business pages** — star average, full review list, hours and contact
- **Leave a review** — 1 to 5 stars, a title, a written review, and what
  the review is about (food, service, cleanliness, price, wait time,
  quality, or other)
- **Business owner replies** — owners can reply to reviews on their page
- **Mark a review helpful** and **report a review** that breaks the rules
- **Add a new business** so the town can review it
- **Top rated and most reviewed lists**
- **Recent concerns feed** — the newest low-star reviews, so the town
  sees problems right away
- **Admin moderation page** — the admin can keep or hide reported reviews

## Demo logins

| Who | Email | Password |
|---|---|---|
| Reviewer | reviewer@eden.com | reviewer123 |
| Business owner | owner@eden.com | owner123 |
| Admin | admin@eden.com | admin123 |

## Sample data (all fictional)

10 Eden-area businesses and 25 reviews:

| Business | Category | Stars | Reviews |
|---|---|---|---|
| Green Valley Pet Grooming | Services | 5.0 | 2 |
| The Corner Barber Shop | Salons | 4.7 | 3 |
| Blue Ridge Pizza Co. | Restaurants | 4.7 | 3 |
| Pine Hollow Hardware | Home | 4.5 | 2 |
| Maple Street Diner | Restaurants | 4.2 | 4 |
| Oak Hill Pharmacy | Health | 4.0 | 1 |
| Cedar Creek Auto Shop | Auto | 3.7 | 3 |
| Eden Fresh Market | Grocery | 3.5 | 2 |
| Willow Bend Salon & Spa | Salons | 3.0 | 3 |
| Sunny Day Laundromat | Services | 2.5 | 2 |

Star averages are worked out from the reviews themselves, so they
always match.

## How to run it in PyCharm (on a Mac)

1. Open the `eden-reviews` folder in PyCharm.
2. In the Terminal at the bottom, install the libraries:
   ```
   python3 -m pip install -r requirements.txt
   ```
   (Use the Terminal, not the green Run button, if PyCharm says
   "No interpreter".)
3. Run it:
   ```
   python3 app.py
   ```
4. Open your browser and go to: **http://127.0.0.1:5000**
5. Log in with one of the demo logins above, or sign up with your own
   account.
6. To stop it, press **Ctrl+C** in the Terminal.

The database file `eden_reviews.db` is created automatically on the
first run. To start over with the fresh sample data, stop the app,
delete `eden_reviews.db`, and run it again.

## Files

- `app.py` — the whole website: businesses, reviews, logins, admin
- `templates/` — the pages
- `requirements.txt` — Flask only
- `test_app.py` — automatic tests (run with `python3 test_app.py`)

## Tests

Run the checks with:

```
python3 test_app.py
```

They test: the home page and search by zip, category and name, business
pages with the right star average, signing up and logging in, posting
a review (and the average changing), marking a review helpful, reporting
a review, the admin hiding a reported review, owner replies, and adding
a new business.

## Built by

Melanie Kennon — junior Python developer. Flask, Python and SQLite.
