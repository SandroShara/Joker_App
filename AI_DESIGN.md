# Georgian Joker AI Design

## Recommendation

Use a hybrid AI built from:

1. **Rule-based heuristics** for instant baseline decisions.
2. **Constraint-aware hidden-hand sampling** to model unknown cards.
3. **Perfect Information Monte Carlo (PIMC) rollouts** to compare legal actions.
4. Optional stronger inference and shallow tree search for the highest
   difficulty.

This approach is the best fit for the app's current stage. It can produce
reasonable play without requiring a large training dataset, neural-network
runtime, or months of self-play training. Its strength and decision time are
also easy to control.

## Why This Fits Joker

Georgian Joker has the properties that make simple minimax unsuitable:

- Four independent players rather than two opposing sides
- Hidden opponent hands
- Random deals
- Exact-bid objectives rather than simply maximizing tricks
- Legal-play constraints that reveal information over time
- Jokers that create additional action choices

However, it also has properties that make Monte Carlo simulation practical:

- Only 36 cards
- At most 9 tricks per hand
- Usually few legal cards on a turn
- Fast deterministic rules once hidden cards are assigned
- A precise numerical score for evaluating completed simulations

## What Published Work Suggests

Perfect Information Monte Carlo sampling works by repeatedly assigning plausible
values to hidden information, solving or simulating those complete states, and
averaging action results.

Published trick-taking research describes PIMC as simple, fast, robust, and
scalable. A refined PIMC agent achieved above-human-expert performance in
Schnapsen. PIMC has also been used for strong Bridge and Skat agents.

PIMC is not theoretically perfect. Assigning all hidden cards creates
determinized worlds and can cause **strategy fusion** or make simulated players
act as though they know cards they should not know. Information Set Monte Carlo
Tree Search handles imperfect information more correctly, but is substantially
more complex.

For this app, constraint-aware PIMC is the correct first strong AI. ISMCTS or a
presumed-value PIMC refinement can be added later if testing reveals important
weaknesses.

## Decision Algorithm

For every AI turn:

1. Build the AI player's current observation.
2. Generate every legal action.
3. If there is only one legal action, play it immediately.
4. Generate plausible assignments of unknown cards to opponents.
5. For every candidate action and sampled assignment:
   - apply the candidate action;
   - simulate the remainder of the hand using fast heuristic policies;
   - calculate the resulting utility.
6. Average the utility of each action across samples.
7. Choose the action with the highest estimated value.

Pseudocode:

```text
choose_action(observation, difficulty):
    actions = legal_actions(observation)
    if len(actions) == 1:
        return actions[0]

    deals = sample_consistent_hidden_deals(
        observation,
        count=difficulty.sample_count,
        inference=difficulty.inference_level,
    )

    for action in actions:
        values[action] = []
        for deal in deals:
            state = construct_simulation_state(observation, deal)
            state.apply(action)
            result = rollout_to_end_of_hand(state, difficulty.rollout_policy)
            values[action].append(evaluate(result, observation.player))

    return choose_with_temperature(values, difficulty.randomness)
```

## Hidden-Information Model

The AI must never inspect the real hidden hands when making a decision.

### Known cards

The AI knows:

- Its own hand
- Cards already played
- The face-up trump indicator
- Whether the indicator remains in the dealer's hand during a nine-card hand
- Current trick cards

### Basic hard constraints

Unknown cards must be assigned so that:

- Every opponent receives exactly their current hand size.
- No known card is assigned twice.
- A player who failed to follow a led suit cannot hold that suit.
- A player who discarded a non-trump ordinary card when required to trump
  cannot hold either the led suit or trump.
- Publicly played cards remain in the play history.

Playing a Joker does **not** prove that a player lacks the led suit or trump,
because a Joker is always legal.

### Later inference improvements

Higher difficulties can weight sampled deals rather than treating all
constraint-valid deals equally:

- Bids make some hands more likely than others.
- A player's prior card choices reveal strategic preferences.
- A card played after a high-Joker lead may reveal that the player holds no
  higher card of the named suit.
- Players trying to avoid tricks are less likely to voluntarily spend strong
  cards.

Research on policy-based inference in Skat found that player-model-based
inference improved a determinized search agent. This is a useful later upgrade,
not a requirement for the first Monte Carlo AI.

## Rollout Policy

Do not use random card play for simulations. Random rollouts produce noisy
estimates and require many more samples.

Use a fast improved version of the current heuristic AI:

- Track whether each player still needs tricks to meet their bid.
- When needing tricks, prefer the cheapest likely winner.
- When avoiding tricks, prefer a likely loser.
- Preserve flexible cards such as Jokers and high trumps when possible.
- Consider forcing opponents above or below their bids.
- Choose high/low Joker mode based on the same objective.
- During rollouts, give each simulated player only information they would
  legally know.

The rollout policy should be deterministic or nearly deterministic so that
differences between candidate actions are easier to measure.

## Utility Function

The AI should optimize score, not raw tricks.

A useful initial utility is:

```text
utility =
    own_final_total_score
    - average(opponents_final_total_scores)
```

This naturally values:

- Making the exact bid
- Avoiding extra tricks after reaching the bid
- Preventing opponents from making their bids
- All-tricks bonuses
- Set bonuses
- Match position near the end of the game

For easier difficulties, use a simpler hand-level utility. For harder
difficulties, include cumulative match scores and potential set bonuses.

## Bidding AI

Bidding and card play should use related but separate decision policies.

### Fast bidding

Use the current hand-strength estimate:

- Jokers
- Aces and kings
- Trump length and high trumps
- Hand size
- Dealer's forbidden bid

