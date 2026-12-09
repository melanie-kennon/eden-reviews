# Eden Reviews — Eden, NC, Rockingham County

A place where anyone in town can log in and leave a review for any
business or place in Eden, NC, zip code 27288, Rockingham County, so
the whole town can see other people's comments and concerns about
local businesses.

Big companies ignore complaints. This app makes sure everyone in town
sees them — the good ones and the bad ones.

**The listings are real.** 70 real Eden businesses, with real names,
real addresses and real phone numbers, checked on Places. There are
no made-up businesses and no made-up reviews here. Every listing
starts with no reviews until a real person in town reviews it. There
are no real payments and no card fields anywhere in this project.

## What it does

- **Search by zip code, category, or name** — Eden, NC 27288,
  Rockingham County, is front and center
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

## Real listings (70 businesses in 27288)

| Category | How many | Some of them |
|---|---|---|
| Restaurants | 16 | Fisherman's Galley, Hardee's, Biscuitville, KFC, Bojangles, Cook Out, Pizza Hut, Papa Johns |
| Grocery | 4 | Walmart Supercenter, Food Lion, Goraya Food Land, Well Nourished Market |
| Auto | 7 | Advance Auto Parts, AutoZone, O'Reilly Auto Parts, NAPA, Chatman's Garage |
| Salons | 6 | Lily Nails, Red Nails, Capelli Salon, Platinum Kutz, K & P Hair and More |
| Health | 5 | Walgreens, Eden Drug, Joe Chandler Pharmacy, Carolina QuickCare |
| Home | 4 | Tractor Supply Co., Harbor Freight, H & B Hardware, Eden Lawnmower |
| Shops | 8 | Dollar General, Dollar Tree, Family Dollar, Roses, Salvation Army Store |
| Services | 8 | Bubble Palace Laundry, Quality Cleaners, Happy Tails Pet Salon, Eden Inn Motel |
| Banks | 5 | Truist, Wells Fargo, HomeTrust Bank, Carter Bank and Trust |
| Gas | 3 | Citgo, Shell, One Stop Shop |
| Fitness | 3 | Planet Fitness, Eden Family YMCA, Fitness For Women |
| Entertainment | 1 | Eden Drive-In Twin |

A blank phone number or hours on a listing means Places did not list
one — nothing was guessed.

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
first run. To start over with the fresh listings, stop the app,
delete `eden_reviews.db`, and run it again.

## Files

- `app.py` — the whole website: businesses, reviews, logins, admin
- `templates/` — the pages
- `requirements.txt` — Flask only
- `test_app.py` — automatic tests (run with `python3 test_app.py`)
- `docs/index.html` — the public landing page for this app

## Tests

Run the checks with:

```
python3 test_app.py
```

They test: the home page and Rockingham County branding, search by
zip, category and name, business pages with no reviews yet, signing
up and logging in, posting a review (and the average changing),
marking a review helpful, reporting a review, the admin hiding a
reported review, owner replies, and adding a new business.

## Built by

Melanie Kennon — junior Python developer. Flask, Python and SQLite.
