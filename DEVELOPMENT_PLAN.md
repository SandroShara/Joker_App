# Georgian Joker App: Development Plan

This plan targets a functional, offline Windows game first, with three AI
opponents. The architecture should allow later Android and iOS releases without
rewriting the game rules.

## Recommended Technology

Use **Godot 4 with GDScript**.

Reasons:

- Well suited to a 2D card game with animation, sound, and responsive UI.
- Exports to Windows, Android, and iOS.
- GDScript avoids Godot C#'s currently experimental Android and iOS support.
- Free and open source, with no engine royalties.
- Supports automated tests and headless simulations for AI development.

Keep all game rules and AI independent from visual scenes. The UI should send
commands to the game engine and render the resulting game state.

## Definition of the First Functional Version

The Windows MVP is complete when a player can:

- Start a complete standard four-player game.
- Play against three AI opponents.
- Complete all 24 hands using the baseline rules in `RULES.md`.
- Bid, play ordinary cards, and declare high/low Joker actions.
- See legal moves, current trump, bids, tricks, and scores.
- Pause, quit, and resume a saved game.
- Finish the game and see the winner.
- Install and run a packaged Windows build without Godot installed.

Online multiplayer, accounts, cosmetics, monetization, and nonstandard rules
are outside the first MVP.

## Core Architecture

Organize the project into these layers:

```text
app/
  core/          Pure game rules, state, commands, scoring, serialization
  ai/            AI policies, simulations, and evaluation tools
  presentation/  Godot scenes, controls, animations, and audio
  assets/        Cards, icons, fonts, sounds, and translations
  tests/         Rule tests, AI tests, integration tests, and fixtures
```

Important design rules:

- The core game engine must not depend on UI nodes, animations, or input.
- Every action must be represented as a validated command.
- Randomness must use an injectable seeded random-number generator.
- The complete game state must be serializable.
- The game engine must expose only information visible to each player.
- AI players must use the same legal-action API as human players.
- Rule variants must be configuration values, not scattered conditionals.

## Milestone 0: Confirm Product Decisions

- [ ] Confirm the baseline rules in `RULES.md` with experienced Georgian Joker
      players.
- [ ] Confirm that the first release uses exactly four individual players.
- [ ] Confirm baseline deck composition and nine-card trump behavior.
- [ ] Confirm Joker behavior, especially high Joker versus forced trump.
- [ ] Confirm scoring, perfect-set bonus, ties, and whether hist is disabled.
- [ ] Decide the initial display languages: English only or English and
      Georgian.
- [ ] Decide whether the Windows MVP is landscape-only.
- [ ] Define the minimum supported Windows version and screen resolution.
- [ ] Record all decisions in a versioned rules configuration document.

**Acceptance criterion:** every ambiguous rule has an explicit MVP decision.

## Milestone 1: Project and Tooling Setup

- [ ] Install the current stable Godot 4 release and export templates.
- [ ] Create a Godot GDScript project.
- [ ] Initialize a Git repository with a suitable `.gitignore`.
- [ ] Add code-formatting and linting conventions.
- [ ] Choose and install a GDScript testing framework.
- [ ] Add a command that runs all tests headlessly.
- [ ] Add debug and release build configurations.
- [ ] Add a Windows export preset.
- [ ] Set up continuous integration to run tests and create a Windows build.
- [ ] Add issue templates and a lightweight backlog.

**Acceptance criterion:** a blank project passes automated tests and produces a
launchable Windows build.

## Milestone 2: Build the Rules Engine

### Data model

- [ ] Define suits, ranks, ordinary cards, and two distinct Jokers.
- [ ] Define player seats and clockwise seat-order helpers.
- [ ] Define bids, Joker declarations, tricks, hands, sets, and complete games.
- [ ] Define the baseline rules configuration and placeholders for variants.
- [ ] Define immutable or safely copied public game-state views.

### Deck, deal, and game schedule

