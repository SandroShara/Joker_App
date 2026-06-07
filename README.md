# Georgian Joker App

An early desktop prototype of the Georgian card game Joker.

The current build runs on macOS and Windows using Python's standard Tkinter UI.
It has no third-party dependencies.

## Run on macOS

```bash
./run-macos.sh
```

Or:

```bash
python3 -m joker_app
```

## Run in a Browser

The browser build reuses the same Python rules and AI engine, then serves a
vanilla HTML/CSS/JavaScript interface from a small standard-library web server.

```bash
python3 -m joker_app.web_server
```

Open:

```text
http://127.0.0.1:8000
```

To bind a different host or port:

```bash
python3 -m joker_app.web_server --host 0.0.0.0 --port 8000
```

## Deploy Online

The easiest online deployment path for the browser version is Render:

1. Push this folder to a GitHub repository.
2. Create a new Render Blueprint from the repository, or create a Web Service
   manually.
3. Use this start command:

```bash
python3 -m joker_app.web_server --host 0.0.0.0
```

Render supplies the `PORT` environment variable automatically. This app has no
third-party Python dependencies, so no package install step is required.

The included `render.yaml` and `Procfile` are ready for platforms that read
those deployment files.

## Run Tests

```bash
python3 -m unittest discover -v
```

## Current Playable Features

- Play the complete standard 24-hand match schedule
- Rotate the dealer and start bidding/play from the dealer's left
- Select a human bid with the last bidder's forbidden bid enforced
- Generate heuristic or Monte Carlo evaluated bids for three AI players
- Enforce following suit and forced trumping
- Declare Jokers high or low and select a led suit
- Enforce high-Joker lead and low-Joker lead behavior
- Resolve ordinary and Joker tricks
- Update hand scores and perfect-set bonuses
- Play complete matches against heuristic or Monte Carlo AI players
- Select Easy, Normal, Hard, or Expert AI by clicking the AI button
- Watch bids and cards appear one at a time, with a pause before each completed
  trick is collected
- Open comprehensive match history showing every player's bid, tricks, score
  change, cumulative total, and current live state
- Play individual matches or opposite-seat pairs with shared team totals
- Choose Classic, Atlas, or Modern card designs
- Configure Standard or Only 9s mode, ხიშტი penalty, perfect-set bonus,
  trumpless AI bias, AI difficulty, and play speed when starting a new game
- Responsive illustrated table with card faces, card backs, player seats,
  dealer markers, hover effects, and integrated controls
- Browser-playable web UI served by `python3 -m joker_app.web_server`
- Card artwork from public-domain
  [SVGCards](https://github.com/saulspatz/SVGCards), the CC0
  [Atlasnye deck](https://commons.wikimedia.org/wiki/Category:SVG_Atlasnye_playing_cards),
  and the MIT-licensed [Webisso deck](https://webisso.github.io/playing-cards/),
  plus the exact out-of-play
  trump indicator in shorter hands and the dealer's declaration in 9-card hands

## Current Limitations

- Monte Carlo AI currently searches to the end of the hand rather than the end
  of the complete match.
- Trick results are immediate rather than animated.
- Saving, settings, animation, sound, and packaged app installers are not yet
  implemented.

The rules engine is in `joker_app/engine.py` and does not depend on the UI.
The desktop UI is in `joker_app/ui.py`.

## Benchmark AI

```bash
python3 benchmark_ai.py --difficulty normal --decisions 30
```

Run a small head-to-head tournament:

```bash
python3 ai_tournament.py --opponents easy --matches 30
```
