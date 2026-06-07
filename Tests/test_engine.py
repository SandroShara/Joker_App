import unittest

from joker_app.ai import PublicObservation, choose_bid, choose_game_play, choose_play, sample_hidden_deals
from joker_app.engine import (
    MATCH_SCHEDULE,
    Card,
    Game,
    GameConfig,
    PlayedCard,
    Suit,
    hand_score,
    legal_cards,
    legal_actions,
    make_deck,
    trick_winner,
)


class EngineTests(unittest.TestCase):
    def test_baseline_deck(self) -> None:
        deck = make_deck()
        self.assertEqual(len(deck), 36)
        self.assertEqual(len(set(deck)), 36)
        self.assertEqual(sum(card.is_joker for card in deck), 2)
        self.assertNotIn(Card(Suit.CLUBS, 6), deck)
        self.assertNotIn(Card(Suit.SPADES, 6), deck)

    def test_match_schedule(self) -> None:
        self.assertEqual(len(MATCH_SCHEDULE), 24)
        self.assertEqual(MATCH_SCHEDULE[:8], list(range(1, 9)))
        self.assertEqual(MATCH_SCHEDULE[8:12], [9] * 4)
        self.assertEqual(MATCH_SCHEDULE[12:20], list(range(8, 0, -1)))
        self.assertEqual(MATCH_SCHEDULE[20:], [9] * 4)

    def test_only_nines_mode_has_four_sets_of_four_hands(self) -> None:
        game = Game(seed=8, config=GameConfig(mode="only_nines"))
        self.assertEqual(game.total_hands, 16)
        self.assertEqual(game.config.schedule, [9] * 16)
        self.assertEqual(game.config.set_end_hands, {4, 8, 12, 16})
        game.hand_index = 12
        self.assertEqual(game.set_number, 4)

    def test_pairs_mode_combines_opposite_seat_scores(self) -> None:
        game = Game(seed=8, config=GameConfig(pairs=True))
        game.players[0].score = 100
        game.players[1].score = 80
        game.players[2].score = 60
        game.players[3].score = 40
        self.assertEqual(game.team_scores, (160, 120))
        self.assertEqual(game._winner_names(), "Team Gold")

    def test_completed_hand_records_bids_tricks_and_scores(self) -> None:
        game = Game(seed=8)
        for index, player in enumerate(game.players):
            player.bid = index
            player.tricks = index
        game._finish_hand()
        record = game.hand_history[-1]
        self.assertEqual(record.bids, (0, 1, 2, 3))
        self.assertEqual(record.tricks, (0, 1, 2, 3))
        self.assertEqual(record.scores, tuple(game.last_hand_scores))

    def test_trump_indicator_is_out_of_play_before_nine_card_hands(self) -> None:
        game = Game(seed=8)
        dealt = {card for player in game.players for card in player.hand}
        self.assertIsNotNone(game.trump_indicator)
        self.assertNotIn(game.trump_indicator, dealt)
        self.assertFalse(game.trump_indicator_in_play)

    def test_nine_card_hand_has_dealer_declaration_and_no_exposed_card(self) -> None:
        game = Game(seed=8)
        game.hand_index = 8
        game.start_hand()
        self.assertIsNone(game.trump_indicator)
        self.assertFalse(game.trump_indicator_in_play)
        self.assertEqual(game.phase, "trump_selection")
        self.assertEqual(game.current_player, game.dealer)
        game.declare_human_trump(Suit.HEARTS)
        self.assertEqual(game.trump, Suit.HEARTS)
        self.assertEqual(game.phase, "bidding")
        self.assertEqual(game.current_player, game.dealer)

    def test_nine_card_declarer_bids_first_and_previous_player_bids_last(self) -> None:
        game = Game(seed=8, auto_advance_ai=False)
        game.hand_index = 8
        game.dealer = 1
        game.start_hand()
        game.step_ai()
        self.assertEqual(game.current_player, 1)
        self.assertEqual(game.first_bidder, 1)
        self.assertEqual(game.last_bidder, 0)
        game._place_bid(1, 0)
        game._place_bid(2, 0)
        game._place_bid(3, 0)
        self.assertEqual(game.current_player, 0)
        self.assertNotIn(9, game.legal_human_bids())
        game._place_bid(0, 1)
        self.assertEqual(game.phase, "playing")
        self.assertEqual(game.current_player, game.first_bidder)

    def test_first_bidder_leads_shorter_hand(self) -> None:
        game = Game(seed=8, auto_advance_ai=False)
        self.assertEqual(game.first_bidder, 1)
        game._place_bid(1, 0)
        game._place_bid(2, 0)
        game._place_bid(3, 0)
        game._place_bid(0, 1)
        self.assertEqual(game.phase, "playing")
        self.assertEqual(game.current_player, game.first_bidder)

    def test_trumpless_bias_prefers_no_trump_in_first_two_set_rounds(self) -> None:
        game = Game(seed=8, config=GameConfig(mode="only_nines", trumpless_bias=True))
        game.hand_index = 1
        game.start_hand()
        self.assertEqual(game.round_in_set, 2)
        self.assertIsNone(game._choose_ai_trump(1))

    def test_trumpless_bias_can_choose_trump_late_to_stop_perfect_set(self) -> None:
        game = Game(seed=8, config=GameConfig(mode="only_nines", trumpless_bias=True))
        game.hand_index = 2
        game.start_hand()
        game.players[0].set_scores = [100, 100]
        self.assertEqual(game.round_in_set, 3)
        self.assertIsInstance(game._choose_ai_trump(1), Suit)

    def test_disabled_trumpless_bias_allows_early_trump(self) -> None:
        game = Game(seed=8, config=GameConfig(mode="only_nines", trumpless_bias=False))
        self.assertIsInstance(game._choose_ai_trump(1), Suit)

    def test_must_follow_suit(self) -> None:
        joker = Card(joker_number=1)
        heart = Card(Suit.HEARTS, 14)
        hand = [heart, Card(Suit.CLUBS, 7), joker]
        trick = [PlayedCard(1, Card(Suit.HEARTS, 7))]
        self.assertEqual(legal_cards(hand, trick, Suit.SPADES), {heart, joker})

    def test_joker_lead_generates_high_low_actions_for_each_suit(self) -> None:
        actions = legal_actions(0, [Card(joker_number=1)], [], Suit.HEARTS)
        self.assertEqual(len(actions), 8)
        self.assertEqual({action.declared_suit for action in actions}, set(Suit))

    def test_must_play_highest_named_suit_after_high_joker_lead(self) -> None:
        joker = Card(joker_number=2)
        high_heart = Card(Suit.HEARTS, 14)
        hand = [Card(Suit.HEARTS, 7), high_heart, Card(Suit.SPADES, 14), joker]
        trick = [PlayedCard(1, Card(joker_number=1), True, Suit.HEARTS)]
        self.assertEqual(legal_cards(hand, trick, Suit.SPADES), {high_heart, joker})

    def test_must_trump_when_void(self) -> None:
        trump = Card(Suit.SPADES, 7)
        hand = [trump, Card(Suit.CLUBS, 14)]
        trick = [PlayedCard(1, Card(Suit.HEARTS, 7))]
        self.assertEqual(legal_cards(hand, trick, Suit.SPADES), {trump})

    def test_trump_wins_ordinary_trick(self) -> None:
        trick = [
            PlayedCard(0, Card(Suit.CLUBS, 14)),
            PlayedCard(1, Card(Suit.CLUBS, 13)),
            PlayedCard(2, Card(Suit.HEARTS, 7)),
            PlayedCard(3, Card(Suit.CLUBS, 12)),
        ]
        self.assertEqual(trick_winner(trick, Suit.HEARTS), 2)

    def test_high_joker_wins_after_ordinary_lead(self) -> None:
        trick = [
            PlayedCard(0, Card(Suit.CLUBS, 14)),
            PlayedCard(1, Card(joker_number=1), True),
            PlayedCard(2, Card(Suit.CLUBS, 13)),
            PlayedCard(3, Card(Suit.CLUBS, 12)),
        ]
        self.assertEqual(trick_winner(trick, Suit.HEARTS), 1)

    def test_forced_trump_beats_high_joker_lead(self) -> None:
        trick = [
            PlayedCard(0, Card(joker_number=1), True, Suit.CLUBS),
            PlayedCard(1, Card(Suit.CLUBS, 14)),
            PlayedCard(2, Card(Suit.HEARTS, 7)),
            PlayedCard(3, Card(Suit.CLUBS, 13)),
        ]
        self.assertEqual(trick_winner(trick, Suit.HEARTS), 2)

    def test_high_joker_lead_wins_named_suit_in_no_trump_hand(self) -> None:
        trick = [
            PlayedCard(0, Card(joker_number=1), True, Suit.CLUBS),
            PlayedCard(1, Card(Suit.CLUBS, 14)),
            PlayedCard(2, Card(Suit.CLUBS, 13)),
            PlayedCard(3, Card(Suit.CLUBS, 12)),
        ]
        self.assertEqual(trick_winner(trick, None), 0)

    def test_later_high_joker_wins(self) -> None:
        trick = [
            PlayedCard(0, Card(joker_number=1), True, Suit.CLUBS),
            PlayedCard(1, Card(Suit.HEARTS, 7)),
            PlayedCard(2, Card(joker_number=2), True),
            PlayedCard(3, Card(Suit.CLUBS, 13)),
        ]
        self.assertEqual(trick_winner(trick, Suit.HEARTS), 2)

    def test_low_joker_wins_by_default(self) -> None:
        trick = [
            PlayedCard(0, Card(joker_number=1), False, Suit.CLUBS),
            PlayedCard(1, Card(Suit.HEARTS, 7)),
            PlayedCard(2, Card(Suit.SPADES, 14)),
            PlayedCard(3, Card(Suit.DIAMONDS, 13)),
        ]
        self.assertEqual(trick_winner(trick, None), 0)

    def test_low_jokers_are_not_trumps_in_no_trump_hand(self) -> None:
        trick = [
            PlayedCard(0, Card(Suit.CLUBS, 14)),
            PlayedCard(1, Card(joker_number=1), False),
            PlayedCard(2, Card(Suit.CLUBS, 13)),
            PlayedCard(3, Card(joker_number=2), False),
        ]
        self.assertEqual(trick_winner(trick, None), 0)

    def test_scoring(self) -> None:
        self.assertEqual(hand_score(0, 0, 3), 50)
        self.assertEqual(hand_score(2, 2, 3), 150)
        self.assertEqual(hand_score(3, 3, 3), 300)
        self.assertEqual(hand_score(2, 1, 3), 10)
        self.assertEqual(hand_score(2, 0, 3, xisti_penalty=200), -200)
        self.assertEqual(hand_score(0, 0, 3, xisti_penalty=200), 50)

    def test_configured_xisti_is_applied_to_hand_score(self) -> None:
        game = Game(seed=9, difficulty="easy", config=GameConfig(xisti_penalty=350))
        for player in game.players:
            player.bid = 1
            player.tricks = 0
        game._finish_hand()
        self.assertEqual(game.last_hand_scores, [-350] * 4)
        self.assertEqual(game.score_history[-1], [-350] * 4)

    def test_dealer_forbidden_bid(self) -> None:
        game = Game(seed=3)
        game.dealer = 0
        game.hand_index = 2
        for player, bid in zip(game.players, [None, 0, 1, 0]):
            player.bid = bid
        game.phase = "bidding"
        game.current_player = 0
        self.assertNotIn(2, game.legal_human_bids())

    def test_heuristic_bid_is_legal(self) -> None:
        hand = [Card(joker_number=1), Card(Suit.HEARTS, 14), Card(Suit.CLUBS, 7)]
        self.assertIn(choose_bid(hand, Suit.HEARTS, [0, 1, 3]), [0, 1, 3])

    def test_heuristic_ai_returns_legal_play(self) -> None:
        game = Game(seed=11)
        player = game.players[1]
        player.hand = [Card(Suit.HEARTS, 14), Card(Suit.CLUBS, 7), Card(joker_number=1)]
        player.bid = 1
        legal = {Card(Suit.HEARTS, 14), Card(joker_number=1)}
        play = choose_play(1, player, legal, [PlayedCard(0, Card(Suit.HEARTS, 7))], Suit.SPADES, game.rng)
        self.assertIn(play.card, legal)

    def test_public_inference_records_void_suits(self) -> None:
        game = Game(seed=11, difficulty="easy")
        game.trick = [PlayedCard(0, Card(Suit.HEARTS, 7))]
        game.trump = Suit.SPADES
        game._record_public_inference(PlayedCard(1, Card(Suit.CLUBS, 8)))
        self.assertEqual(game.void_suits[1], {Suit.HEARTS, Suit.SPADES})

    def test_hidden_deals_respect_observer_and_void_constraints(self) -> None:
        game = Game(seed=11, difficulty="easy")
        game.void_suits[2].add(Suit.HEARTS)
        deals = sample_hidden_deals(game, 1, 10)
        self.assertEqual(len(deals), 10)
        for deal in deals:
            self.assertEqual(deal[1], game.players[1].hand)
            self.assertFalse(any(card.suit == Suit.HEARTS for card in deal[2]))
            self.assertEqual([len(hand) for hand in deal], [len(player.hand) for player in game.players])

    def test_public_observation_exposes_only_observers_hand(self) -> None:
        game = Game(seed=21, difficulty="easy")
        observation = PublicObservation.from_game(game, 2)
        self.assertEqual(observation.own_hand, tuple(game.players[2].hand))
        self.assertFalse(hasattr(observation, "players"))
        self.assertFalse(hasattr(observation, "opponent_hands"))

    def test_sampler_handles_nine_card_hand_without_indicator(self) -> None:
        game = Game(seed=8, difficulty="easy")
        game.hand_index = 8
        game.start_hand()
        deals = sample_hidden_deals(game, (game.dealer + 1) % 4, 3)
        self.assertEqual(len(deals), 3)
        self.assertTrue(all(sum(map(len, deal)) == 36 for deal in deals))

    def test_monte_carlo_ai_returns_legal_action(self) -> None:
        game = Game(seed=31, difficulty="easy")
        while game.phase == "bidding":
            game.place_human_bid(game.legal_human_bids()[0])
        while game.phase == "playing" and game.current_player == 0:
            card = next(iter(game.legal_human_cards()))
            game.play_human_card(
                card,
                joker_high=True if card.is_joker else None,
                declared_suit=Suit.HEARTS if card.is_joker and not game.trick else None,
            )
        if game.phase == "playing":
            play = choose_game_play(game, game.current_player, "normal")
            self.assertIn(play, legal_actions(game.current_player, game.players[game.current_player].hand, game.trick, game.trump))

    def test_manual_ai_mode_advances_one_action_at_a_time(self) -> None:
        game = Game(seed=5, difficulty="easy", auto_advance_ai=False)
        self.assertNotEqual(game.current_player, 0)
        unbid_before = sum(player.bid is None for player in game.players)
        game.step_ai()
        self.assertEqual(sum(player.bid is None for player in game.players), unbid_before - 1)

    def test_manual_mode_pauses_with_complete_trick_visible(self) -> None:
        game = Game(seed=5, difficulty="easy", auto_advance_ai=False)
        while game.phase == "bidding":
            if game.current_player == 0:
                game.place_human_bid(game.legal_human_bids()[0])
            else:
                game.step_ai()
        while game.phase == "playing":
            if game.current_player == 0:
                card = next(iter(game.legal_human_cards()))
                game.play_human_card(
                    card,
                    joker_high=True if card.is_joker else None,
                    declared_suit=Suit.HEARTS if card.is_joker and not game.trick else None,
                )
            else:
                game.step_ai()
        self.assertEqual(game.phase, "trick_pause")
        self.assertEqual(len(game.trick), 4)
        game.resolve_trick()
        self.assertEqual(len(game.trick), 0)
        self.assertEqual(len(game.completed_tricks), 1)

    def test_heuristic_players_complete_full_matches(self) -> None:
        for seed in range(20):
            game = Game(seed=seed, difficulty="easy")
            actions = 0
            while game.phase != "game_over":
                if game.phase == "trump_selection":
                    game.declare_human_trump(None)
                elif game.phase == "bidding":
                    game.place_human_bid(game.legal_human_bids()[0])
                elif game.phase == "playing":
                    card = next(iter(game.legal_human_cards()))
                    game.play_human_card(
                        card,
                        joker_high=True if card.is_joker else None,
                        declared_suit=Suit.HEARTS if card.is_joker and not game.trick else None,
                    )
                elif game.phase == "complete":
                    game.advance_hand()
                actions += 1
                self.assertLess(actions, 1_000)
            self.assertEqual(game.hand_number, 24)
            self.assertTrue(all(isinstance(player.score, int) for player in game.players))


if __name__ == "__main__":
    unittest.main()