- [ ] Build and validate the 36-card baseline deck.
- [ ] Implement deterministic shuffle using a supplied seed.
- [ ] Implement cutting and clockwise dealing.
- [ ] Implement the complete 24-hand schedule.
- [ ] Rotate the dealer after every hand.
- [ ] Determine trump from the indicator card.
- [ ] Handle the special nine-card deal and no-trump result.

### Bidding

- [ ] Generate legal bids for each player.
- [ ] Enforce bidding order.
- [ ] Enforce the dealer's forbidden-bid rule.
- [ ] Record bids and transition to trick play after the final bid.

### Legal card play

- [ ] Generate legal ordinary-card actions.
- [ ] Enforce following the led suit.
- [ ] Enforce trumping when unable to follow.
- [ ] Permit a Joker at any time.
- [ ] Generate high and low declarations for a played Joker.
- [ ] Require a declared suit when a Joker leads.
- [ ] Enforce highest-card play after a high Joker lead.
- [ ] Implement low Joker lead behavior.
- [ ] Determine trick winners, including both-Joker edge cases.
- [ ] Give the next lead to the trick winner.
- [ ] End the hand after all tricks are played.

### Scoring and game completion

- [ ] Implement exact-bid scoring.
- [ ] Implement failed-bid scoring.
- [ ] Implement successful all-tricks scoring.
- [ ] Implement perfect-set bonuses.
- [ ] Calculate total scores and shared winners.
- [ ] End the game after the 24th hand.

### Commands and event log

- [ ] Define commands such as `PlaceBid` and `PlayCard`.
- [ ] Reject commands that are illegal for the current state or player.
- [ ] Emit events for deals, bids, plays, trick results, and scoring.
- [ ] Maintain a replayable event log for debugging.

**Acceptance criterion:** complete games can be simulated without a UI, and
every rule in the baseline section of `RULES.md` has automated tests.

## Milestone 3: Automated Rule Testing

- [ ] Test deck contents and card uniqueness.
- [ ] Test every hand size and dealer position in a complete game.
- [ ] Test legal and forbidden dealer bids.
- [ ] Test follow-suit and forced-trump rules.
- [ ] Test ordinary trick winners in trump and no-trump hands.
- [ ] Test high and low Joker actions from every play position.
- [ ] Test two Jokers in the same trick.
- [ ] Test a high Joker lead beaten by forced trump.
- [ ] Test a low Joker winning by default.
- [ ] Test every scoring formula and perfect-set bonus.
- [ ] Add regression tests for every discovered rules bug.
- [ ] Run thousands of randomized legal games and assert invariants:
  - no card is duplicated or lost;
  - every hand has the expected number of tricks;
  - only the current player acts;
  - all generated actions are legal;
  - total tricks won equals tricks played;
  - every game reaches a valid end state.

**Acceptance criterion:** deterministic tests pass and at least 10,000
randomized games finish without an invariant violation.

## Milestone 4: First AI - Legal Random Player

Build a deliberately weak AI before attempting strategy.

- [ ] Define a common `PlayerPolicy` interface for human and AI controllers.
- [ ] Give each policy only its allowed observation, never hidden cards.
- [ ] Implement a random legal bid policy.
- [ ] Implement a random legal card-play policy.
- [ ] Make random choices reproducible from a seed.
- [ ] Add configurable AI think delay for the UI.
- [ ] Run full games with four random AI players.

This AI validates the rules engine, turn loop, and UI integration. It also
provides a baseline against which stronger AI can be measured.

**Acceptance criterion:** four random AIs can finish thousands of games without
illegal actions or crashes.

## Milestone 5: Basic Heuristic AI

Create the first AI that is reasonable for humans to play against.

### Bidding heuristic

- [ ] Estimate likely tricks from high cards, trump length, and Jokers.
- [ ] Account for hand size and player position.
- [ ] Treat a Joker as a likely controllable win or loss.
- [ ] Adjust the dealer's choice around the forbidden bid.
- [ ] Add small controlled variation so bids are not perfectly predictable.

### Card-play heuristic

