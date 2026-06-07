# Georgian Joker (ჯოკერი): Detailed Rules

Georgian Joker is a competitive, exact-bidding trick-taking card game. Each
player predicts how many tricks they will win in a hand and scores best by
meeting that prediction exactly.

This document defines a **baseline ruleset** suitable for the first version of
the app. Georgian Joker has many local variants, so known alternatives are
listed separately under [Rule Variants](#rule-variants).

## Quick Reference

- **Players:** 4, playing individually
- **Deck:** 36 cards, including 2 Jokers
- **Direction:** Clockwise
- **Game length:** 24 hands, divided into 4 sets
- **Goal:** Finish with the highest total score
- **Core challenge:** Bid the exact number of tricks you will win

## Terminology

- **Hand / deal:** One round beginning with cards being dealt and ending after
  all those cards have been played.
- **Trick:** One card played by every player. The winning player collects the
  trick and leads the next one.
- **Lead:** The first card played to a trick.
- **Led suit:** The suit of the card that begins a trick. If a Joker leads, its
  player declares the led suit.
- **Trump:** A suit whose cards beat cards of every non-trump suit.
- **Bid:** A player's prediction of how many tricks they will win in the hand.
- **Pass:** A bid of zero tricks.
- **Set:** One of the four groups of hands in a complete game.
- **High Joker / low Joker:** The role declared when a Joker is played.

## Players and Deck

The standard game is for four players. Players compete individually; there are
no partnerships.

Use a 36-card deck consisting of:

- Hearts: A, K, Q, J, 10, 9, 8, 7, 6
- Diamonds: A, K, Q, J, 10, 9, 8, 7, 6
- Clubs: A, K, Q, J, 10, 9, 8, 7
- Spades: A, K, Q, J, 10, 9, 8, 7
- Two Jokers

In other words, begin with the ordinary 36-card deck from 6 through Ace and
replace the two **black sixes** with two Jokers.

Ordinary cards rank from highest to lowest:

`Ace > King > Queen > Jack > 10 > 9 > 8 > 7 > 6`

Jokers have no permanent suit or rank. Their effect depends on how they are
declared when played.

## Objective

Players earn points across all 24 hands. The most valuable result is normally
to win exactly the number of tricks bid. Winning extra tricks can therefore be
harmful, and players may deliberately try to lose a trick or force an opponent
to exceed their bid.

The player with the highest total score after the final hand wins.

## Complete Game Structure

A complete four-player game has four sets and 24 hands:

| Set | Number of hands | Cards per player in each hand |
| --- | ---: | --- |
| 1: Increasing | 8 | 1, 2, 3, 4, 5, 6, 7, 8 |
| 2: Maximum | 4 | 9, 9, 9, 9 |
| 3: Decreasing | 8 | 8, 7, 6, 5, 4, 3, 2, 1 |
| 4: Maximum | 4 | 9, 9, 9, 9 |

The dealer changes after every hand, passing one seat to the left.

## Preparing and Dealing a Hand

1. The dealer shuffles the entire deck.
2. The player to the dealer's right cuts the deck.
3. The dealer distributes the required number of cards one at a time,
   clockwise.
4. When cards remain, the dealer turns the next card face up. Its suit becomes
   trump for that hand.
5. The remaining undealt cards are set aside and do not participate in the
   hand.

If the face-up trump indicator is a Joker, the hand is played with **no trump
suit**.

### Nine-card hands

In a four-player nine-card hand, all 36 cards are dealt. No card is exposed.
After viewing their hand, the dealer announces a trump suit or no trump before
bidding begins.

## Bidding

After the deal and trump determination, each player declares how many tricks
they intend to win.

1. In shorter hands, the player to the dealer's left bids first.
2. In nine-card hands, the dealer who announced trump bids first.
3. Bidding continues clockwise.
4. Every bid is an integer from zero through the number of cards held.
5. A player may say "pass" to bid zero.

### The last bidder's forbidden bid

The total number of tricks bid by all players must **not** equal the number of
tricks available in the hand. Only the last bidder is restricted by this rule.
This is normally the dealer, but in a nine-card hand it is the player
immediately before the dealer clockwise.

For example, in a two-card hand there are two tricks available. If the first
three players bid `0`, `0`, and `1`, the dealer may bid `0` or `2`, but may not
bid `1`, because that would make the total bid equal two.

This rule guarantees that at least one player will fail to make their bid.

## Playing Ordinary Cards

The player who made the first bid leads the first trick. After that, the winner
of each trick leads the next trick.

When an ordinary card leads:

1. A player who has an ordinary card of the led suit must play that suit, unless
   they choose to play a Joker.
2. A player with no card of the led suit must play a trump card if able, unless
   they choose to play a Joker.
3. A player with neither the led suit nor a trump may play any ordinary card or
   a Joker.

A player is not normally required to beat cards already played. They are only
required to follow suit or, when unable to follow, to trump if possible.

### Determining the trick winner

Ignoring Jokers for the moment:

- If one or more trump cards were played, the highest trump wins.
- Otherwise, the highest card of the led suit wins.
- Cards of other non-trump suits cannot win.

The trick winner records one trick and leads the next trick.

## Playing Jokers

A Joker may be played at any time, even when its player could follow the led
suit or play a trump. When playing it, the player must immediately declare it
as **high** or **low**.

If a Joker leads a trick, its player must also declare the suit that the other
players are required to follow.

### Leading a high Joker

The leader announces "high" and names a suit.

- Each other player who holds the named suit must play their **highest card**
  of that suit, unless they play the other Joker.
- If the named suit is trump, a player with no trump may play any card.
- If the named suit is not trump, a player with no card of that suit must play
  a trump if possible, unless they play the other Joker.
- A player with neither the named suit nor trump may play any card.

A high Joker normally wins, with two exceptions:

1. If the second Joker is played high later in the same trick, the later high
   Joker wins.
2. If the high Joker led a **non-trump** suit and another player, unable to
   follow that suit, plays a trump, the highest trump wins instead.

### Leading a low Joker

The leader announces "low" and names a suit.

- Other players must follow the named suit if able, but may choose any card of
  that suit; they do not have to play their lowest card.
- A player unable to follow the named suit must play a trump if able.
- The other Joker may be played instead of following suit or trumping.
- A player with neither the named suit nor trump may play any card.

The low Joker normally loses. However, it wins by default if nobody else plays
the named suit, a trump, or a high Joker.

### Playing a Joker after an ordinary lead

The player declares the Joker high or low:

- A high Joker normally wins the trick.
- A later high Joker beats an earlier high Joker.
- A low Joker normally loses the trick.

The special exception in which a trump beats a high Joker applies specifically
when the high Joker **led** the trick and named a non-trump suit.

## Scoring a Hand

Compare each player's bid with the number of tricks they actually won.

### Exact bid

If a player wins exactly the number of tricks bid:

`score = 50 × tricks bid + 50`

Examples:

- Bid 0, win 0: `50` points
- Bid 1, win 1: `100` points
- Bid 3, win 3: `200` points

### Failed bid

If a player wins more or fewer tricks than bid:

`score = 10 × tricks actually won`

Examples:

- Bid 0, win 2: `20` points
- Bid 3, win 4: `40` points
- Bid 4, win 3: `30` points
- Bid 2, win 0: `0` points

### Successful all-tricks bid

If a player bids every available trick and wins all of them:

`score = 100 × tricks bid`

For example, bidding 4 and winning all 4 tricks scores `400` points, rather
than the `250` points produced by the ordinary exact-bid formula.

## End-of-set Bonus

After each set, check whether a player made their exact bid in **every hand**
of that set.

Such a player receives an additional bonus equal to their highest single-hand
score in that set. This effectively doubles that one highest score.

Example: a player's hand scores within a set are `50`, `100`, `150`, and `100`,
and every bid was exact. Add a `150` point set bonus.

Each qualifying player receives the bonus independently.

## End of the Game

After all four sets and 24 hands:

1. Add every player's hand scores and set bonuses.
2. The player with the highest total score wins.

The baseline sources do not define a tie-breaker. For the app, a tied highest
score should therefore produce a shared win unless a configurable tie-break
rule is added.

## Worked Trick Examples

Assume Hearts are trump.

### Ordinary trick

- Lead: Queen of Clubs
- Next: Ace of Clubs
- Next: 7 of Hearts
- Next: King of Clubs

The 7 of Hearts wins because any trump beats every non-trump card.

### High Joker played after an ordinary lead

- Lead: Ace of Spades
- Next: high Joker
- Next: 8 of Spades
- Next: King of Spades

The high Joker wins.

### High Joker led with a non-trump suit

- Lead: high Joker, naming Clubs
- Next: Ace of Clubs
- Next: no Clubs, so plays 8 of Hearts
- Next: King of Clubs

The 8 of Hearts wins. When a high Joker leads and names a non-trump suit, a
trump played by someone unable to follow the named suit beats the Joker.

### Two high Jokers

- Lead: high Joker, naming Hearts
- Next: Ace of Hearts
- Next: second high Joker
- Next: King of Hearts

The second high Joker wins because a later high Joker beats an earlier one.

### Low Joker wins by default

Assume there is no trump suit.

- Lead: low Joker, naming Clubs
- Next: 7 of Hearts
- Next: Ace of Spades
- Next: King of Diamonds

The low Joker wins by default because nobody played the named suit or a high
Joker.

## Rule Variants

These variants should not be mixed into the baseline rules without making the
choice explicit.

### Alternative deck composition

- Some groups use the two black sixes themselves as Jokers rather than using
  printed Joker cards.
- Some use a 38-card deck containing all four sixes plus two Jokers. The black
  sixes then act as ordinary low cards. In nine-card four-player hands, two
  cards remain undealt, allowing one of them to indicate trump.
- One secondary rules guide says to replace the **red** sixes rather than the
  black sixes. This conflicts with the Georgia-specific Pagat rules. The app
  should make the deck composition explicit if supporting this variant.

### Trump selection when all cards are dealt

Some groups always play nine-card hands with no trump, or let the player to the
dealer's left choose trump after viewing their first three cards. This app uses
the dealer-announces-trump rule described above.

### Redeal and score multiplier on a Joker trump indicator

Some groups allow the first player to choose between no trump and a redeal when
a Joker is turned up as the trump indicator. A redeal doubles the hand's
scores. If another Joker appears, another redeal may be requested and the
multiplier increases again.

Under this variant, a successful zero bid still scores only 50 points and is
not multiplied.

### Hist penalty

Some groups apply a penalty called a **hist** when a player bids at least one
trick but wins none:

- Sets 1 and 3: `-200` points
- Sets 2 and 4: `-500` points

The term comes from Georgian *hishti* (ხიშტი), meaning "bayonet."

### Stronger perfect-set bonus

Some groups award the ordinary perfect-set bonus and also erase every other
player's highest hand score from that set.

### High Joker versus trump

Some groups rule that a high Joker led to a trick always wins, even if it names
a non-trump suit and another player is forced to play trump. This differs from
the baseline rule used in this document.

### Different player counts

The game is best known as a four-player game, but the following structures are
documented:

| Players | Sets 1 and 3 | Sets 2 and 4 |
| ---: | --- | --- |
| 3 | Increase 1–11, then decrease 11–1 | 3 hands of 12 cards |
| 5 | Increase 1–6, then decrease 6–1 | 5 hands of 7 cards |
| 6 | Increase 1–5, then decrease 5–1 | 6 hands of 6 cards |

The last-bidder forbidden-bid rule, ordinary play rules, Joker rules, and scoring
still apply.

### Only 9s

Some groups play a shortened **Only 9s** format. All four sets contain four
nine-card hands, producing a 16-hand game:

`4 × 9, 4 × 9, 4 × 9, 4 × 9`

Dealer rotation, bidding, trick play, scoring, and set bonuses otherwise work
normally.

## Baseline App Decisions

For an unambiguous initial implementation, use these decisions:

1. Four individual players.
2. A 36-card deck with printed Jokers replacing the black sixes.
3. The 24-hand structure described above.
4. In nine-card hands, no card is exposed and the dealer announces trump or no
   trump.
5. In shorter hands, a Joker trump indicator means no trump.
6. The dealer cannot make the total bids equal the number of available tricks.
7. Players must follow suit, then trump if void, except that a Joker is always
   legal.
8. A trump can beat a high Joker only in the documented high-Joker-lead
   exception.
9. Standard scoring and the ordinary perfect-set bonus.
10. No hist penalty, redeal multiplier, score erasure, or tie-breaker.

## Sources

- [Pagat: Joker](https://www.pagat.com/exact/joker.html) — the primary,
  Georgia-specific source used for the baseline rules, detailed Joker
  behavior, scoring, and variants.
- [Group Games 101: Joker Rules](https://groupgames101.com/joker-rules/) —
  corroborates the broad game structure, bidding, and scoring, but conflicts
  on which colored sixes are replaced and is less precise about trick play.
- [Joker - Online Game, App Store](https://apps.apple.com/us/app/joker-online-game/id1109734625)
  — corroborates that Joker is a popular Georgian game and that a commercial
  implementation exists.
- [MyGame.ge](https://mygame.ge/) — Georgian source describing Joker as a
  widely played national card game centered on predicting and fulfilling trick
  bids.

Research completed June 7, 2026.
