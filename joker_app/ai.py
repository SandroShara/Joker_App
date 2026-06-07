from __future__ import annotations

from dataclasses import dataclass
import random
import time
from typing import TYPE_CHECKING

from joker_app.engine import (
    Card,
    PlayedCard,
    Player,
    Suit,
    hand_score,
    legal_actions,
    legal_cards,
    led_suit,
    make_deck,
    trick_winner,
)

if TYPE_CHECKING:
    from joker_app.engine import Game


@dataclass(frozen=True)
class Difficulty:
    name: str
    play_samples: int
    bid_samples: int
    time_budget_ms: int
    bid_weighting: bool
    randomness: float


@dataclass(frozen=True)
class PublicObservation:
    observer: int
    own_hand: tuple[Card, ...]
    hand_counts: tuple[int, ...]
    bids: tuple[int | None, ...]
    tricks: tuple[int, ...]
    current_trick: tuple[PlayedCard, ...]
    play_history: tuple[PlayedCard, ...]
    void_suits: tuple[frozenset[Suit], ...]
    trump: Suit | None
    trump_indicator: Card | None
    trump_indicator_in_play: bool
    dealer: int
    hand_size: int
    xisti_penalty: int
    pairs: bool

    @classmethod
    def from_game(cls, game: Game, observer: int) -> PublicObservation:
        return cls(
            observer=observer,
            own_hand=tuple(game.players[observer].hand),
            hand_counts=tuple(len(player.hand) for player in game.players),
            bids=tuple(player.bid for player in game.players),
            tricks=tuple(player.tricks for player in game.players),
            current_trick=tuple(game.trick),
            play_history=tuple(game.play_history),
            void_suits=tuple(frozenset(suits) for suits in game.void_suits),
            trump=game.trump,
            trump_indicator=game.trump_indicator,
            trump_indicator_in_play=game.trump_indicator_in_play,
            dealer=game.dealer,
            hand_size=game.hand_size,
            xisti_penalty=game.config.xisti_penalty,
            pairs=game.config.pairs,
        )


DIFFICULTIES = {
    "easy": Difficulty("easy", 0, 0, 0, False, 0.30),
    "normal": Difficulty("normal", 12, 6, 90, False, 0.05),
    "hard": Difficulty("hard", 36, 14, 280, True, 0.0),
    "expert": Difficulty("expert", 96, 30, 850, True, 0.0),
}


@dataclass
class SimulationState:
    hands: list[list[Card]]
    bids: list[int]
    tricks: list[int]
    trick: list[PlayedCard]
    current_player: int
    trump: Suit | None
    hand_size: int
    xisti_penalty: int = 0
    pairs: bool = False

    def clone(self) -> SimulationState:
        return SimulationState(
            [hand.copy() for hand in self.hands],
            self.bids.copy(),
            self.tricks.copy(),
            self.trick.copy(),
            self.current_player,
            self.trump,
            self.hand_size,
            self.xisti_penalty,
            self.pairs,
        )

    def apply(self, play: PlayedCard) -> None:
        self.hands[play.player].remove(play.card)
        self.trick.append(play)
        if len(self.trick) == 4:
            winner = trick_winner(self.trick, self.trump)
            self.tricks[winner] += 1
            self.trick.clear()
            self.current_player = winner
        else:
            self.current_player = (play.player + 1) % 4

    @property
    def complete(self) -> bool:
        return all(not hand for hand in self.hands)


def choose_bid(hand: list[Card], trump: Suit | None, legal_bids: list[int]) -> int:
    expected = 0.0
    for card in hand:
        if card.is_joker:
            expected += 0.85
        elif card.rank == 14:
            expected += 0.7
        elif card.rank == 13:
            expected += 0.35
        elif card.rank == 12:
            expected += 0.12

        if trump and card.suit == trump:
            expected += 0.18
            if card.rank and card.rank >= 12:
                expected += 0.18

    target = round(expected)
    return min(legal_bids, key=lambda bid: (abs(bid - target), bid))


