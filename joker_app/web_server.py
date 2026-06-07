from __future__ import annotations

from dataclasses import asdict
import argparse
import json
from http import HTTPStatus
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import os
from pathlib import Path
import secrets
from typing import Any
from urllib.parse import parse_qs, urlparse

from joker_app.engine import Card, Game, GameConfig, PlayedCard, Suit


ROOT_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT_DIR / "web" / "static"
ASSETS_DIR = ROOT_DIR / "assets"

SESSIONS: dict[str, Game] = {}

SUIT_CODES = {
    Suit.HEARTS: "H",
    Suit.DIAMONDS: "D",
    Suit.CLUBS: "C",
    Suit.SPADES: "S",
}
CODE_SUITS = {value: key for key, value in SUIT_CODES.items()}
SUIT_ASSET_NAMES = {
    Suit.HEARTS: "heart",
    Suit.DIAMONDS: "diamond",
    Suit.CLUBS: "club",
    Suit.SPADES: "spade",
}
RANK_ASSET_NAMES = {11: "Jack", 12: "Queen", 13: "King", 14: "Ace"}


def card_id(card: Card) -> str:
    if card.is_joker:
        return f"J{card.joker_number}"
    return f"{SUIT_CODES[card.suit]}{card.rank}"


def card_from_id(value: str) -> Card:
    if value.startswith("J"):
        return Card(joker_number=int(value[1:]))
    return Card(CODE_SUITS[value[0]], int(value[1:]))


def suit_code(suit: Suit | None) -> str | None:
    return None if suit is None else SUIT_CODES[suit]


def suit_from_code(value: str | None) -> Suit | None:
    if value in (None, "", "NT"):
        return None
    return CODE_SUITS[value]


def card_payload(card: Card) -> dict[str, Any]:
    if card.is_joker:
        asset = "redJoker" if card.joker_number == 1 else "blackJoker"
        return {
            "id": card_id(card),
            "label": f"Joker {card.joker_number}",
            "shortLabel": f"J{card.joker_number}",
            "suit": None,
            "rank": None,
            "isJoker": True,
            "asset": asset,
            "image": f"/assets/decks/modern/{asset}.png",
        }
    asset_rank = RANK_ASSET_NAMES.get(card.rank, str(card.rank))
    asset_suit = SUIT_ASSET_NAMES[card.suit]
    asset = f"{asset_suit}{asset_rank}"
    return {
        "id": card_id(card),
        "label": card.label,
        "shortLabel": card.label,
        "suit": suit_code(card.suit),
        "rank": card.rank,
        "isJoker": False,
        "asset": asset,
        "image": f"/assets/decks/modern/{asset}.png",
    }


def played_payload(play: PlayedCard) -> dict[str, Any]:
    payload = card_payload(play.card)
    payload.update(
        {
            "player": play.player,
            "playLabel": play.label,
            "jokerHigh": play.joker_high,
            "declaredSuit": suit_code(play.declared_suit),
        }
    )
    return payload


def legal_play_payload(game: Game) -> dict[str, Any]:
    legal_cards = game.legal_human_cards()
    return {
        card_id(card): {
            "needsJokerChoice": card.is_joker,
            "needsDeclaredSuit": card.is_joker and not game.trick,
        }
        for card in legal_cards
    }


def state_payload(session_id: str, game: Game) -> dict[str, Any]:
    completed = game.hand_history[-8:]
    return {
        "sessionId": session_id,
        "phase": game.phase,
        "message": game.message,
        "difficulty": game.difficulty,
        "currentPlayer": game.current_player,
        "dealer": game.dealer,
        "firstBidder": game.first_bidder,
        "lastBidder": game.last_bidder,
        "handNumber": game.hand_number,
        "totalHands": game.total_hands,
        "handSize": game.hand_size,
        "setNumber": game.set_number,
        "roundInSet": game.round_in_set,
        "trump": suit_code(game.trump),
        "trumpIndicator": card_payload(game.trump_indicator) if game.trump_indicator else None,
        "players": [
            {
                "index": index,
                "name": player.name,
                "handCount": len(player.hand),
                "bid": player.bid,
                "tricks": player.tricks,
                "score": player.score,
                "lastHandScore": game.last_hand_scores[index],
                "dealer": game.dealer == index,
                "active": game.current_player == index,
            }
            for index, player in enumerate(game.players)
        ],
        "teamScores": game.team_scores if game.config.pairs else None,
        "humanHand": [card_payload(card) for card in sorted(game.players[0].hand, key=Game._card_sort_key)],
        "trick": [played_payload(play) for play in game.trick],
        "completedTricks": [[played_payload(play) for play in trick] for trick in game.completed_tricks[-3:]],
        "legalBids": game.legal_human_bids(),
        "legalTrumps": [suit_code(trump) for trump in game.legal_human_trumps()],
        "legalCards": legal_play_payload(game),
        "config": {
            "mode": game.config.mode,
            "modeLabel": game.config.mode_label,
            "pairs": game.config.pairs,
            "xistiPenalty": game.config.xisti_penalty,
            "perfectSetBonus": game.config.perfect_set_bonus,
            "trumplessBias": game.config.trumpless_bias,
        },
        "recentHands": [
            {
                **asdict(record),
                "trump": suit_code(record.trump),
                "dealerName": game.players[record.dealer].name,
            }
            for record in completed
        ],
    }