- [ ] Track public information: cards played, void suits, bids, and tricks won.
- [ ] Decide whether the AI still needs tricks to make its bid.
- [ ] When needing tricks, prefer the cheapest action likely to win.
- [ ] When avoiding tricks, prefer the safest losing action.
- [ ] Avoid unnecessarily taking a trick after reaching the bid.
- [ ] Attempt to force opponents over or under their bids.
- [ ] Preserve high cards, trumps, and Jokers when strategically useful.
- [ ] Choose high/low Joker mode and led suit using the same objective.

### Difficulty settings

- [ ] Easy: random policy with simple bidding.
- [ ] Medium: full heuristic policy.
- [ ] Hard: heuristic policy plus simulation, developed in the next milestone.

**Acceptance criterion:** medium AI beats random AI reliably over a large,
seeded tournament and completes each decision within the UI time budget.

## Milestone 6: Strong AI Using Hidden-Information Simulation

Joker is an imperfect-information game. The AI must not inspect opponents'
hands. A practical strong AI can combine heuristics with Monte Carlo
simulation.

### Information model

- [ ] Track cards known from the AI's hand and public play history.
- [ ] Infer suits that players cannot hold from failure-to-follow events.
- [ ] Generate possible opponent hands consistent with all observations.
- [ ] Never generate a world that violates known void suits or card counts.

### Simulation policy

- [ ] For each candidate bid or card action, sample many possible hidden deals.
- [ ] Play each sampled deal to completion using fast heuristic policies.
- [ ] Score outcomes according to expected final points, not only trick wins.
- [ ] Select the action with the highest expected value.
- [ ] Penalize actions with high risk of badly missing the bid when appropriate.
- [ ] Add a strict time or simulation-count budget per decision.
- [ ] Run simulations off the main UI thread or incrementally between frames.

### Possible later upgrade

- [ ] Evaluate Information Set Monte Carlo Tree Search for hard difficulty.
- [ ] Cache equivalent states and reuse calculations where safe.
- [ ] Tune bidding and play-policy weights through self-play.

### AI evaluation

- [ ] Build a headless tournament runner.
- [ ] Compare random, heuristic, and simulation policies over fixed seed sets.
- [ ] Record win rate, average score, exact-bid rate, and decision time.
- [ ] Test whether any policy benefits from accidental hidden information.
- [ ] Save difficult decisions as replayable fixtures for manual review.
- [ ] Ask experienced players to assess whether behavior appears plausible.

**Acceptance criterion:** hard AI outperforms medium AI over a statistically
meaningful tournament while staying within the decision-time budget and never
accessing hidden information.

## Milestone 7: Playable Windows UI

### Main flow

- [ ] Create a main menu with New Game, Continue, Rules, Settings, and Quit.
- [ ] Add player-name and AI-difficulty selection.
- [ ] Create the game-table scene.
- [ ] Create end-of-hand, end-of-set, and end-of-game summaries.
- [ ] Add confirmation before abandoning an active game.

### Table information

- [ ] Display the player's hand clearly.
- [ ] Display opponent card counts without exposing their cards.
- [ ] Display dealer, current player, trump, hand number, and set number.
- [ ] Display all bids and tricks won.
- [ ] Display current and cumulative scores.
- [ ] Display the cards in the current trick.
- [ ] Display concise action history and rule explanations.

### Player interaction

- [ ] Highlight legal bids and reject illegal ones.
- [ ] Highlight legal cards and disable illegal cards.
- [ ] Prompt for high or low when playing a Joker.
- [ ] Prompt for a suit when leading a Joker.
- [ ] Provide clear feedback when a trick is won.
- [ ] Add optional legal-move and rule hints.

### Animation and presentation

- [ ] Animate dealing, playing, collecting tricks, and score updates.
- [ ] Ensure animations do not control or mutate rule state.
- [ ] Allow animations and AI delays to be accelerated or skipped.
- [ ] Add readable card art and a distinct appearance for both Jokers.
- [ ] Add basic sound effects with independent volume controls.

### Responsive design for later mobile ports

- [ ] Use anchors and containers instead of fixed pixel coordinates.
- [ ] Make controls usable by touch and mouse.
- [ ] Avoid hover-only interactions.
- [ ] Use sufficiently large cards, buttons, and text.
- [ ] Support common landscape aspect ratios and safe areas.
- [ ] Keep platform-specific code behind small adapters.