def choose_play(
    player_index: int,
    player: Player,
    legal: set[Card],
    trick: list[PlayedCard],
    trump: Suit | None,
    rng: random.Random,
) -> PlayedCard:
    actions = legal_actions(player_index, list(legal), trick, trump)
    return choose_heuristic_action(player_index, player.bid or 0, player.tricks, actions, trick, trump, rng)


def choose_game_bid(game: Game, player_index: int, legal_bids: list[int], difficulty_name: str) -> int:
    difficulty = DIFFICULTIES.get(difficulty_name, DIFFICULTIES["normal"])
    baseline = choose_bid(game.players[player_index].hand, game.trump, legal_bids)
    if difficulty.bid_samples == 0 or len(legal_bids) == 1:
        return baseline

    observation = PublicObservation.from_game(game, player_index)
    deals = sample_observation_deals(observation, game.rng, difficulty.bid_samples, difficulty.bid_weighting)
    if not deals:
        return baseline

    values = {bid: 0.0 for bid in legal_bids}
    for deal in deals:
        bids = [
            player.bid if player.bid is not None else choose_bid(deal[index], game.trump, list(range(game.hand_size + 1)))
            for index, player in enumerate(game.players)
        ]
        for bid in legal_bids:
            trial_bids = bids.copy()
            trial_bids[player_index] = bid
            state = SimulationState(
                [hand.copy() for hand in deal],
                trial_bids,
                [0, 0, 0, 0],
                [],
                game.first_bidder,
                game.trump,
                game.hand_size,
                game.config.xisti_penalty,
                game.config.pairs,
            )
            rollout(state, game.rng)
            values[bid] += utility(state, player_index)
    return max(legal_bids, key=lambda bid: (values[bid], -abs(bid - baseline)))


def choose_game_play(game: Game, player_index: int, difficulty_name: str) -> PlayedCard:
    difficulty = DIFFICULTIES.get(difficulty_name, DIFFICULTIES["normal"])
    actions = legal_actions(player_index, game.players[player_index].hand, game.trick, game.trump)
    if len(actions) == 1:
        return actions[0]

    baseline = choose_heuristic_action(
        player_index,
        game.players[player_index].bid or 0,
        game.players[player_index].tricks,
        actions,
        game.trick,
        game.trump,
        game.rng,
    )
    if difficulty.play_samples == 0:
        if difficulty.randomness and game.rng.random() < difficulty.randomness:
            return game.rng.choice(actions)
        return baseline

    start = time.perf_counter()
    deadline = start + difficulty.time_budget_ms / 1000
    values = {action: 0.0 for action in actions}
    visits = {action: 0 for action in actions}
    samples = 0
    observation = PublicObservation.from_game(game, player_index)

    while samples < difficulty.play_samples and time.perf_counter() < deadline:
        deals = sample_observation_deals(observation, game.rng, 1, difficulty.bid_weighting)
        if not deals:
            break
        deal = deals[0]
        for action in actions:
            if time.perf_counter() >= deadline:
                break
            state = SimulationState(
                [hand.copy() for hand in deal],
                [player.bid or 0 for player in game.players],
                [player.tricks for player in game.players],
                game.trick.copy(),
                player_index,
                game.trump,
                game.hand_size,
                game.config.xisti_penalty,
                game.config.pairs,
            )
            state.apply(action)
            rollout(state, game.rng)
            values[action] += utility(state, player_index)
            visits[action] += 1
        samples += 1

    evaluated = [action for action in actions if visits[action]]
    if not evaluated:
        return baseline
    best = max(evaluated, key=lambda action: values[action] / visits[action])
    if difficulty.randomness and game.rng.random() < difficulty.randomness:
        return game.rng.choice(evaluated)
    return best


def sample_hidden_deals(
    game: Game,
    observer: int,
    count: int,
    bid_weighting: bool = False,
) -> list[list[list[Card]]]:
    observation = PublicObservation.from_game(game, observer)
    return sample_observation_deals(observation, game.rng, count, bid_weighting)


