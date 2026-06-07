from __future__ import annotations

import argparse
import statistics
import time

from joker_app.ai import choose_bid, choose_game_play
from joker_app.engine import Game, Suit


def benchmark(difficulty: str, decisions: int, seed: int) -> None:
    durations: list[float] = []
    legal = 0

    for offset in range(decisions):
        game = Game(seed=seed + offset, difficulty="easy")
        game.hand_index = 7
        game.start_hand()
        for index, player_state in enumerate(game.players):
            player_state.bid = choose_bid(player_state.hand, game.trump, list(range(game.hand_size + 1)))
        game.phase = "playing"
        player = (game.dealer + 1) % 4
        game.current_player = player
        start = time.perf_counter()
        play = choose_game_play(game, player, difficulty)
        durations.append((time.perf_counter() - start) * 1_000)
        if play.card in game.players[player].hand:
            legal += 1

    if not durations:
        print("No AI decisions were benchmarked.")
        return
    ordered = sorted(durations)
    p95 = ordered[min(len(ordered) - 1, int(len(ordered) * 0.95))]
    print(f"difficulty={difficulty} decisions={len(durations)} legal={legal}")
    print(f"mean_ms={statistics.mean(durations):.2f} p95_ms={p95:.2f} max_ms={max(durations):.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--difficulty", choices=("easy", "normal", "hard", "expert"), default="normal")
    parser.add_argument("--decisions", type=int, default=30)
    parser.add_argument("--seed", type=int, default=1000)
    args = parser.parse_args()
    benchmark(args.difficulty, args.decisions, args.seed)
