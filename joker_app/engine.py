from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import random


class Suit(Enum):
    HEARTS = ("♥", True)
    DIAMONDS = ("♦", True)
    CLUBS = ("♣", False)
    SPADES = ("♠", False)

    @property
    def symbol(self) -> str:
        return self.value[0]

    @property
    def is_red(self) -> bool:
        return self.value[1]


RANK_LABELS = {11: "J", 12: "Q", 13: "K", 14: "A"}
MATCH_SCHEDULE = [*range(1, 9), *([9] * 4), *range(8, 0, -1), *([9] * 4)]
SET_END_HANDS = {8, 12, 20, 24}
ONLY_NINES_SCHEDULE = [9] * 16
ONLY_NINES_SET_END_HANDS = {4, 8, 12, 16}


@dataclass(frozen=True)
class GameConfig:
    mode: str = "standard"
    pairs: bool = False
    xisti_penalty: int = 200
    perfect_set_bonus: bool = True
    trumpless_bias: bool = True

    @property
    def schedule(self) -> list[int]:
        return ONLY_NINES_SCHEDULE if self.mode == "only_nines" else MATCH_SCHEDULE

    @property
    def set_end_hands(self) -> set[int]:
        return ONLY_NINES_SET_END_HANDS if self.mode == "only_nines" else SET_END_HANDS

    @property
    def mode_label(self) -> str:
        schedule = "Only 9s" if self.mode == "only_nines" else "Standard"
        return f"{schedule} Pairs" if self.pairs else schedule


@dataclass(frozen=True)
class HandRecord:
    hand_number: int
    set_number: int
    hand_size: int
    dealer: int
    trump: Suit | None
    bids: tuple[int, ...]
    tricks: tuple[int, ...]
    scores: tuple[int, ...]
    cumulative: tuple[int, ...]


@dataclass(frozen=True)
class Card:
    suit: Suit | None = None
    rank: int | None = None
    joker_number: int | None = None

    @property
    def is_joker(self) -> bool:
        return self.joker_number is not None

    @property
    def label(self) -> str:
        if self.is_joker:
            return f"JOKER {self.joker_number}"
        return f"{RANK_LABELS.get(self.rank, str(self.rank))}{self.suit.symbol}"


@dataclass(frozen=True)
class PlayedCard:
    player: int
    card: Card
    joker_high: bool | None = None
    declared_suit: Suit | None = None

    @property
    def label(self) -> str:
        if not self.card.is_joker:
            return self.card.label
        mode = "HIGH" if self.joker_high else "LOW"
        suit = f" {self.declared_suit.symbol}" if self.declared_suit else ""
        return f"JOKER {mode}{suit}"


def legal_actions(
    player: int,
    hand: list[Card],
    trick: list[PlayedCard],
    trump: Suit | None,
) -> list[PlayedCard]:
    actions: list[PlayedCard] = []
    for card in legal_cards(hand, trick, trump):
        if not card.is_joker:
            actions.append(PlayedCard(player, card))
        elif trick:
            actions.extend((PlayedCard(player, card, True), PlayedCard(player, card, False)))
        else:
            for high in (True, False):
                actions.extend(PlayedCard(player, card, high, suit) for suit in Suit)
    return actions


@dataclass
class Player:
    name: str
    hand: list[Card] = field(default_factory=list)
    bid: int | None = None
    tricks: int = 0
    score: int = 0
    set_scores: list[int] = field(default_factory=list)


def make_deck() -> list[Card]:
    deck = [
        Card(suit, rank)
        for suit in Suit
        for rank in range(6, 15)
        if not (rank == 6 and suit in (Suit.CLUBS, Suit.SPADES))
    ]
    deck.extend([Card(joker_number=1), Card(joker_number=2)])
    return deck


def led_suit(trick: list[PlayedCard]) -> Suit | None:
    if not trick:
        return None
    return trick[0].declared_suit if trick[0].card.is_joker else trick[0].card.suit


def legal_cards(hand: list[Card], trick: list[PlayedCard], trump: Suit | None) -> set[Card]:
    if not trick:
        return set(hand)

    suit = led_suit(trick)
    jokers = [card for card in hand if card.is_joker]
    following = [card for card in hand if card.suit == suit]

    if following:
        if trick[0].card.is_joker and trick[0].joker_high:
            highest = max(following, key=lambda card: card.rank)
            return {highest, *jokers}
        return set(following + jokers)

    # If a Joker named trump, players without trump may discard freely.
    if trick[0].card.is_joker and suit == trump:
        return set(hand)

    trumps = [card for card in hand if card.suit == trump] if trump else []
    if trumps:
        return set(trumps + jokers)
    return set(hand)