### Strong bidding

For each legal bid:

1. Sample plausible opponent hands.
2. Simulate the complete hand using that bid.
3. Estimate expected score and exact-bid probability.
4. Select the bid with the best expected utility.

Bidding happens only once per hand, so it can use more simulations than a card
play without making the game feel slow.

## Difficulty Levels

Difficulty should change search quality, not illegally reveal hidden cards.

| Setting | Samples per play | Inference | Rollout policy | Randomness | Target time |
| --- | ---: | --- | --- | --- | ---: |
| Easy | 0 | None | Basic heuristic | High | Instant |
| Normal | 24–48 | Hard constraints | Heuristic | Small | Under 100 ms |
| Hard | 128–256 | Hard constraints + bid weighting | Strong heuristic | None | Under 350 ms |
| Expert | Time-budgeted, roughly 500+ | Policy-weighted sampling | Strong heuristic + shallow search | None | Under 1 s |

These sample counts are starting estimates. Benchmark them on desktop and
mobile hardware before fixing final values.

Other fair difficulty controls:

- Easy occasionally chooses among the top few moves.
- Normal uses fewer samples, so its estimates are naturally less precise.
- Hard considers final match score and set bonuses.
- Expert uses stronger inference and deeper simulation.

Avoid making lower difficulties cheat in reverse by deliberately making
obviously illegal-looking decisions. Controlled uncertainty feels more natural
than arbitrary blunders.

## Performance Plan

### Keep simulations cheap

- Simulate only to the end of the current hand initially.
- Represent cards with compact integer IDs inside simulations.
- Clone only simulation state, not UI objects.
- Precompute legal actions where useful.
- Reuse the same sampled hidden deals for every candidate action.
- Stop immediately when only one action is legal.
- Cache results for repeated equivalent states.
- Run stronger decisions outside the UI event loop.

### Use time budgets

Sample counts give repeatability, but time budgets adapt better across devices.

For each difficulty:

- Set a minimum sample count.
- Continue sampling until the time budget expires.
- Always return the best result available by the deadline.

Use a seeded random generator in tests so AI decisions remain reproducible.

## Required Engine Work

Implemented:

- [x] Represent a Joker play, mode, and declared suit as one legal action.
- [x] Add a public observation object that excludes hidden hands.
- [x] Record enough play history to infer void suits.
- [x] Add efficient game-state cloning for simulations.
- [x] Allow simulation states to be created from sampled hidden hands.
- [x] Make rollout policies use the same legal-action API as real players.
- [x] Add a headless AI benchmark and tournament runner.
- [x] Measure decision latency and win rate for each difficulty.

Current development-Mac benchmark:

| Difficulty | Mean decision time |
| --- | ---: |
| Easy | 0.02 ms |
| Normal | 27 ms |
| Hard | 90 ms |
| Expert | 278 ms |

In a 30-match test, one Normal player won 46.7% of matches against three Easy
players. With four equally strong players, the neutral expectation is 25%.

## Evaluation

AI quality must be measured rather than judged only from a few games.

Track:

- Win rate against current heuristic AI
- Average score margin
- Exact-bid success rate
- Frequency of illegal actions, which must remain zero
- Mean, 95th-percentile, and maximum decision time
- Performance by hand size
- Performance when leading, bidding last, and holding Jokers

Use fixed seed sets so changes can be compared fairly.

The first acceptance target:

- Normal AI beats the current heuristic AI reliably.
- Normal decisions stay below 100 ms on the development Mac.
- Hard AI improves win rate further while staying below 350 ms.
- No AI reads real hidden hands.

## Implementation Sequence

1. Refactor the current heuristic into a reusable rollout policy.
2. Add public observations and play-history constraints.
3. Implement valid hidden-hand sampling.
4. Implement hand rollouts and score-margin evaluation.
5. Add Normal difficulty using 24–48 samples.
6. Build a benchmark/tournament runner and tune the policy.
7. Add Hard difficulty with more samples and bid-weighted deal sampling.
8. Add time-budgeted search and background execution.
9. Evaluate presumed-value PIMC or ISMCTS only if the simpler system plateaus.

## Research Sources

- [Wisser, “An Expert-Level Card Playing Agent Based on a Variant of Perfect
  Information Monte Carlo Sampling,” IJCAI 2015](https://ocs.aaai.org/ocs/index.php/IJCAI/IJCAI15/paper/download/10773/10682)
  — PIMC is described as simple, fast, robust, and scalable; the refined agent
  achieved above-human-expert performance in Schnapsen.
- [Rebstock et al., “Policy Based Inference in Trick-Taking Card Games,”
  2019](https://arxiv.org/abs/1905.10911) — policy-based hidden-card inference
  improved a state-of-the-art determinized Skat agent.
- [Whitehouse, Powley, and Cowling, “Determinization and Information Set Monte
  Carlo Tree Search for the Card Game Dou Di Zhu,”
  2011](https://doi.org/10.1109/CIG.2011.6031993) — compares determinization
  and ISMCTS and discusses determinization weaknesses.
- [Google DeepMind OpenSpiel algorithms](https://github.com/google-deepmind/open_spiel/blob/master/docs/algorithms.md)
  — lists implementations of PIMC, IS-MCTS, Max-n, MCTS, and other game-AI
  algorithms for imperfect-information and multiplayer games.
- [DTCard, 2026](https://www.mdpi.com/2076-3417/16/7/3117) — demonstrates that
  learned sequence policies can perform competitively across Hearts, Whist,
  and Spades, but requires a substantially more complex training pipeline than
  the recommended first implementation.

Research completed June 7, 2026.
