import unittest

import app


class TicketTests(unittest.TestCase):
    def test_first_page_has_oldest_tickets(self):
        self.assertEqual([t["id"] for t in app.list_tickets(1, 3)], [1, 2, 3])

    def test_page_zero_rejected(self):
        with self.assertRaises(ValueError):
            app.list_tickets(0, 3)

    def test_bad_ticket_rejected(self):
        for data in ({"title": "x"}, {"title": " ", "priority": "low"},
                     {"title": "x", "priority": "urgent"}, []):
            with self.assertRaises(ValueError):
                app.create_ticket(data)

    def test_average_ignores_unresolved(self):
        self.assertEqual(app.stats()["avg_resolution_hours"], 8.0)


if __name__ == "__main__":
    unittest.main()
