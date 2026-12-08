"""Tests for Eden Reviews. Run with: python3 test_app.py"""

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

    def test_home_loads_with_businesses(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Eden Reviews", res.data)
        self.assertIn(b"Maple Street Diner", res.data)
        self.assertIn(b"Green Valley Pet Grooming", res.data)

    def test_search_by_zip(self):
        res = self.client.get("/?zip=27027")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Green Valley Pet Grooming", res.data)
        # Only one business card in the main list (the sidebar is unfiltered)
        self.assertEqual(res.data.count(b'class="card mb-3"'), 1)

    def test_search_by_category(self):
        res = self.client.get("/?category=Restaurants")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Maple Street Diner", res.data)
        self.assertIn(b"Blue Ridge Pizza Co.", res.data)
        self.assertEqual(res.data.count(b'class="card mb-3"'), 2)

    def test_search_by_name(self):
        res = self.client.get("/?q=Pizza")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Blue Ridge Pizza Co.", res.data)
        self.assertEqual(res.data.count(b'class="card mb-3"'), 1)

    def test_business_page_shows_average(self):
        # Maple Street Diner: (5+5+4+3)/4 = 4.25 -> shown as 4.2
        res = self.client.get("/business/1")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Maple Street Diner", res.data)
        self.assertIn(b"4.2", res.data)
        self.assertIn(b"Best breakfast in town", res.data)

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
        # Oak Hill Pharmacy has one 4-star review. Add a 5-star one -> 4.5
        self.login("reviewer@eden.com", "reviewer123")
        res = self.client.post(
            "/business/9/review/new",
            data={"rating": "5", "title": "Great service",
                  "body": "They always have my medicine ready fast.",
                  "concern": "Service"},
            follow_redirects=True,
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Great service", res.data)
        self.assertIn(b"4.5", res.data)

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
        res = self.client.post("/review/1/helpful", follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        # Tara's review started at 12 helpful, now 13
        self.assertIn(b"Helpful (13)", res.data)

    def test_report_and_admin_hide(self):
        self.login("reviewer@eden.com", "reviewer123")
        res = self.client.post("/review/8/report", follow_redirects=True)
        self.assertIn(b"admin will check this review", res.data)
        # Admin sees it in the reported list, then hides it
        self.login("admin@eden.com", "admin123")
        res = self.client.get("/admin")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Best cut I have had in years", res.data)
        res = self.client.post("/admin/review/8/hide", follow_redirects=True)
        self.assertIn(b"Review hidden", res.data)
        # The review is gone from the business page now
        res = self.client.get("/business/3")
        self.assertNotIn(b"Best cut I have had in years", res.data)

    def test_admin_page_requires_admin(self):
        self.login("reviewer@eden.com", "reviewer123")
        res = self.client.get("/admin", follow_redirects=True)
        self.assertIn(b"Admins only", res.data)

    def test_owner_reply(self):
        self.login("owner@eden.com", "owner123")
        res = self.client.post(
            "/review/2/reply",
            data={"reply": "Thanks for coming in!"},
            follow_redirects=True,
        )
        self.assertIn(b"Reply posted", res.data)
        self.assertIn(b"Thanks for coming in!", res.data)

    def test_reviewer_cannot_reply(self):
        self.login("reviewer@eden.com", "reviewer123")
        res = self.client.post(
            "/review/2/reply",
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
                  "phone": "(336) 555-0100", "hours": "Daily 11am-8pm",
                  "description": "Tacos on wheels."},
            follow_redirects=True,
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Test Taco Truck", res.data)
        self.assertIn(b"No reviews yet", res.data)

    def test_recent_concerns_on_home(self):
        res = self.client.get("/")
        self.assertIn(b"Recent concerns", res.data)
        self.assertIn(b"Waited an hour past my time", res.data)

    def test_top_rated_list(self):
        res = self.client.get("/")
        self.assertIn(b"Top rated in town", res.data)
        self.assertIn(b"Green Valley Pet Grooming", res.data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