def make_game(data: dict[str, Any]) -> Game:
    config_data = data.get("config") or {}
    config = GameConfig(
        mode=config_data.get("mode", "standard"),
        pairs=bool(config_data.get("pairs", False)),
        xisti_penalty=int(config_data.get("xistiPenalty", 200)),
        perfect_set_bonus=bool(config_data.get("perfectSetBonus", True)),
        trumpless_bias=bool(config_data.get("trumplessBias", True)),
    )
    return Game(
        difficulty=data.get("difficulty", "normal"),
        auto_advance_ai=False,
        config=config,
    )


def get_game(data: dict[str, Any]) -> tuple[str, Game]:
    session_id = str(data.get("sessionId") or "")
    game = SESSIONS.get(session_id)
    if game is None:
        raise KeyError("Unknown or missing sessionId")
    return session_id, game


def handle_api(path: str, data: dict[str, Any]) -> dict[str, Any]:
    if path == "/api/new":
        session_id = secrets.token_urlsafe(18)
        game = make_game(data)
        SESSIONS[session_id] = game
        return state_payload(session_id, game)

    session_id, game = get_game(data)
    if path == "/api/state":
        return state_payload(session_id, game)
    if path == "/api/bid":
        game.place_human_bid(int(data["bid"]))
    elif path == "/api/trump":
        game.declare_human_trump(suit_from_code(data.get("trump")))
    elif path == "/api/play":
        game.play_human_card(
            card_from_id(str(data["card"])),
            joker_high=data.get("jokerHigh"),
            declared_suit=suit_from_code(data.get("declaredSuit")),
        )
    elif path == "/api/step-ai":
        game.step_ai()
    elif path == "/api/resolve-trick":
        game.resolve_trick()
    elif path == "/api/advance-hand":
        game.advance_hand()
    elif path == "/api/difficulty":
        difficulty = str(data.get("difficulty", "normal"))
        if difficulty not in {"easy", "normal", "hard", "expert"}:
            raise ValueError("Unsupported difficulty")
        game.difficulty = difficulty
    else:
        raise FileNotFoundError(path)
    return state_payload(session_id, game)


class JokerWebHandler(BaseHTTPRequestHandler):
    server_version = "JokerWeb/0.1"

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/":
            self._send_file(WEB_DIR / "index.html")
            return
        if path.startswith("/web/"):
            self._send_file(WEB_DIR / path.removeprefix("/web/"))
            return
        if path.startswith("/assets/"):
            self._send_file(ASSETS_DIR / path.removeprefix("/assets/"))
            return
        if path == "/api/state":
            query = parse_qs(parsed.query)
            try:
                session_id = query.get("sessionId", [""])[0]
                game = SESSIONS[session_id]
                self._send_json(state_payload(session_id, game))
            except KeyError:
                self._send_error(HTTPStatus.NOT_FOUND, "Unknown session")
            return
        self._send_error(HTTPStatus.NOT_FOUND, "Not found")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            data = self._read_json()
            response = handle_api(parsed.path, data)
        except FileNotFoundError:
            self._send_error(HTTPStatus.NOT_FOUND, "Unknown API endpoint")
            return
        except (KeyError, ValueError, TypeError, json.JSONDecodeError) as error:
            self._send_error(HTTPStatus.BAD_REQUEST, str(error))
            return
        self._send_json(response)

    def log_message(self, format: str, *args: Any) -> None:
        print(f"{self.address_string()} - {format % args}")

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        body = self.rfile.read(length)
        return json.loads(body.decode("utf-8"))

    def _send_json(self, payload: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        encoded = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def _send_file(self, path: Path) -> None:
        try:
            resolved = path.resolve()
            if not (resolved.is_relative_to(WEB_DIR) or resolved.is_relative_to(ASSETS_DIR)):
                raise FileNotFoundError
            if not resolved.is_file():
                raise FileNotFoundError
            content = resolved.read_bytes()
        except FileNotFoundError:
            self._send_error(HTTPStatus.NOT_FOUND, "Not found")
            return
        content_type = self._content_type(resolved)
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        cache_control = "no-cache" if resolved.is_relative_to(WEB_DIR) else "public, max-age=3600"
        self.send_header("Cache-Control", cache_control)
        self.end_headers()
        self.wfile.write(content)

    def _send_error(self, status: HTTPStatus, message: str) -> None:
        self._send_json({"error": message}, status)

    @staticmethod
    def _content_type(path: Path) -> str:
        suffix = path.suffix.lower()
        return {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".png": "image/png",
            ".svg": "image/svg+xml",
            ".ico": "image/x-icon",
        }.get(suffix, "application/octet-stream")


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve Georgian Joker in a browser.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8000")))
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), JokerWebHandler)
    print(f"Georgian Joker web server running at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nGeorgian Joker web server stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
