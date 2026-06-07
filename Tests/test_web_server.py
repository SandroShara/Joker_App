import unittest

from joker_app.web_server import SESSIONS, handle_api


class WebServerTests(unittest.TestCase):
    def setUp(self) -> None:
        SESSIONS.clear()

    def test_new_game_returns_browser_state(self) -> None:
        state = handle_api("/api/new", {"difficulty": "easy"})
        self.assertIn("sessionId", state)
        self.assertEqual(state["phase"], "bidding")
        self.assertEqual(state["players"][0]["name"], "You")
        self.assertTrue(state["humanHand"])
        self.assertEqual(len(SESSIONS), 1)

    def test_browser_api_can_advance_to_human_bid(self) -> None:
        state = handle_api("/api/new", {"difficulty": "easy"})
        session_id = state["sessionId"]
        while state["phase"] == "bidding" and state["currentPlayer"] != 0:
            state = handle_api("/api/step-ai", {"sessionId": session_id})
        self.assertEqual(state["currentPlayer"], 0)
        self.assertTrue(state["legalBids"])
        state = handle_api(
            "/api/bid",
            {"sessionId": session_id, "bid": state["legalBids"][0]},
        )
        self.assertIn(state["phase"], {"bidding", "playing"})


if __name__ == "__main__":
    unittest.main()