def sample_observation_deals(
    observation: PublicObservation,
    rng: random.Random,
    count: int,
    bid_weighting: bool = False,
) -> list[list[list[Card]]]:
    known_cards = set(observation.own_hand)
    known_cards.update(play.card for play in observation.play_history)
    fixed: dict[int, list[Card]] = {index: [] for index in range(4)}

    if observation.trump_indicator is not None:
        known_cards.add(observation.trump_indicator)
        indicator_played = any(
            play.card == observation.trump_indicator for play in observation.play_history
        )
        if (
            observation.trump_indicator_in_play
            and not indicator_played
            and observation.observer != observation.dealer
        ):
            fixed[observation.dealer].append(observation.trump_indicator)

    unknown = [card for card in make_deck() if card not in known_cards]
    results: list[list[list[Card]]] = []
    attempts = 0
    max_attempts = max(100, count * 30)

    while len(results) < count and attempts < max_attempts:
        attempts += 1
        pool = unknown.copy()
        rng.shuffle(pool)
        hands: list[list[Card]] = [[] for _ in range(4)]
        hands[observation.observer] = list(observation.own_hand)
        valid = True

        for player_index in range(4):
            if player_index == observation.observer:
                continue
            hands[player_index].extend(fixed[player_index])
            needed = observation.hand_counts[player_index] - len(hands[player_index])
            if needed < 0:
                valid = False
                break
            allowed = [
                card for card in pool
                if card.is_joker or card.suit not in observation.void_suits[player_index]
            ]
            if len(allowed) < needed:
                valid = False
                break
            if bid_weighting and observation.bids[player_index] is not None:
                chosen = _weighted_hand_sample(
                    allowed, needed, observation.bids[player_index] or 0, observation.trump, rng
                )
            else:
                chosen = rng.sample(allowed, needed)
            hands[player_index].extend(chosen)
            for card in chosen:
                pool.remove(card)

        if valid:
            results.append(hands)
    return results


def rollout(state: SimulationState, rng: random.Random) -> None:
    while not state.complete:
        player = state.current_player
        actions = legal_actions(player, state.hands[player], state.trick, state.trump)
        action = choose_heuristic_action(
            player,
            state.bids[player],
            state.tricks[player],
            actions,
            state.trick,
            state.trump,
            rng,
        )
        state.apply(action)


def utility(state: SimulationState, player_index: int) -> float:
    scores = [
        hand_score(
            state.bids[index],
            state.tricks[index],
            state.hand_size,
            state.xisti_penalty,
        )
        for index in range(4)
    ]
    if state.pairs:
        partner = (player_index + 2) % 4
        opponents = [index for index in range(4) if index not in (player_index, partner)]
        return scores[player_index] + scores[partner] - sum(scores[index] for index in opponents)
    opponents = sum(score for index, score in enumerate(scores) if index != player_index) / 3
    return scores[player_index] - opponents


def choose_heuristic_action(
    player_index: int,
    bid: int,
    tricks: int,
    actions: list[PlayedCard],
    trick: list[PlayedCard],
    trump: Suit | None,
    rng: random.Random,
) -> PlayedCard:
    wants_to_win = tricks < bid
    shuffled = actions.copy()
    rng.shuffle(shuffled)
    chooser = max if wants_to_win else min
    return chooser(shuffled, key=lambda action: _action_strength(action, trick, trump))


def _action_strength(action: PlayedCard, trick: list[PlayedCard], trump: Suit | None) -> int:
    if action.card.is_joker:
        return 1_000 if action.joker_high else -100
    strength = action.card.rank or 0
    if action.card.suit == trump:
        strength += 100
    elif action.card.suit == led_suit(trick):
        strength += 30
    return strength


def _weighted_hand_sample(
    allowed: list[Card],
    needed: int,
    bid: int,
    trump: Suit | None,
    rng: random.Random,
) -> list[Card]:
    # Try a few candidate hands and keep the one whose heuristic bid most
    # closely resembles the observed bid.
    candidates = [rng.sample(allowed, needed) for _ in range(min(5, max(1, len(allowed))))]
    return min(candidates, key=lambda hand: abs(choose_bid(hand, trump, list(range(needed + 1))) - bid))