def trick_winner(trick: list[PlayedCard], trump: Suit | None) -> int:
    if not trick:
        raise ValueError("Cannot find the winner of an empty trick")

    high_jokers = [play for play in trick if play.card.is_joker and play.joker_high]
    first = trick[0]
    if high_jokers:
        high_lead_can_be_trumped = (
            first.card.is_joker
            and first.joker_high
            and trump is not None
            and first.declared_suit != trump
            and any(not play.card.is_joker and play.card.suit == trump for play in trick)
        )
        if not high_lead_can_be_trumped or len(high_jokers) > 1:
            return high_jokers[-1].player

    suit = led_suit(trick)
    trumps = [play for play in trick if play.card.suit == trump] if trump is not None else []
    candidates = trumps or [play for play in trick if play.card.suit == suit]
    if candidates:
        return max(candidates, key=lambda play: play.card.rank).player

    # A low Joker wins only when nobody played the named suit, trump, or high Joker.
    return first.player


def hand_score(
    bid: int,
    tricks: int,
    available_tricks: int,
    xisti_penalty: int = 0,
) -> int:
    if bid >= 1 and tricks == 0 and xisti_penalty > 0:
        return -xisti_penalty
    if bid != tricks:
        return tricks * 10
    if bid == available_tricks:
        return bid * 100
    return bid * 50 + 50