**Acceptance criterion:** a new player can complete a game using only visible
UI guidance, with no debug controls or console interaction.

## Milestone 8: Saving, Settings, and Accessibility

- [ ] Serialize the complete game state, rules version, RNG state, and AI
      settings.
- [ ] Autosave after every accepted action.
- [ ] Load and validate saved games.
- [ ] Handle incompatible or corrupted saves gracefully.
- [ ] Save audio, animation-speed, language, and hint preferences.
- [ ] Add restart-hand or undo only as an explicitly noncompetitive option.
- [ ] Add high-contrast suit indicators that do not rely only on color.
- [ ] Add scalable text and reduced-motion settings.
- [ ] Ensure the game can be played with keyboard and mouse.

**Acceptance criterion:** closing and reopening the app resumes the exact game
state without changing future shuffled results.

## Milestone 9: Windows Quality Assurance and Release

- [ ] Test a complete game manually from start to finish.
- [ ] Test common display resolutions and scaling levels.
- [ ] Test mouse and keyboard interaction.
- [ ] Test save recovery after closing during bidding and trick play.
- [ ] Test long-running sessions and repeated new games.
- [ ] Profile AI decision time, frame rate, and memory use.
- [ ] Create app icon, version information, and credits.
- [ ] Add licenses and attribution for all third-party assets.
- [ ] Export a release build for Windows x86_64.
- [ ] Create an installer or portable distribution package.
- [ ] Code-sign the release build when distributing publicly.
- [ ] Conduct a small external playtest with Georgian Joker players.
- [ ] Fix rule misunderstandings and usability blockers found in playtesting.

**Acceptance criterion:** an external tester can install, play, save, resume,
and finish a complete game without developer assistance.

## Milestone 10: Android and iOS Port Preparation

Do these after the Windows MVP is stable, but preserve portability throughout
development.

- [ ] Test responsive layouts at phone and tablet aspect ratios.
- [ ] Add touch gestures only where they improve interaction.
- [ ] Handle app suspension, resumption, and interrupted saves.
- [ ] Optimize asset sizes, memory use, and battery consumption.
- [ ] Configure Android export, signing, and store bundle.
- [ ] Test on low-, mid-, and high-range Android devices.
- [ ] Configure iOS export and signing on macOS with Xcode.
- [ ] Test on several iPhone and iPad screen sizes.
- [ ] Add platform privacy declarations and store metadata.
- [ ] Complete Google Play and App Store review requirements.

## Later Features

These are intentionally deferred until the offline game is reliable:

- [ ] Additional rule variants from `RULES.md`
- [ ] Local pass-and-play multiplayer
- [ ] Online private rooms and matchmaking
- [ ] Player accounts and rankings
- [ ] Replays and spectating
- [ ] Tutorials and interactive strategy lessons
- [ ] Achievements and statistics
- [ ] Additional card backs, tables, and themes
- [ ] Georgian voice and sound options

## Suggested Build Order

The shortest path to a genuinely functional app is:

1. Confirm ambiguous rules.
2. Set up Godot, Git, testing, and Windows export.
3. Build and exhaustively test the headless rules engine.
4. Add random AI and simulate complete games.
5. Build the minimum playable table UI.
6. Add heuristic AI.
7. Add scoring screens, save/resume, settings, and polish.
8. Package and externally test the Windows MVP.
9. Develop simulation-based hard AI.
10. Port the stable app to Android and iOS.

Do not begin with strong AI, visual polish, or networking. A tested headless
rules engine and random AI provide the foundation needed for every later task.

## Technical Research Sources

- [Godot: Exporting for Windows](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_windows.html)
- [Godot: Exporting for Android](https://docs.godotengine.org/en/stable/getting_started/workflow/export/exporting_for_android.html)
- [Godot: Exporting for iOS](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_ios.html)
- [Godot: C#/.NET platform support](https://docs.godotengine.org/en/stable/tutorials/scripting/c_sharp/)

Research completed June 7, 2026.
