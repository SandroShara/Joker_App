from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
import tkinter as tk

from joker_app.engine import Card, Game, GameConfig, Suit


INK = "#090a0f"
CREAM = "#f3ead7"
MUTED = "#a39b8e"
GOLD = "#d9b36a"
GOLD_DARK = "#765529"
FELT = "#56172b"
FELT_DARK = "#250b16"
RAIL = "#17131a"
RAIL_LIGHT = "#765036"
RED = "#c83f4c"
BLUE = "#4b6f9b"
CARD_BACK = "#183d62"
CARD_IVORY = "#fffaf0"
COURT_BLUE = "#254f77"
COURT_RED = "#a92f39"
COURT_GOLD = "#d6a644"

PIP_LAYOUTS = {
    6: ((0.28, 0.25), (0.72, 0.25), (0.28, 0.5), (0.72, 0.5), (0.28, 0.75), (0.72, 0.75)),
    7: ((0.28, 0.21), (0.72, 0.21), (0.5, 0.36), (0.28, 0.5), (0.72, 0.5), (0.28, 0.79), (0.72, 0.79)),
    8: ((0.28, 0.2), (0.72, 0.2), (0.5, 0.35), (0.28, 0.5), (0.72, 0.5), (0.5, 0.65), (0.28, 0.8), (0.72, 0.8)),
    9: ((0.28, 0.19), (0.72, 0.19), (0.28, 0.39), (0.72, 0.39), (0.5, 0.5), (0.28, 0.61), (0.72, 0.61), (0.28, 0.81), (0.72, 0.81)),
    10: ((0.28, 0.17), (0.72, 0.17), (0.5, 0.29), (0.28, 0.4), (0.72, 0.4), (0.28, 0.6), (0.72, 0.6), (0.5, 0.71), (0.28, 0.83), (0.72, 0.83)),
}
DECK_DIR = Path(__file__).resolve().parent.parent / "assets" / "decks"
DECK_LABELS = {
    "classic": "Classic",
    "atlas": "Atlas",
    "modern": "Modern",
}
SUIT_ASSET_NAMES = {
    Suit.HEARTS: "heart",
    Suit.DIAMONDS: "diamond",
    Suit.CLUBS: "club",
    Suit.SPADES: "spade",
}
RANK_ASSET_NAMES = {11: "Jack", 12: "Queen", 13: "King", 14: "Ace"}