class Game:
    def __init__(
        self,
        seed: int | None = None,
        difficulty: str = "normal",
        auto_advance_ai: bool = True,
        config: GameConfig | None = None,
    ) -> None:
        self.rng = random.Random(seed)
        self.difficulty = difficulty
        self.auto_advance_ai = auto_advance_ai
        self.config = config or GameConfig()
        self.players = [Player(name) for name in ("You", "Nino", "Giorgi", "Tamar")]
        self.hand_index = 0
        self.dealer = 0
        self.trump: Suit | None = None
        self.trump_indicator: Card | None = None
        self.trump_indicator_in_play = False
        self.trick: list[PlayedCard] = []
        self.completed_tricks: list[list[PlayedCard]] = []
        self.play_history: list[PlayedCard] = []
        self.void_suits: list[set[Suit]] = [set() for _ in range(4)]
        self.current_player = 0
        self.phase = "bidding"
        self.message = ""
        self.last_hand_scores = [0, 0, 0, 0]
        self.score_history: list[list[int]] = []
        self.cumulative_history: list[list[int]] = []
        self.hand_history: list[HandRecord] = []
        self.start_hand()

    @property
    def hand_size(self) -> int:
        return self.config.schedule[self.hand_index]

    @property
    def hand_number(self) -> int:
        return self.hand_index + 1

    @property
    def set_number(self) -> int:
        return 1 + sum(self.hand_number > end for end in sorted(self.config.set_end_hands))

    @property
    def total_hands(self) -> int:
        return len(self.config.schedule)

    @property
    def round_in_set(self) -> int:
        previous_end = max(
            (end for end in self.config.set_end_hands if end < self.hand_number),
            default=0,
        )
        return self.hand_number - previous_end

    @property
    def first_bidder(self) -> int:
        return self.dealer if self.hand_size == 9 else (self.dealer + 1) % 4

    @property
    def last_bidder(self) -> int:
        return (self.first_bidder - 1) % 4

    @property
    def team_scores(self) -> tuple[int, int]:
        return (
            self.players[0].score + self.players[2].score,
            self.players[1].score + self.players[3].score,
        )

    def start_hand(self) -> None:
        deck = make_deck()
        self.rng.shuffle(deck)
        for player in self.players:
            player.hand.clear()
            player.bid = None
            player.tricks = 0

        last_dealt: Card | None = None
        first = (self.dealer + 1) % 4
        for _ in range(self.hand_size):
            for offset in range(4):
                player_index = (first + offset) % 4
                last_dealt = deck.pop()
                self.players[player_index].hand.append(last_dealt)

        self.trump_indicator_in_play = False
        if self.hand_size == 9:
            self.trump_indicator = None
            self.trump = None
        else:
            self.trump_indicator = deck.pop()
            self.trump = self.trump_indicator.suit
        self.trick.clear()
        self.completed_tricks.clear()
        self.play_history.clear()
        self.void_suits = [set() for _ in range(4)]
        self.phase = "trump_selection" if self.hand_size == 9 else "bidding"
        self.current_player = self.dealer if self.hand_size == 9 else first
        self.message = (
            f"{self.players[self.dealer].name} chooses trump."
            if self.hand_size == 9
            else f"{self.players[first].name} bids first."
        )
        self.players[0].hand.sort(key=self._card_sort_key)
        if self.auto_advance_ai:
            self._run_ai_setup()
        elif self.current_player == 0:
            self.message = (
                "Choose a trump suit or no trump."
                if self.phase == "trump_selection"
                else "Choose how many tricks you expect to win."
            )

    def legal_human_trumps(self) -> list[Suit | None]:
        if self.phase != "trump_selection" or self.current_player != 0:
            return []
        return [None, *Suit]

    def declare_human_trump(self, trump: Suit | None) -> None:
        if trump not in self.legal_human_trumps():
            return
        self._declare_trump(0, trump)
        if self.auto_advance_ai:
            self._run_ai_bidding()

    def legal_human_bids(self) -> list[int]:
        if self.phase != "bidding" or self.current_player != 0:
            return []
        choices = list(range(self.hand_size + 1))
        if self.current_player == self.last_bidder:
            forbidden = self.hand_size - sum(player.bid or 0 for player in self.players if player.bid is not None)
            if forbidden in choices:
                choices.remove(forbidden)
        return choices

    def place_human_bid(self, bid: int) -> None:
        if bid not in self.legal_human_bids():
            return
        self._place_bid(0, bid)
        if self.auto_advance_ai:
            self._run_ai_bidding()

    def legal_human_cards(self) -> set[Card]:
        if self.phase != "playing" or self.current_player != 0:
            return set()
        return legal_cards(self.players[0].hand, self.trick, self.trump)

    def play_human_card(
        self,
        card: Card,
        joker_high: bool | None = None,
        declared_suit: Suit | None = None,
    ) -> None:
        if card not in self.legal_human_cards():
            return
        if card.is_joker and joker_high is None:
            return
        if card.is_joker and not self.trick and declared_suit is None:
            return
        self._play(PlayedCard(0, card, joker_high, declared_suit))
        if self.auto_advance_ai:
            self._run_ai_playing()

    def step_ai(self) -> bool:
        if self.current_player == 0:
            return False
        if self.phase == "trump_selection":
            player_index = self.current_player
            trump = self._choose_ai_trump(player_index)
            self._declare_trump(player_index, trump)
            self.message = (
                f"{self.players[player_index].name} declares no trump."
                if trump is None
                else f"{self.players[player_index].name} declares {trump.symbol} trump."
            )
            return True
        if self.phase == "bidding":
            from joker_app.ai import choose_game_bid

            choices = list(range(self.hand_size + 1))
            if self.current_player == self.last_bidder:
                forbidden = self.hand_size - sum(
                    player.bid or 0 for player in self.players if player.bid is not None
                )
                if forbidden in choices:
                    choices.remove(forbidden)
            player_index = self.current_player
            bid = choose_game_bid(self, player_index, choices, self.difficulty)
            self._place_bid(player_index, bid)
            self.message = f"{self.players[player_index].name} bids {bid}."
            return True
        if self.phase == "playing":
            from joker_app.ai import choose_game_play

            player_index = self.current_player
            play = choose_game_play(self, player_index, self.difficulty)
            self._play(play)
            if self.phase == "playing":
                self.message = f"{self.players[player_index].name} played {play.label}."
            return True
        return False

    def resolve_trick(self) -> None:
        if self.phase == "trick_pause":
            self._finish_trick()

    def advance_hand(self) -> None:
        if self.phase != "complete":
            return
        if self.hand_number == self.total_hands:
            self.phase = "game_over"
            winners = self._winner_names()
            self.message = f"Game over. Winner: {winners}."
            return
        self.hand_index += 1
        self.dealer = (self.dealer + 1) % 4
        self.start_hand()

    def _place_bid(self, player_index: int, bid: int) -> None:
        self.players[player_index].bid = bid
        if all(player.bid is not None for player in self.players):
            self.phase = "playing"
            self.current_player = self.first_bidder
            self.message = f"{self.players[self.current_player].name} leads."
        else:
            self.current_player = (player_index + 1) % 4

    def _declare_trump(self, player_index: int, trump: Suit | None) -> None:
        if player_index != self.dealer:
            return
        self.trump = trump
        self.phase = "bidding"
        self.current_player = self.first_bidder
        self.message = f"{self.players[self.current_player].name} bids first."

    def _run_ai_setup(self) -> None:
        if self.phase == "trump_selection":
            if self.current_player == 0:
                self.message = "Choose a trump suit or no trump."
                return
            self._declare_trump(self.current_player, self._choose_ai_trump(self.current_player))
        if self.phase == "bidding":
            self._run_ai_bidding()

    def _choose_ai_trump(self, player_index: int) -> Suit | None:
        threatens_perfect_set = any(
            index != player_index
            and player.set_scores
            and all(score >= 0 for score in player.set_scores)
            for index, player in enumerate(self.players)
        )
        should_break_bias = self.round_in_set >= 3 and threatens_perfect_set
        if self.config.trumpless_bias and not should_break_bias:
            return None

        hand = self.players[player_index].hand
        return max(
            Suit,
            key=lambda suit: (
                sum(card.suit == suit for card in hand),
                sum((card.rank or 0) for card in hand if card.suit == suit),
            ),
        )

    def _run_ai_bidding(self) -> None:
        from joker_app.ai import choose_game_bid

        while self.phase == "bidding" and self.current_player != 0:
            choices = list(range(self.hand_size + 1))
            if self.current_player == self.last_bidder:
                forbidden = self.hand_size - sum(player.bid or 0 for player in self.players if player.bid is not None)
                if forbidden in choices:
                    choices.remove(forbidden)
            bid = choose_game_bid(self, self.current_player, choices, self.difficulty)
            self._place_bid(self.current_player, bid)
        if self.phase == "playing":
            self._run_ai_playing()
        elif self.phase == "bidding" and self.current_player == 0:
            self.message = "Choose how many tricks you expect to win."

    def _play(self, play: PlayedCard) -> None:
        self._record_public_inference(play)
        self.players[play.player].hand.remove(play.card)
        self.trick.append(play)
        self.play_history.append(play)
        if len(self.trick) == 4:
            if self.auto_advance_ai:
                self._finish_trick()
            else:
                winner = trick_winner(self.trick, self.trump)
                self.phase = "trick_pause"
                self.current_player = winner
                self.message = f"{self.players[winner].name} wins this trick."
        else:
            self.current_player = (play.player + 1) % 4

    def _run_ai_playing(self) -> None:
        from joker_app.ai import choose_game_play

        while self.phase == "playing" and self.current_player != 0:
            play = choose_game_play(self, self.current_player, self.difficulty)
            self._play(play)
        if self.phase == "playing" and self.current_player == 0:
            self.message = "Your lead." if not self.trick else "Your turn."

    def _finish_trick(self) -> None:
        winner = trick_winner(self.trick, self.trump)
        self.players[winner].tricks += 1
        self.completed_tricks.append(self.trick.copy())
        self.trick.clear()
        self.current_player = winner
        self.phase = "playing"
        self.message = f"{self.players[winner].name} won the trick."
        if all(not player.hand for player in self.players):
            self._finish_hand()

    def _finish_hand(self) -> None:
        scores_before = [player.score for player in self.players]
        for index, player in enumerate(self.players):
            score = hand_score(
                player.bid or 0,
                player.tricks,
                self.hand_size,
                self.config.xisti_penalty,
            )
            player.score += score
            player.set_scores.append(score if player.bid == player.tricks else -1)

        if self.hand_number in self.config.set_end_hands:
            for player in self.players:
                if (
                    self.config.perfect_set_bonus
                    and player.set_scores
                    and all(score >= 0 for score in player.set_scores)
                ):
                    player.score += max(player.set_scores)
                player.set_scores.clear()

        self.last_hand_scores = [
            player.score - scores_before[index] for index, player in enumerate(self.players)
        ]
        self.score_history.append(self.last_hand_scores.copy())
        self.cumulative_history.append([player.score for player in self.players])
        self.hand_history.append(
            HandRecord(
                hand_number=self.hand_number,
                set_number=self.set_number,
                hand_size=self.hand_size,
                dealer=self.dealer,
                trump=self.trump,
                bids=tuple(player.bid or 0 for player in self.players),
                tricks=tuple(player.tricks for player in self.players),
                scores=tuple(self.last_hand_scores),
                cumulative=tuple(player.score for player in self.players),
            )
        )
        self.phase = "complete"
        self.message = f"Hand {self.hand_number} complete. Scores updated."

    def _winner_names(self) -> str:
        if self.config.pairs:
            team_a, team_b = self.team_scores
            if team_a == team_b:
                return "Team Gold and Team Blue"
            return "Team Gold" if team_a > team_b else "Team Blue"
        best = max(player.score for player in self.players)
        return ", ".join(player.name for player in self.players if player.score == best)

    def _record_public_inference(self, play: PlayedCard) -> None:
        if not self.trick or play.card.is_joker:
            return
        suit = led_suit(self.trick)
        if play.card.suit == suit:
            return
        if suit is not None:
            self.void_suits[play.player].add(suit)
        joker_named_trump = self.trick[0].card.is_joker and suit == self.trump
        if self.trump and play.card.suit != self.trump and not joker_named_trump:
            self.void_suits[play.player].add(self.trump)

    @staticmethod
    def _card_sort_key(card: Card) -> tuple[int, int]:
        if card.is_joker:
            return (10, card.joker_number or 0)
        return (list(Suit).index(card.suit), card.rank or 0)
