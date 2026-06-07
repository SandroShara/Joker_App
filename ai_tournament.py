from __future__ import annotations

import argparse
import statistics
import time

from joker_app.ai import choose_game_bid, choose_game_play
from joker_app.engine import Game, GameConfig, Suit


def validate_completed_hand(game: Game) -> None:
    record = game.hand_history[-1]
    if sum(record.tricks) != record.hand_size:
        raise RuntimeError(f"Hand {record.hand_number}: tricks do not sum to hand size")
    if len(record.bids) != 4 or len(record.scores) != 4 or len(record.cumulative) != 4:
        raise RuntimeError(f"Hand {record.hand_number}: incomplete history record")
    if any(bid < 0 or bid > record.hand_size for bid in record.bids):
        raise RuntimeError(f"Hand {record.hand_number}: invalid bid")


def run_match(
    seed: int,
    opponent_difficulty: str,
    player_difficulty: str,
    mode: str,
    pairs: bool,
) -> tuple[int, float, tuple[int, ...], int]:
    config = GameConfig(mode=mode, pairs=pairs)
    game = Game(seed=seed, difficulty=opponent_difficulty, config=config)
    start = time.perf_counter()
    actions = 0
    while game.phase != "game_over":
        if game.phase == "trump_selection":
            game.declare_human_trump(None)
        elif game.phase == "bidding":
            bids = game.legal_human_bids()
            game.place_human_bid(choose_game_bid(game, 0, bids, player_difficulty))
        elif game.phase == "playing":
            play = choose_game_play(game, 0, player_difficulty)
            game.play_human_card(play.card, play.joker_high, play.declared_suit)
        elif game.phase == "complete":
            validate_completed_hand(game)
            game.advance_hand()
        actions += 1
        if actions > 1_000:
            raise RuntimeError("Match did not finish")
    if len(game.hand_history) != game.total_hands:
        raise RuntimeError("Match history does not contain every hand")
    scores = tuple(player.score for player in game.players)
    if pairs:
        team_a, team_b = game.team_scores
        won = int(team_a >= team_b)
    else:
        best = max(player.score for player in game.players)
        won = int(game.players[0].score == best)
    return won, time.perf_counter() - start, scores, actions


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--opponents", choices=("easy", "normal", "hard", "expert"), default="easy")
    parser.add_argument("--player", choices=("easy", "normal", "hard", "expert"), default="normal")
    parser.add_argument("--mode", choices=("standard", "only_nines"), default="standard")
    parser.add_argument("--pairs", action="store_true")
    parser.add_argument("--matches", type=int, default=10)
    parser.add_argument("--seed", type=int, default=2000)
    args = parser.parse_args()

    results = [
        run_match(args.seed + index, args.opponents, args.player, args.mode, args.pairs)
        for index in range(args.matches)
    ]
    wins = sum(result[0] for result in results)
    seconds = [result[1] for result in results]
    actions = [result[3] for result in results]
    spreads = [max(result[2]) - min(result[2]) for result in results]
    print(
        f"player={args.player} opponents={args.opponents} mode={args.mode} pairs={args.pairs} "
        f"matches={args.matches} wins={wins} win_rate={wins / args.matches:.3f}"
    )
    print(f"mean_match_seconds={statistics.mean(seconds):.3f}")
    print(f"mean_actions={statistics.mean(actions):.1f} mean_score_spread={statistics.mean(spreads):.1f}")
    for index, result in enumerate(results):
        print(f"match={index + 1} scores={result[2]} actions={result[3]} seconds={result[1]:.3f}")
