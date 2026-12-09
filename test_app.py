"""Tests for Eden Reviews (real Eden, NC listings). Run with: python3 test_app.py"""

import os
import shutil
import tempfile
import unittest

from app import app, init_db


class EdenReviewsTest(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        app.config["DATABASE"] = os.path.join(self.tmpdir, "test.db")
        app.config["TESTING"] = True
        with app.app_context():
            init_db()
        self.client = app.test_client()

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def login(self, email, password):
        return self.client.post(
            "/login",
            data={"email": email, "password": password},
            follow_redirects=True,
        )

    def post_review(self, business_id, rating=5, title="Great place",
                    body="Really good, would go back.",
                    concern="Service"):
        return self.client.post(
            f"/business/{business_id}/review/new",
            data={"rating": str(rating), "title": title,
                  "body": body, "concern": concern},
            follow_redirects=True,
        )

    def test_home_loads_with_real_businesses(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Eden Reviews", res.data)
        self.assertIn(b"Fisherman&#39;s Galley", res.data)
        self.assertIn(b"Walmart Supercenter", res.data)
        self.assertIn(b"Eden Drive-In Twin", res.data)
        # All 70 real businesses show as cards
        self.assertEqual(res.data.count(b'class="card mb-3"'), 70)

    def test_branding_says_rockingham_county(self):
        res = self.client.get("/")
        self.assertIn(b"Rockingham County", res.data)
        self.assertIn(b"Eden, NC", res.data)
        self.assertIn(b"27288", res.data)

    def test_search_by_zip(self):
        res = self.client.get("/?zip=27288")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data.count(b'class="card mb-3"'), 70)
        # No listings in a nearby zip yet
        res = self.client.get("/?zip=27289")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data.count(b'class="card mb-3"'), 0)

    def test_search_by_category(self):
        res = self.client.get("/?category=Restaurants")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Fisherman&#39;s Galley", res.data)
        self.assertIn(b"KFC", res.data)
        self.assertEqual(res.data.count(b'class="card mb-3"'), 16)
        res = self.client.get("/?category=Banks")
        self.assertEqual(res.data.count(b'class="card mb-3"'), 5)
        res = self.client.get("/?category=Fitness")
        self.assertEqual(res.data.count(b'class="card mb-3"'), 3)
        res = self.client.get("/?category=Entertainment")
        self.assertIn(b"Eden Drive-In Twin", res.data)
        self.assertEqual(res.data.count(b'class="card mb-3"'), 1)

    def test_search_by_name(self):
        res = self.client.get("/?q=Pizza")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Pizza Hut", res.data)
        self.assertIn(b"Papa Johns Pizza", res.data)
        self.assertEqual(res.data.count(b'class="card mb-3"'), 3)

    def test_business_page_zero_reviews(self):
        # Fisherman's Galley starts with no reviews at all
        res = self.client.get("/business/1")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Fisherman&#39;s Galley", res.data)
        self.assertIn(b"130 E Meadow Rd", res.data)
        self.assertIn(b"(336) 623-2220", res.data)
        self.assertIn(b"No reviews yet", res.data)
        self.assertIn(b"be the first", res.data)

    def test_business_page_blank_hours(self):
        # McDonald's (id 5) has no hours listed — page must still load clean
        res = self.client.get("/business/5")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"McDonald", res.data)
        self.assertNotIn(b"Hours: ", res.data)

    def test_business_404(self):
        res = self.client.get("/business/999")
        self.assertEqual(res.status_code, 404)

    def test_register_and_login(self):
        res = self.client.post(
            "/register",
            data={"name": "Test Person", "email": "test@eden.com",
                  "password": "secret123", "role": "reviewer"},
            follow_redirects=True,
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Hi, Test Person", res.data)
        res = self.client.get("/logout", follow_redirects=True)
        res = self.login("test@eden.com", "secret123")
        self.assertIn(b"Hi, Test Person", res.data)

    def test_wrong_login_fails(self):
        res = self.login("reviewer@eden.com", "wrongpassword")
        self.assertIn(b"Wrong email or password", res.data)

    def test_post_review_updates_average(self):
        # Fisherman's Galley starts at no reviews. Add a 5-star one -> 5.0
        self.login("reviewer@eden.com", "reviewer123")
        res = self.post_review(1, rating=5, title="Great seafood",
                               body="The grouper was perfect.")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Great seafood", res.data)
        self.assertIn(b"5.0", res.data)

    def test_review_requires_login(self):
        res = self.client.post(
            "/business/1/review/new",
            data={"rating": "5", "title": "Nope",
                  "body": "Should not post.", "concern": "Service"},
            follow_redirects=True,
        )
        self.assertIn(b"Log in first to leave a review", res.data)

    def test_bad_review_rejected(self):
        self.login("reviewer@eden.com", "reviewer123")
        res = self.client.post(
            "/business/1/review/new",
            data={"rating": "9", "title": "Bad",
                  "body": "Bad rating.", "concern": "Service"},
            follow_redirects=True,
        )
        self.assertIn(b"Give 1 to 5 stars", res.data)

    def test_helpful_button(self):
        self.login("reviewer@eden.com", "reviewer123")
        self.post_review(1, title="First review here")
        res = self.client.post("/review/1/helpful", follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Helpful (1)", res.data)

    def test_report_and_admin_hide(self):
        self.login("reviewer@eden.com", "reviewer123")
        self.post_review(1, title="Rude staff", rating=2,
                         body="Nobody greeted us.")
        res = self.client.post("/review/1/report", follow_redirects=True)
        self.assertIn(b"admin will check this review", res.data)
        # Admin sees it in the reported list, then hides it
        self.login("admin@eden.com", "admin123")
        res = self.client.get("/admin")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Rude staff", res.data)
        res = self.client.post("/admin/review/1/hide", follow_redirects=True)
        self.assertIn(b"Review hidden", res.data)
        # The review is gone from the business page now
        res = self.client.get("/business/1")
        self.assertNotIn(b"Rude staff", res.data)

    def test_admin_page_requires_admin(self):
        self.login("reviewer@eden.com", "reviewer123")
        res = self.client.get("/admin", follow_redirects=True)
        self.assertIn(b"Admins only", res.data)

    def test_owner_reply(self):
        self.login("reviewer@eden.com", "reviewer123")
        self.post_review(1, title="Nice place")
        self.login("owner@eden.com", "owner123")
        res = self.client.post(
            "/review/1/reply",
            data={"reply": "Thanks for coming in!"},
            follow_redirects=True,
        )
        self.assertIn(b"Reply posted", res.data)
        self.assertIn(b"Thanks for coming in!", res.data)

    def test_reviewer_cannot_reply(self):
        self.login("reviewer@eden.com", "reviewer123")
        self.post_review(1, title="Nice place")
        res = self.client.post(
            "/review/1/reply",
            data={"reply": "I should not be able to do this."},
            follow_redirects=True,
        )
        self.assertIn(b"Only a business owner or admin can reply", res.data)

    def test_add_business(self):
        self.login("reviewer@eden.com", "reviewer123")
        res = self.client.post(
            "/business/new",
            data={"name": "Test Taco Truck", "category": "Restaurants",
                  "zip_code": "27288", "address": "1 Test Road, Eden, NC",
                  "phone": "(336) 623-0100", "hours": "Daily 11am-8pm",
                  "description": "Tacos on wheels."},
            follow_redirects=True,
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Test Taco Truck", res.data)
        self.assertIn(b"No reviews yet", res.data)

    def test_recent_concerns_empty_at_start(self):
        # No reviews at all yet, so the concerns feed is empty — and the
        # page must still load clean.
        res = self.client.get("/")
        self.assertIn(b"Recent concerns", res.data)
        self.assertIn(b"No concerns yet", res.data)

    def test_no_fake_reviews_seeded(self):
        # The whole point: real listings start empty. No seeded review
        # text from the old fictional data may appear anywhere.
        res = self.client.get("/")
        for phrase in [b"Maple Street Diner", b"Blue Ridge Pizza Co.",
                       b"Green Valley Pet Grooming", b"Best breakfast in town",
                       b"(336) 555-"]:
            self.assertNotIn(phrase, res.data)

    def test_robots_txt_allows_all_and_points_to_sitemap(self):
        res = self.client.get("/robots.txt")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"User-agent: *", res.data)
        self.assertIn(b"Allow: /", res.data)
        self.assertIn(b"Sitemap: http://localhost/sitemap.xml", res.data)

    def test_sitemap_lists_home_and_every_business(self):
        res = self.client.get("/sitemap.xml")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"http://localhost/</loc>", res.data)
        self.assertIn(b"http://localhost/business/1</loc>", res.data)
        self.assertIn(b"http://localhost/business/70</loc>", res.data)
        self.assertIn(b"http://localhost/register</loc>", res.data)
        # 70 business pages + home, register, log in, add-a-business
        self.assertEqual(res.data.count(b"<url>"), 74)


if __name__ == "__main__":
    unittest.main(verbosity=2)