class JokerApp:
    def __init__(self) -> None:
        self.game = Game(auto_advance_ai=False)
        self.root = tk.Tk()
        self.root.title("Georgian Joker")
        self.root.geometry("1280x840")
        self.root.minsize(1020, 700)
        self.root.configure(bg=INK)
        self.root.option_add("*Font", "Helvetica 12")
        self.card_images: dict[str, tk.PhotoImage] = {}
        self.card_back_image: tk.PhotoImage | None = None
        self.card_design = "modern"
        self._load_card_assets()

        self.canvas = tk.Canvas(self.root, bg=INK, highlightthickness=0, cursor="arrow")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda _event: self.render())
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Leave>", self._on_leave)

        self.hit_regions: list[tuple[tuple[float, float, float, float], Callable[[], None], str]] = []
        self.hover_key: str | None = None
        self.progress_timer: str | None = None
        self.pacing = "normal"
        self.event_log: list[str] = []
        self.last_logged_message = ""
        self.render()

    def run(self) -> None:
        self.root.mainloop()

    def _load_card_assets(self) -> None:
        self.card_images.clear()
        asset_dir = DECK_DIR / self.card_design
        if not asset_dir.exists():
            return
        for path in asset_dir.glob("*.png"):
            if path.name == "sprite.png":
                continue
            try:
                self.card_images[path.stem] = tk.PhotoImage(file=path)
            except tk.TclError:
                continue
        self.card_back_image = self.card_images.get("blueBack")

    def render(self) -> None:
        self._capture_event()
        self.canvas.delete("all")
        self.hit_regions.clear()
        width = max(self.canvas.winfo_width(), 1020)
        height = max(self.canvas.winfo_height(), 700)
        self._draw_background(width, height)
        self._draw_header(width)
        self._draw_table(width, height)
        self._draw_activity_feed()
        self._draw_trump_indicator(width, height)
        self._draw_players(width, height)
        self._draw_trick(width, height)
        self._draw_status(width, height)
        self._draw_human_hand(width, height)
        self._schedule_progress()

    def _capture_event(self) -> None:
        message = self.game.message.strip()
        if not message or message == self.last_logged_message:
            return
        self.last_logged_message = message
        self.event_log.append(message)
        self.event_log = self.event_log[-4:]

    def _draw_background(self, width: int, height: int) -> None:
        self.canvas.create_rectangle(0, 0, width, height, fill=INK, outline="")
        self.canvas.create_rectangle(0, 0, width, height, fill="#0b0b12", outline="")
        self.canvas.create_polygon(0, 0, width * 0.42, 0, width * 0.19, height, 0, height, fill="#101019", outline="")
        self.canvas.create_polygon(width, 0, width * 0.78, 0, width * 0.92, height, width, height, fill="#08090e", outline="")
        for x in range(36, width, 92):
            self.canvas.create_line(x, 0, x - 180, height, fill="#15131b", width=1)
        self.canvas.create_rectangle(0, 0, width, 76, fill="#08090d", outline="")
        self.canvas.create_line(0, 75, width, 75, fill="#4f3924", width=1)
        self.canvas.create_line(0, height - 160, width, height - 160, fill="#241a1e", width=1)

    def _draw_header(self, width: int) -> None:
        self.canvas.create_text(
            34, 26, anchor="w", text="JOKER", fill=CREAM, font=("Georgia", 21, "bold")
        )
        self.canvas.create_text(
            35, 51, anchor="w", text="ქართული კარტის თამაში  •  GEORGIAN JOKER", fill=GOLD, font=("Helvetica", 7, "bold")
        )

        progress = (
            f"{self.game.config.mode_label.upper()}     ◆     SET {self.game.set_number}"
            f"     ◆     HAND {self.game.hand_number} OF {self.game.total_hands}"
            f"     ◆     {self.game.hand_size} {'CARD' if self.game.hand_size == 1 else 'CARDS'}"
        )
        self.canvas.create_text(width / 2, 38, text=progress, fill="#c9beae", font=("Helvetica", 8, "bold"))

        self._button(
            width - 92,
            18,
            width - 24,
            58,
            "NEW",
            self._show_new_game_dialog,
            "new-game",
            compact=True,
        )
        self._button(
            width - 194,
            18,
            width - 104,
            58,
            f"AI: {self.game.difficulty.upper()}",
            self._cycle_difficulty,
            "difficulty",
            compact=True,
            secondary=True,
        )
        self._button(
            width - 286,
            18,
            width - 204,
            58,
            "HISTORY",
            self._show_match_history,
            "history",
            compact=True,
            secondary=True,
        )
        self._button(
            width - 382,
            18,
            width - 296,
            58,
            DECK_LABELS[self.card_design].upper(),
            self._cycle_card_design,
            "card-design",
            compact=True,
            secondary=True,
        )

    def _draw_table(self, width: int, height: int) -> None:
        x1, y1, x2, y2 = 30, 88, width - 30, height - 170
        self._rounded_rect(x1 + 5, y1 + 13, x2 + 5, y2 + 19, 54, "#030306")
        self._rounded_rect(x1, y1, x2, y2, 54, RAIL, outline="#8e6643", width=2)
        self._rounded_rect(x1 + 9, y1 + 9, x2 - 9, y2 - 9, 48, "#2a1c20", outline="#4d3428")
        self._rounded_rect(x1 + 20, y1 + 20, x2 - 20, y2 - 20, 42, FELT_DARK, outline=GOLD_DARK)
        self._rounded_rect(x1 + 27, y1 + 27, x2 - 27, y2 - 27, 38, FELT, outline="#81233e")
        self._rounded_rect(x1 + 43, y1 + 43, x2 - 43, y2 - 43, 32, "#4d1426", outline="#6e2037")
        for offset in range(105, int((x2 - x1) / 2), 118):
            self.canvas.create_line(
                x1 + offset, y1 + 60, x1 + offset + 150, y2 - 60,
                fill="#58192b", width=1,
            )
            self.canvas.create_line(
                x2 - offset, y1 + 60, x2 - offset - 150, y2 - 60,
                fill="#58192b", width=1,
            )
        for x in range(int(x1 + 72), int(x2 - 60), 76):
            self.canvas.create_polygon(
                x, y1 + 35, x + 8, y1 + 43, x, y1 + 51, x - 8, y1 + 43,
                fill="", outline="#9a7046", width=1,
            )
            self.canvas.create_polygon(
                x, y2 - 35, x + 8, y2 - 43, x, y2 - 51, x - 8, y2 - 43,
                fill="", outline="#9a7046", width=1,
            )
        cx, cy = width / 2, (height - 70) * 0.46
        self.canvas.create_oval(cx - 125, cy - 82, cx + 125, cy + 82, fill="", outline="#9f7044", width=2)
        self.canvas.create_oval(cx - 114, cy - 71, cx + 114, cy + 71, outline="#7c3044", width=1)
        self.canvas.create_polygon(cx, cy - 14, cx + 14, cy, cx, cy + 14, cx - 14, cy, fill="", outline="#9f7044")

    def _draw_activity_feed(self) -> None:
        x1, y1, x2, y2 = 62, 111, 246, 172
        self._rounded_rect(x1 + 3, y1 + 4, x2 + 3, y2 + 4, 14, "#09070b")
        self._rounded_rect(x1, y1, x2, y2, 14, "#17121a", outline="#4f382a")
        self.canvas.create_rectangle(x1, y1 + 12, x1 + 3, y2 - 12, fill=GOLD, outline="")
        self.canvas.create_text(
            x1 + 16, y1 + 15, anchor="w", text="TABLE TALK", fill=GOLD, font=("Helvetica", 7, "bold")
        )
        events = self.event_log[-1:] or ["The next action will appear here."]
        for index, event in enumerate(events):
            color = CREAM if index == len(events) - 1 else MUTED
            marker = "◆" if index == len(events) - 1 else "·"
            self.canvas.create_text(
                x1 + 16,
                y1 + 35,
                anchor="nw",
                text=f"{marker}  {event}",
                fill=color,
                font=("Helvetica", 8, "bold" if index == len(events) - 1 else "normal"),
                width=x2 - x1 - 28,
            )

    def _draw_trump_indicator(self, width: int, height: int) -> None:
        card = self.game.trump_indicator
        if card is None and self.game.hand_size != 9:
            return
        x, y = width - 187, 120
        if self.game.hand_size == 9:
            self._rounded_rect(x - 12, y - 20, x + 84, y + 94, 14, "#17121a", outline="#5f432d")
            selecting = self.game.phase == "trump_selection"
            declaration = "…" if selecting else ("NT" if self.game.trump is None else self.game.trump.symbol)
            color = CREAM if selecting or self.game.trump is None or not self.game.trump.is_red else "#d64141"
            self.canvas.create_text(x + 36, y - 5, text="TRUMP", fill=GOLD, font=("Helvetica", 7, "bold"))
            self.canvas.create_text(x + 36, y + 42, text=declaration, fill=color, font=("Helvetica", 30, "bold"))
            self.canvas.create_text(x + 36, y + 84, text="DECLARED", fill=MUTED, font=("Helvetica", 6, "bold"))
            return
        self._rounded_rect(x - 12, y - 20, x + 96, y + 130, 14, "#17121a", outline="#5f432d")
        self.canvas.create_text(x + 42, y - 5, text="TRUMP CARD", fill=GOLD, font=("Helvetica", 7, "bold"))
        self._draw_card(x + 5, y + 7, card, 75, 113)
        status = "NO TRUMP • OUT OF PLAY" if card.is_joker else "OUT OF PLAY"
        self.canvas.create_text(x + 42, y + 121, text=status, fill=MUTED, font=("Helvetica", 6, "bold"))

    def _draw_players(self, width: int, height: int) -> None:
        positions = {
            1: (121, height * 0.43, "left"),
            2: (width / 2, 105, "top"),
            3: (width - 121, height * 0.43, "right"),
        }
        for index, position in positions.items():
            self._draw_opponent(index, *position)

        player = self.game.players[0]
        active = self.game.current_player == 0 and self.game.phase in ("trump_selection", "bidding", "playing")
        self._draw_nameplate(
            width / 2,
            height - 181,
            player.name,
            player.bid,
            player.tricks,
            player.score,
            active,
            self.game.dealer == 0,
        )

    def _draw_opponent(self, index: int, x: float, y: float, orientation: str) -> None:
        player = self.game.players[index]
        active = self.game.current_player == index and self.game.phase in ("trump_selection", "bidding", "playing")

        if orientation == "top":
            self._draw_card_fan(x, y + 47, player.hand, horizontal=True)
            plate_y = y
        elif orientation == "left":
            self._draw_card_fan(x + 63, y + 8, player.hand, horizontal=False, direction=1)
            plate_y = y - 72
        else:
            self._draw_card_fan(x - 63, y + 8, player.hand, horizontal=False, direction=-1)
            plate_y = y - 72

        self._draw_nameplate(
            x,
            plate_y,
            player.name,
            player.bid,
            player.tricks,
            player.score,
            active,
            self.game.dealer == index,
        )

    def _draw_nameplate(
        self,
        x: float,
        y: float,
        name: str,
        bid: int | None,
        tricks: int,
        score: int,
        active: bool,
        dealer: bool,
    ) -> None:
        player_index = next(
            (index for index, player in enumerate(self.game.players) if player.name == name),
            0,
        )
        team_color = GOLD if player_index % 2 == 0 else BLUE
        fill = "#25151d" if active else "#151219"
        text = CREAM
        outline = GOLD if active else (team_color if self.game.config.pairs else "#533a31")
        if active:
            self._rounded_rect(x - 88, y - 34, x + 88, y + 32, 17, "#5d3c25", outline="")
        self._rounded_rect(x - 85, y - 31, x + 85, y + 29, 15, "#07070a", outline="")
        self._rounded_rect(x - 82, y - 29, x + 82, y + 27, 14, fill, outline=outline, width=2)
        self.canvas.create_oval(x - 70, y - 18, x - 36, y + 16, fill="#4e1828", outline="#8b4b54")
        self.canvas.create_text(x - 53, y - 1, text=name[0], fill=CREAM, font=("Helvetica", 13, "bold"))
        self.canvas.create_text(x - 27, y - 11, anchor="w", text=name.upper(), fill=text, font=("Helvetica", 10, "bold"))
        stats = f"BID {self._bid(bid)}    WON {tricks}    {score} PTS"
        self.canvas.create_text(x - 27, y + 9, anchor="w", text=stats, fill=GOLD if active else MUTED, font=("Helvetica", 7, "bold"))
        if dealer:
            self.canvas.create_oval(x + 57, y - 20, x + 75, y - 2, fill=GOLD, outline=GOLD_DARK)
            self.canvas.create_text(x + 66, y - 11, text="D", fill="#21150b", font=("Helvetica", 8, "bold"))
        if self.game.config.pairs:
            self.canvas.create_text(
                x + 66,
                y + 12,
                text="A" if player_index % 2 == 0 else "B",
                fill=team_color,
                font=("Helvetica", 8, "bold"),
            )

    def _draw_card_fan(
        self,
        x: float,
        y: float,
        hand: list[Card],
        horizontal: bool,
        direction: int = 1,
    ) -> None:
        count = min(len(hand), 9)
        if count == 0:
            return
        spacing = min(10, 62 / max(count, 1))
        start = -(count - 1) * spacing / 2
        for index in range(count):
            dx = start + index * spacing if horizontal else direction * abs(index - (count - 1) / 2) * 1.4
            dy = index * 1.5 if horizontal else start + index * spacing
            self._draw_card_back(x + dx - 20, y + dy - 28, 40, 56)

    def _draw_card_back(self, x: float, y: float, width: float, height: float) -> None:
        self._rounded_rect(x + 3, y + 4, x + width + 3, y + height + 4, 5, "#080609")
        self._rounded_rect(x, y, x + width, y + height, 5, "#e9ddc6", outline="#fff7e7")
        self._rounded_rect(x + 2, y + 2, x + width - 2, y + height - 2, 4, "#3c1020", outline="#8f6840")
        self._rounded_rect(x + 5, y + 5, x + width - 5, y + height - 5, 3, "#5a172d", outline=GOLD)
        cx, cy = x + width / 2, y + height / 2
        size = min(width, height) * 0.27
        self.canvas.create_polygon(
            cx, cy - size, cx + size, cy, cx, cy + size, cx - size, cy,
            fill="#2a0c17", outline=GOLD, width=1,
        )
        inner = size * 0.58
        self.canvas.create_polygon(
            cx, cy - inner, cx + inner, cy, cx, cy + inner, cx - inner, cy,
            fill="#7e2942", outline="#e3bd73",
        )
        dot = max(1.5, min(width, height) * 0.045)
        self.canvas.create_oval(cx - dot, cy - dot, cx + dot, cy + dot, fill=GOLD, outline="")

    def _draw_trick(self, width: int, height: int) -> None:
        center_x, center_y = width / 2, (height - 70) * 0.46
        positions = {
            0: (center_x, center_y + 70),
            1: (center_x - 105, center_y),
            2: (center_x, center_y - 70),
            3: (center_x + 105, center_y),
        }
        if not self.game.trick:
            self.canvas.create_text(
                center_x,
                center_y - 8,
                text="CURRENT TRICK",
                fill="#b08760",
                font=("Helvetica", 7, "bold"),
            )
            trump = "NO TRUMP" if self.game.trump is None else f"{self.game.trump.symbol} TRUMP"
            color = COURT_RED if self.game.trump is not None and self.game.trump.is_red else CREAM
            self.canvas.create_text(
                center_x, center_y + 13, text=trump, fill=color, font=("Helvetica", 8, "bold")
            )
            return

        for play in self.game.trick:
            x, y = positions[play.player]
            self._draw_card(x - 37.5, y - 56.5, play.card, 75, 113, label_override=play.label)

    def _draw_status(self, width: int, height: int) -> None:
        center_x = width / 2
        y = height - 270
        self._rounded_rect(center_x - 218, y - 31, center_x + 218, y + 42, 17, "#070609", outline="")
        self._rounded_rect(center_x - 214, y - 35, center_x + 214, y + 36, 15, "#171219", outline="#765036", width=2)
        self.canvas.create_line(center_x - 126, y - 35, center_x + 126, y - 35, fill=GOLD, width=2)
        text_x = center_x - 72 if self.game.phase == "complete" else center_x
        phase_label = {
            "trump_selection": "DECLARE TRUMP",
            "bidding": "BIDDING",
            "playing": "YOUR TURN" if self.game.current_player == 0 else "PLAYING",
            "trick_pause": "TRICK COMPLETE",
            "complete": "HAND COMPLETE",
            "game_over": "MATCH COMPLETE",
        }.get(self.game.phase, self.game.phase.upper())
        self.canvas.create_text(center_x, y - 23, text=phase_label, fill=GOLD, font=("Helvetica", 7, "bold"))
        message_y = y - 7
        if self.game.phase == "complete":
            message_y = y - 15
        self.canvas.create_text(text_x, message_y, text=self.game.message, fill=CREAM, font=("Helvetica", 12, "bold"))
        if self.game.phase == "complete":
            changes = "    ".join(
                f"{player.name}  +{score}"
                for player, score in zip(self.game.players, self.game.last_hand_scores)
            )
            self.canvas.create_text(text_x, y, text=changes, fill=GOLD, font=("Helvetica", 8, "bold"))

        trumps = self.game.legal_human_trumps()
        bids = self.game.legal_human_bids()
        displayed_bids = (
            list(range(self.game.hand_size + 1))
            if self.game.phase == "bidding" and self.game.current_player == 0
            else []
        )
        if trumps:
            labels = ("NT", "♥", "♦", "♣", "♠")
            total_width = len(trumps) * 58
            start = center_x - total_width / 2
            for offset, (trump, label) in enumerate(zip(trumps, labels)):
                x1 = start + offset * 58
                text_color = COURT_RED if trump is not None and trump.is_red else INK
                self._button(
                    x1 + 4,
                    y + 3,
                    x1 + 54,
                    y + 42,
                    label,
                    lambda value=trump: self._trump_click(value),
                    f"trump-{label}",
                    compact=True,
                    text_color=text_color,
                )
        elif displayed_bids:
            legal_bids = set(bids)
            total_width = len(displayed_bids) * 47
            start = center_x - total_width / 2
            for offset, bid in enumerate(displayed_bids):
                x1 = start + offset * 47
                self._button(
                    x1 + 3,
                    y + 3,
                    x1 + 44,
                    y + 42,
                    str(bid),
                    lambda value=bid: self._bid_click(value),
                    f"bid-{bid}",
                    compact=True,
                    enabled=bid in legal_bids,
                )
        elif self.game.phase == "complete":
            self._button(center_x + 145, y - 17, center_x + 235, y + 17, "NEXT HAND", self._advance_hand, "next-hand", compact=True)
        elif self.game.phase == "game_over":
            self._button(center_x - 92, y + 5, center_x + 92, y + 39, "NEW GAME", self._show_new_game_dialog, "restart", compact=True)
        else:
            hint = {
                "playing": "Gold outline = legal card" if self.game.current_player == 0 else "Watch the center play area",
                "trick_pause": "Winner shown before the next trick begins",
            }.get(self.game.phase, "")
            if hint:
                self.canvas.create_text(center_x, y + 15, text=hint, fill=MUTED, font=("Helvetica", 7, "bold"))

    def _draw_human_hand(self, width: int, height: int) -> None:
        suit_order = {suit: index for index, suit in enumerate(Suit)}
        hand = sorted(
            self.game.players[0].hand,
            key=lambda card: (
                1 if card.is_joker else 0,
                suit_order.get(card.suit, 4),
                card.rank or card.joker_number or 0,
            ),
        )
        legal = self.game.legal_human_cards()
        human_can_play = self.game.phase == "playing" and self.game.current_player == 0
        card_width, card_height = 75, 113
        available = width - 100
        group_gaps = sum(
            1
            for previous, current in zip(hand, hand[1:])
            if previous.suit != current.suit or previous.is_joker != current.is_joker
        )
        spacing = min(card_width + 7, (available - card_width - group_gaps * 8) / max(len(hand) - 1, 1))
        total = card_width + max(0, len(hand) - 1) * spacing + group_gaps * 8
        start_x = (width - total) / 2
        base_y = height - 143
        group_offset = 0

        for index, card in enumerate(hand):
            if index and (hand[index - 1].suit != card.suit or hand[index - 1].is_joker != card.is_joker):
                group_offset += 8
            x = start_x + index * spacing + group_offset
            key = f"card-{card.joker_number if card.is_joker else card.label}"
            playable = human_can_play and card in legal
            visible = self.game.phase in ("trump_selection", "bidding", "playing", "trick_pause")
            hovered = self.hover_key == key and playable
            y = base_y - (14 if hovered else (5 if playable else 0))
            self._draw_card(x, y, card, card_width, card_height, enabled=visible, hovered=hovered, highlighted=playable)
            if playable:
                self.hit_regions.append(((x - 4, y - 5, x + card_width + 4, y + card_height + 5), lambda selected=card: self._card_click(selected), key))

    def _draw_card(
        self,
        x: float,
        y: float,
        card: Card,
        width: float,
        height: float,
        enabled: bool = True,
        hovered: bool = False,
        highlighted: bool = False,
        label_override: str | None = None,
    ) -> None:
        shadow = 9 if hovered else 4
        if highlighted:
            self._rounded_rect(x - 4, y - 4, x + width + 4, y + height + 4, 11, "#9b7042", outline="")
        self._rounded_rect(x + shadow, y + shadow, x + width + shadow, y + height + shadow, 9, "#080609")
        fill = CARD_IVORY if enabled else "#c7c7bd"
        outline = "#f1d69d" if highlighted else ("#ead9b8" if enabled else "#777b75")
        self._rounded_rect(x, y, x + width, y + height, 9, fill, outline=outline, width=3 if highlighted else 1)

        image = self._card_image(card)
        if image is not None:
            self.canvas.create_image(x + width / 2, y + height / 2, image=image)
            if not enabled:
                self.canvas.create_rectangle(
                    x + 1, y + 1, x + width - 1, y + height - 1,
                    fill="#777777", outline="", stipple="gray50",
                )
            if label_override and label_override != card.label:
                self.canvas.create_rectangle(
                    x + 4, y + height - 19, x + width - 4, y + height - 4,
                    fill=INK, outline=GOLD,
                )
                self.canvas.create_text(
                    x + width / 2, y + height - 11,
                    text=label_override.replace("JOKER ", ""),
                    fill=CREAM, font=("Helvetica", 6, "bold"),
                )
            return

        if card.is_joker:
            self._draw_joker_face(x, y, width, height, label_override)
            return

        self._draw_ordinary_face(x, y, width, height, card)

    def _card_image(self, card: Card) -> tk.PhotoImage | None:
        if card.is_joker:
            return self.card_images.get("redJoker" if card.joker_number == 1 else "blackJoker")
        suit = SUIT_ASSET_NAMES.get(card.suit)
        rank = RANK_ASSET_NAMES.get(card.rank, str(card.rank))
        return self.card_images.get(f"{suit}{rank}")

    def _draw_ordinary_face(self, x: float, y: float, width: float, height: float, card: Card) -> None:
        color = RED if card.suit and card.suit.is_red else "#17211d"
        rank = card.label[:-1]
        suit = card.suit.symbol
        corner_size = max(11, int(width * 0.18))
        self.canvas.create_text(x + 10, y + 8, anchor="nw", text=rank, fill=color, font=("Georgia", corner_size, "bold"))
        self.canvas.create_text(x + 11, y + 27, anchor="nw", text=suit, fill=color, font=("Georgia", max(11, int(width * 0.17))))
        self.canvas.create_text(x + width - 10, y + height - 8, anchor="se", text=rank, fill=color, font=("Georgia", corner_size, "bold"))
        self.canvas.create_text(x + width - 11, y + height - 27, anchor="se", text=suit, fill=color, font=("Georgia", max(11, int(width * 0.17))))

        if card.rank == 14:
            self.canvas.create_text(x + width / 2, y + height / 2, text=suit, fill=color, font=("Georgia", max(32, int(width * 0.55))))
            self.canvas.create_oval(x + width * 0.32, y + height * 0.3, x + width * 0.68, y + height * 0.7, outline="#d9caa8", width=1)
        elif card.rank in (11, 12, 13):
            self._draw_court_face(x, y, width, height, card.rank, suit, color)
        else:
            self._draw_pips(x, y, width, height, card.rank, suit, color)

    def _draw_pips(self, x: float, y: float, width: float, height: float, rank: int, suit: str, color: str) -> None:
        pip_size = max(11, int(width * 0.2))
        for px, py in PIP_LAYOUTS.get(rank, ()):
            self.canvas.create_text(x + width * px, y + height * py, text=suit, fill=color, font=("Georgia", pip_size))

    def _draw_court_face(self, x: float, y: float, width: float, height: float, rank: int, suit: str, color: str) -> None:
        cx, cy = x + width / 2, y + height / 2
        left, top = x + width * 0.24, y + height * 0.18
        right, bottom = x + width * 0.76, y + height * 0.82
        accent = COURT_RED if color == RED else COURT_BLUE
        letter = {11: "J", 12: "Q", 13: "K"}[rank]

        self._rounded_rect(left, top, right, bottom, width * 0.09, "#f3e7c7", outline=COURT_GOLD, width=2)
        self.canvas.create_polygon(
            cx, top + 3,
            right - 3, cy,
            cx, bottom - 3,
            left + 3, cy,
            fill=accent,
            outline=COURT_GOLD,
            width=1,
        )
        self.canvas.create_oval(
            cx - width * 0.2,
            cy - width * 0.2,
            cx + width * 0.2,
            cy + width * 0.2,
            fill=CARD_IVORY,
            outline=COURT_GOLD,
            width=2,
        )
        self.canvas.create_text(
            cx,
            cy - 1,
            text=letter,
            fill=accent,
            font=("Georgia", max(19, int(width * 0.32)), "bold"),
        )

        # Mirrored suit and filigree details keep court cards distinct without
        # becoming muddy at the small sizes used in a player's hand.
        ornament_size = max(9, int(width * 0.14))
        self.canvas.create_text(cx, top + height * 0.075, text=suit, fill=color, font=("Georgia", ornament_size))
        self.canvas.create_text(cx, bottom - height * 0.075, text=suit, fill=color, font=("Georgia", ornament_size))
        self.canvas.create_arc(left + 4, top + 4, right - 4, cy + 5, start=15, extent=150, style="arc", outline=COURT_GOLD, width=1)
        self.canvas.create_arc(left + 4, cy - 5, right - 4, bottom - 4, start=195, extent=150, style="arc", outline=COURT_GOLD, width=1)

    def _draw_joker_face(self, x: float, y: float, width: float, height: float, label: str | None) -> None:
        number = label or "JOKER"
        cx, cy = x + width / 2, y + height * 0.47
        radius = width * 0.31
        self.canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius, fill="#f3e7c7", outline=COURT_GOLD, width=2)
        self.canvas.create_polygon(cx, cy - radius, cx + radius, cy, cx, cy + radius, fill=BLUE, outline="")
        self.canvas.create_polygon(cx, cy - radius, cx - radius, cy, cx, cy + radius, fill=RED, outline="")
        inner = radius * 0.52
        self.canvas.create_polygon(
            cx, cy - inner,
            cx + inner, cy,
            cx, cy + inner,
            cx - inner, cy,
            fill=CARD_IVORY,
            outline=COURT_GOLD,
            width=2,
        )
        self.canvas.create_text(cx, cy - 1, text="J", fill=INK, font=("Georgia", max(20, int(width * 0.34)), "bold"))
        for px, py in ((cx, cy - radius), (cx + radius, cy), (cx, cy + radius), (cx - radius, cy)):
            self.canvas.create_oval(px - 3, py - 3, px + 3, py + 3, fill=GOLD, outline=GOLD_DARK)
        self.canvas.create_text(
            x + width / 2,
            y + height - 12,
            text=number,
            fill="#28221b",
            font=("Helvetica", max(7, int(width * 0.09)), "bold"),
            width=width - 12,
        )

    def _button(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        text: str,
        callback: Callable[[], None],
        key: str,
        compact: bool = False,
        enabled: bool = True,
        text_color: str | None = None,
        secondary: bool = False,
    ) -> None:
        hovered = enabled and self.hover_key == key
        if secondary:
            fill = "#28202a" if hovered else "#151219"
            outline = GOLD if hovered else "#513b31"
            text_fill = text_color or CREAM
        else:
            fill = "#f0d391" if hovered else ("#c99c51" if enabled else "#4d4747")
            outline = "#ffe4a6" if hovered else (GOLD_DARK if enabled else "#686161")
            text_fill = (text_color or "#23170e") if enabled else "#aaa3a0"
        self._rounded_rect(x1 + 2, y1 + 3, x2 + 2, y2 + 3, 10, "#080609", outline="")
        self._rounded_rect(x1, y1, x2, y2, 10, fill, outline=outline, width=1)
        self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=text, fill=text_fill, font=("Helvetica", 9 if compact else 11, "bold"))
        if enabled:
            self.hit_regions.append(((x1, y1, x2, y2), callback, key))

    def _rounded_rect(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        radius: float,
        fill: str,
        outline: str = "",
        width: int = 1,
    ) -> int:
        points = [
            x1 + radius, y1, x2 - radius, y1, x2, y1, x2, y1 + radius,
            x2, y2 - radius, x2, y2, x2 - radius, y2, x1 + radius, y2,
            x1, y2, x1, y2 - radius, x1, y1 + radius, x1, y1,
        ]
        return self.canvas.create_polygon(
            points, smooth=True, splinesteps=24, fill=fill, outline=outline, width=width
        )

    def _on_click(self, event: tk.Event) -> None:
        for (x1, y1, x2, y2), callback, _key in reversed(self.hit_regions):
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                callback()
                return

    def _on_motion(self, event: tk.Event) -> None:
        key = None
        for (x1, y1, x2, y2), _callback, region_key in reversed(self.hit_regions):
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                key = region_key
                break
        if key != self.hover_key:
            self.hover_key = key
            self.canvas.configure(cursor="hand2" if key else "arrow")
            self.render()

    def _on_leave(self, _event: tk.Event) -> None:
        if self.hover_key is not None:
            self.hover_key = None
            self.canvas.configure(cursor="arrow")
            self.render()

    def _start_new_game(
        self,
        dialog: tk.Toplevel,
        mode: str,
        pairs: bool,
        xisti_enabled: bool,
        xisti_size: str,
        perfect_set_bonus: bool,
        trumpless_bias: bool,
        card_design: str,
        difficulty: str,
        pacing: str,
    ) -> None:
        try:
            penalty = max(0, int(xisti_size)) if xisti_enabled else 0
        except ValueError:
            penalty = 200 if xisti_enabled else 0
        self._cancel_progress()
        self.pacing = pacing
        self.card_design = card_design
        self._load_card_assets()
        config = GameConfig(
            mode=mode,
            pairs=pairs,
            xisti_penalty=penalty,
            perfect_set_bonus=perfect_set_bonus,
            trumpless_bias=trumpless_bias,
        )
        self.game = Game(difficulty=difficulty, auto_advance_ai=False, config=config)
        self.event_log = []
        self.last_logged_message = ""
        dialog.destroy()
        self.render()

    def _cycle_card_design(self) -> None:
        designs = list(DECK_LABELS)
        self.card_design = designs[(designs.index(self.card_design) + 1) % len(designs)]
        self._load_card_assets()
        self.render()

    def _cycle_difficulty(self) -> None:
        levels = ["easy", "normal", "hard", "expert"]
        current = levels.index(self.game.difficulty)
        self.game.difficulty = levels[(current + 1) % len(levels)]
        self.render()

    def _advance_hand(self) -> None:
        self._cancel_progress()
        self.game.advance_hand()
        self.render()

    def _bid_click(self, bid: int) -> None:
        self.game.place_human_bid(bid)
        self.render()

    def _trump_click(self, trump: Suit | None) -> None:
        self.game.declare_human_trump(trump)
        self.render()

    def _card_click(self, card: Card) -> None:
        if card.is_joker:
            self._show_joker_dialog(card)
            return
        self.game.play_human_card(card)
        self.render()

    def _schedule_progress(self) -> None:
        if self.progress_timer is not None:
            return
        delay = None
        callback: Callable[[], None] | None = None
        if self.game.phase == "trick_pause":
            delay = {"fast": 650, "normal": 1_350, "slow": 2_200}[self.pacing]
            callback = self._resolve_trick
        elif self.game.current_player != 0 and self.game.phase in ("trump_selection", "bidding"):
            delay = {"fast": 250, "normal": 550, "slow": 900}[self.pacing]
            callback = self._step_ai
        elif self.game.current_player != 0 and self.game.phase == "playing":
            delay = {"fast": 400, "normal": 850, "slow": 1_400}[self.pacing]
            callback = self._step_ai
        if callback is not None and delay is not None:
            self.progress_timer = self.root.after(delay, callback)

    def _cancel_progress(self) -> None:
        if self.progress_timer is not None:
            self.root.after_cancel(self.progress_timer)
            self.progress_timer = None

    def _step_ai(self) -> None:
        self.progress_timer = None
        self.game.step_ai()
        self.render()

    def _resolve_trick(self) -> None:
        self.progress_timer = None
        self.game.resolve_trick()
        self.render()

    def _show_new_game_dialog(self) -> None:
        self._cancel_progress()
        dialog = tk.Toplevel(self.root)
        dialog.title("New Game")
        dialog.geometry("540x755")
        dialog.resizable(False, False)
        dialog.configure(bg=INK, padx=28, pady=22)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.protocol("WM_DELETE_WINDOW", lambda: self._close_setup_dialog(dialog))

        mode = tk.StringVar(value=self.game.config.mode)
        pairs = tk.BooleanVar(value=self.game.config.pairs)
        xisti_enabled = tk.BooleanVar(value=self.game.config.xisti_penalty > 0)
        xisti_size = tk.StringVar(value=str(self.game.config.xisti_penalty or 200))
        perfect_bonus = tk.BooleanVar(value=self.game.config.perfect_set_bonus)
        trumpless_bias = tk.BooleanVar(value=self.game.config.trumpless_bias)
        difficulty = tk.StringVar(value=self.game.difficulty)
        pacing = tk.StringVar(value=self.pacing)
        card_design = tk.StringVar(value=self.card_design)

        tk.Label(dialog, text="NEW GAME", bg=INK, fg=CREAM, font=("Helvetica", 22, "bold")).pack(anchor="w")
        tk.Label(
            dialog,
            text="Choose the rules for this match.",
            bg=INK,
            fg=MUTED,
            font=("Helvetica", 11),
        ).pack(anchor="w", pady=(2, 18))

        self._setup_section(dialog, "GAME MODE")
        self._radio(dialog, "Standard • 24 hands", mode, "standard")
        self._radio(dialog, "Only 9s • four sets of 4×9", mode, "only_nines")
        tk.Checkbutton(
            dialog,
            text="Play in pairs • You + Giorgi vs Nino + Tamar",
            variable=pairs,
            bg=INK,
            fg=CREAM,
            selectcolor=FELT_DARK,
            activebackground=INK,
            activeforeground=CREAM,
            font=("Helvetica", 11, "bold"),
        ).pack(anchor="w", pady=(6, 2))

        self._setup_section(dialog, "SCORING")
        check = tk.Checkbutton(
            dialog,
            text="Enable ხიშტი when bid ≥ 1 and tricks = 0",
            variable=xisti_enabled,
            bg=INK,
            fg=CREAM,
            selectcolor=FELT_DARK,
            activebackground=INK,
            activeforeground=CREAM,
            font=("Helvetica", 11, "bold"),
        )
        check.pack(anchor="w", pady=2)
        penalty_row = tk.Frame(dialog, bg=INK)
        penalty_row.pack(fill="x", pady=(4, 2))
        tk.Label(penalty_row, text="ხიშტი penalty", bg=INK, fg=MUTED).pack(side="left")
        tk.Entry(
            penalty_row,
            textvariable=xisti_size,
            width=8,
            justify="center",
            bg=CREAM,
            fg=INK,
            relief="flat",
            font=("Helvetica", 11, "bold"),
        ).pack(side="left", padx=10)
        tk.Label(penalty_row, text="points", bg=INK, fg=MUTED).pack(side="left")
        tk.Checkbutton(
            dialog,
            text="Enable perfect-set bonus",
            variable=perfect_bonus,
            bg=INK,
            fg=CREAM,
            selectcolor=FELT_DARK,
            activebackground=INK,
            activeforeground=CREAM,
            font=("Helvetica", 11, "bold"),
        ).pack(anchor="w", pady=2)

        self._setup_section(dialog, "OPPONENTS")
        tk.Checkbutton(
            dialog,
            text="Trumpless bias for AI-declared 9-card hands",
            variable=trumpless_bias,
            bg=INK,
            fg=CREAM,
            selectcolor=FELT_DARK,
            activebackground=INK,
            activeforeground=CREAM,
            font=("Helvetica", 11, "bold"),
        ).pack(anchor="w", pady=2)
        tk.Label(
            dialog,
            text="AI chooses trump only late in a set to stop another player's perfect set.",
            bg=INK,
            fg=MUTED,
            font=("Helvetica", 9),
            wraplength=445,
            justify="left",
        ).pack(anchor="w", pady=(0, 3))
        self._option_row(dialog, "AI difficulty", difficulty, ("easy", "normal", "hard", "expert"))
        self._option_row(dialog, "Play speed", pacing, ("fast", "normal", "slow"))
        self._option_row(dialog, "Card design", card_design, tuple(DECK_LABELS))

        actions = tk.Frame(dialog, bg=INK)
        actions.pack(side="bottom", fill="x", pady=(20, 0))
        tk.Button(
            actions,
            text="CANCEL",
            command=lambda: self._close_setup_dialog(dialog),
            bg="#29362f",
            fg=CREAM,
            activebackground="#3a4a42",
            relief="flat",
            padx=22,
            pady=11,
            cursor="hand2",
        ).pack(side="left")
        tk.Button(
            actions,
            text="START GAME",
            command=lambda: self._start_new_game(
                dialog,
                mode.get(),
                pairs.get(),
                xisti_enabled.get(),
                xisti_size.get(),
                perfect_bonus.get(),
                trumpless_bias.get(),
                card_design.get(),
                difficulty.get(),
                pacing.get(),
            ),
            bg=GOLD,
            fg=INK,
            activebackground="#ffe09a",
            relief="flat",
            padx=28,
            pady=11,
            font=("Helvetica", 11, "bold"),
            cursor="hand2",
        ).pack(side="right")

    def _close_setup_dialog(self, dialog: tk.Toplevel) -> None:
        dialog.destroy()
        self.render()

    def _setup_section(self, parent: tk.Widget, text: str) -> None:
        tk.Label(parent, text=text, bg=INK, fg=GOLD, font=("Helvetica", 9, "bold")).pack(
            anchor="w", pady=(14, 5)
        )

    def _radio(self, parent: tk.Widget, text: str, variable: tk.StringVar, value: str) -> None:
        tk.Radiobutton(
            parent,
            text=text,
            variable=variable,
            value=value,
            bg=INK,
            fg=CREAM,
            selectcolor=FELT_DARK,
            activebackground=INK,
            activeforeground=CREAM,
            font=("Helvetica", 11, "bold"),
        ).pack(anchor="w", pady=2)

    def _option_row(
        self,
        parent: tk.Widget,
        label: str,
        variable: tk.StringVar,
        options: tuple[str, ...],
    ) -> None:
        row = tk.Frame(parent, bg=INK)
        row.pack(fill="x", pady=3)
        tk.Label(row, text=label, bg=INK, fg=CREAM, font=("Helvetica", 11, "bold")).pack(side="left")
        tk.OptionMenu(row, variable, *options).pack(side="right")

    def _show_scoreboard(self) -> None:
        self._cancel_progress()
        dialog = tk.Toplevel(self.root)
        dialog.title("Scoreboard")
        dialog.geometry("760x580")
        dialog.configure(bg=INK, padx=22, pady=18)
        dialog.transient(self.root)
        dialog.protocol("WM_DELETE_WINDOW", lambda: self._close_scoreboard(dialog))

        tk.Label(dialog, text="SCOREBOARD", bg=INK, fg=CREAM, font=("Helvetica", 21, "bold")).pack(anchor="w")
        xisti = f"-{self.game.config.xisti_penalty}" if self.game.config.xisti_penalty else "Off"
        details = (
            f"{self.game.config.mode_label}  •  Hand {self.game.hand_number}/{self.game.total_hands}"
            f"  •  ხიშტი {xisti}  •  Perfect-set bonus "
            f"{'On' if self.game.config.perfect_set_bonus else 'Off'}"
            f"  •  Trumpless bias {'On' if self.game.config.trumpless_bias else 'Off'}"
        )
        tk.Label(dialog, text=details, bg=INK, fg=MUTED, font=("Helvetica", 10)).pack(anchor="w", pady=(2, 14))
        live = "    ".join(
            f"{player.name}: bid {self._bid(player.bid)}, tricks {player.tricks}"
            for player in self.game.players
        )
        if self.game.config.pairs:
            team_a, team_b = self.game.team_scores
            live = f"TEAM GOLD  You + Giorgi: {team_a}    •    TEAM BLUE  Nino + Tamar: {team_b}\n{live}"
        tk.Label(
            dialog,
            text=live,
            bg="#17241f",
            fg=CREAM,
            padx=10,
            pady=8,
            font=("Helvetica", 9, "bold"),
        ).pack(fill="x", pady=(0, 10))

        table_container = tk.Frame(dialog, bg=INK)
        table_container.pack(fill="both", expand=True)
        table_canvas = tk.Canvas(table_container, bg=INK, highlightthickness=0)
        scrollbar = tk.Scrollbar(table_container, orient="vertical", command=table_canvas.yview)
        table_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        table_canvas.pack(side="left", fill="both", expand=True)
        table = tk.Frame(table_canvas, bg=INK)
        table_window = table_canvas.create_window((0, 0), window=table, anchor="nw")
        table.bind(
            "<Configure>",
            lambda _event: table_canvas.configure(scrollregion=table_canvas.bbox("all")),
        )
        table_canvas.bind(
            "<Configure>",
            lambda event: table_canvas.itemconfigure(table_window, width=event.width),
        )
        headers = ["Hand", *[player.name for player in self.game.players]]
        for column, text in enumerate(headers):
            tk.Label(
                table,
                text=text.upper(),
                bg="#26362f",
                fg=GOLD,
                padx=10,
                pady=8,
                font=("Helvetica", 9, "bold"),
            ).grid(row=0, column=column, sticky="nsew", padx=1, pady=1)
            table.grid_columnconfigure(column, weight=1)

        row = 1
        for index, scores in enumerate(self.game.score_history):
            cumulative = self.game.cumulative_history[index]
            values = [str(index + 1), *[
                f"{score:+d}\n{cumulative[player_index]}"
                for player_index, score in enumerate(scores)
            ]]
            for column, text in enumerate(values):
                fg = RED if column and scores[column - 1] < 0 else CREAM
                tk.Label(
                    table,
                    text=text,
                    bg="#17241f" if row % 2 else "#1d2c26",
                    fg=fg,
                    padx=8,
                    pady=6,
                    font=("Helvetica", 9, "bold" if column else "normal"),
                ).grid(row=row, column=column, sticky="nsew", padx=1, pady=1)
            row += 1

        current = ["TOTAL", *[str(player.score) for player in self.game.players]]
        for column, text in enumerate(current):
            tk.Label(
                table,
                text=text,
                bg=GOLD,
                fg=INK,
                padx=8,
                pady=9,
                font=("Helvetica", 10, "bold"),
            ).grid(row=row, column=column, sticky="nsew", padx=1, pady=(8, 1))

        tk.Button(
            dialog,
            text="CLOSE",
            command=lambda: self._close_scoreboard(dialog),
            bg=GOLD,
            fg=INK,
            relief="flat",
            padx=24,
            pady=9,
            font=("Helvetica", 10, "bold"),
            cursor="hand2",
        ).pack(anchor="e", pady=(14, 0))

    def _show_match_history(self) -> None:
        self._cancel_progress()
        dialog = tk.Toplevel(self.root)
        dialog.title("Match History")
        dialog.geometry("1040x620")
        dialog.configure(bg=INK, padx=22, pady=18)
        dialog.transient(self.root)
        dialog.protocol("WM_DELETE_WINDOW", lambda: self._close_scoreboard(dialog))

        tk.Label(dialog, text="MATCH HISTORY", bg=INK, fg=CREAM, font=("Helvetica", 21, "bold")).pack(anchor="w")
        tk.Label(
            dialog,
            text="Each player cell shows bid → tricks, score change, then cumulative total.",
            bg=INK,
            fg=MUTED,
            font=("Helvetica", 10),
        ).pack(anchor="w", pady=(2, 8))
        live = "    ".join(
            f"{player.name}: {player.score} pts  •  bid {self._bid(player.bid)}  •  tricks {player.tricks}"
            for player in self.game.players
        )
        if self.game.config.pairs:
            team_a, team_b = self.game.team_scores
            live = f"TEAM GOLD  {team_a}    •    TEAM BLUE  {team_b}\n{live}"
        tk.Label(
            dialog,
            text=live,
            bg="#17241f",
            fg=CREAM,
            padx=12,
            pady=9,
            font=("Helvetica", 9, "bold"),
        ).pack(fill="x", pady=(0, 12))

        container = tk.Frame(dialog, bg=INK)
        container.pack(fill="both", expand=True)
        canvas = tk.Canvas(container, bg=INK, highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        table = tk.Frame(canvas, bg=INK)
        window = canvas.create_window((0, 0), window=table, anchor="nw")
        table.bind("<Configure>", lambda _event: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda event: canvas.itemconfigure(window, width=event.width))

        headers = ["Set / Hand", "Dealer", "Trump", *[player.name for player in self.game.players]]
        for column, text in enumerate(headers):
            tk.Label(
                table,
                text=text.upper(),
                bg="#26362f",
                fg=GOLD,
                padx=8,
                pady=8,
                font=("Helvetica", 9, "bold"),
            ).grid(row=0, column=column, sticky="nsew", padx=1, pady=1)
            table.grid_columnconfigure(column, weight=2 if column >= 3 else 1)

        for row, record in enumerate(self.game.hand_history, start=1):
            trump = record.trump.symbol if record.trump else "NT"
            values = [
                f"{record.set_number} / {record.hand_number}\n{record.hand_size} cards",
                self.game.players[record.dealer].name,
                trump,
                *[
                    f"{record.bids[index]} → {record.tricks[index]}\n{record.scores[index]:+d}  •  {record.cumulative[index]}"
                    for index in range(4)
                ],
            ]
            for column, text in enumerate(values):
                score = record.scores[column - 3] if column >= 3 else 0
                tk.Label(
                    table,
                    text=text,
                    bg="#17241f" if row % 2 else "#1d2c26",
                    fg=RED if score < 0 else CREAM,
                    padx=8,
                    pady=7,
                    font=("Helvetica", 9, "bold" if column >= 3 else "normal"),
                ).grid(row=row, column=column, sticky="nsew", padx=1, pady=1)

        if not self.game.hand_history:
            tk.Label(
                table,
                text="Complete a hand to see its bids and results here.",
                bg="#17241f",
                fg=MUTED,
                padx=12,
                pady=24,
                font=("Helvetica", 11),
            ).grid(row=1, column=0, columnspan=len(headers), sticky="nsew", padx=1, pady=1)
        else:
            total_row = len(self.game.hand_history) + 1
            totals = ["TOTAL", "", "", *[str(player.score) for player in self.game.players]]
            for column, text in enumerate(totals):
                tk.Label(
                    table,
                    text=text,
                    bg=GOLD,
                    fg=INK,
                    padx=8,
                    pady=9,
                    font=("Helvetica", 10, "bold"),
                ).grid(row=total_row, column=column, sticky="nsew", padx=1, pady=(8, 1))

        tk.Button(
            dialog,
            text="CLOSE",
            command=lambda: self._close_scoreboard(dialog),
            bg=GOLD,
            fg=INK,
            relief="flat",
            padx=24,
            pady=9,
            font=("Helvetica", 10, "bold"),
            cursor="hand2",
        ).pack(anchor="e", pady=(14, 0))

    def _close_scoreboard(self, dialog: tk.Toplevel) -> None:
        dialog.destroy()
        self.render()

    def _show_joker_dialog(self, card: Card) -> None:
        dialog = tk.Toplevel(self.root)
        dialog.title("Declare Joker")
        dialog.geometry("430x280")
        dialog.resizable(False, False)
        dialog.configure(bg=INK)
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="DECLARE JOKER", bg=INK, fg=CREAM, font=("Helvetica", 19, "bold")).pack(pady=(24, 4))
        instruction = "Choose how this Joker will play" if self.game.trick else "Choose strength and the suit to lead"
        tk.Label(dialog, text=instruction, bg=INK, fg=MUTED, font=("Helvetica", 11)).pack(pady=(0, 18))

        if self.game.trick:
            row = tk.Frame(dialog, bg=INK)
            row.pack()
            self._dialog_button(row, "HIGH", lambda: self._declare_joker(dialog, card, True, None))
            self._dialog_button(row, "LOW", lambda: self._declare_joker(dialog, card, False, None))
            return

        for high, label in ((True, "HIGH"), (False, "LOW")):
            row = tk.Frame(dialog, bg=INK)
            row.pack(pady=5)
            tk.Label(row, text=label, width=6, bg=INK, fg=GOLD, font=("Helvetica", 10, "bold")).pack(side="left", padx=(0, 8))
            for suit in Suit:
                self._dialog_button(
                    row,
                    suit.symbol,
                    lambda mode=high, selected=suit: self._declare_joker(dialog, card, mode, selected),
                    red=suit.is_red,
                )

    def _dialog_button(self, parent: tk.Widget, text: str, callback: Callable[[], None], red: bool = False) -> None:
        tk.Button(
            parent,
            text=text,
            command=callback,
            bg=CREAM,
            fg=RED if red else INK,
            activebackground=GOLD,
            activeforeground=INK,
            relief="flat",
            borderwidth=0,
            padx=17,
            pady=11,
            font=("Helvetica", 12, "bold"),
            cursor="hand2",
        ).pack(side="left", padx=4)

    def _declare_joker(self, dialog: tk.Toplevel, card: Card, high: bool, suit: Suit | None) -> None:
        dialog.destroy()
        self.game.play_human_card(card, joker_high=high, declared_suit=suit)
        self.render()

    @staticmethod
    def _bid(value: int | None) -> str:
        return "–" if value is None else str(value)
