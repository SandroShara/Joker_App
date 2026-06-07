# Design Research Applied to Georgian Joker

## Sources

The following legally available, full-text sources are stored beside this file:

- **Applying Game Design Principles to Graphical User Interfaces**  
  Linus Nilsson and Kim Persson, Blekinge Institute of Technology, 2021.  
  Source: <https://www.diva-portal.org/smash/get/diva2:1581085/FULLTEXT01.pdf>
- **GUI Design for Android Apps**  
  Ryan Cohen and Tao Wang, Apress/Springer, 2014.  
  Source: <https://link.springer.com/content/pdf/10.1007/978-1-4842-0382-8.pdf>
- **The User Experience of Settings Menus in Video Games**  
  Andrew Frederick Spieler, Drexel University, 2023.  
  Source: <https://researchdiscovery.drexel.edu/view/pdfCoverPage?download=true&filePid=13448738970004721&instCode=01DRXU_INST>

## Core Principles

### 1. Make the next action visible

A player should immediately know the current phase, whose turn it is, what can be
done, and what will happen next. Important state should remain visible rather
than relying on memory.

**Applied:** persistent phase/status panel, highlighted active player, trump
panel, recent-play feed, and visible bid/trick counts.

### 2. Use constraints to prevent mistakes

Interfaces should expose valid actions and visually suppress invalid actions.
Constraints teach the rules while reducing errors.

**Applied:** legal cards lift and receive a gold outline; illegal cards dim on
the human player's turn; forbidden final bids remain visible but disabled.

### 3. Give immediate and persistent feedback

Every meaningful input needs an understandable response. In a card game,
important actions also need enough screen time to be perceived.

**Applied:** paced AI actions and trick resolution, a recent-play feed, hover
feedback, turn highlighting, and explicit trick-winner pauses.

### 4. Keep interaction patterns consistent

Stable colors, positions, wording, and control behavior reduce the learning
burden. Familiar conventions should be used unless there is a strong reason
not to.

**Applied:** gold consistently means actionable/active, muted gray means
secondary/disabled, controls remain in fixed regions, and suits keep standard
red/black coloring.

### 5. Make controls clearly afford interaction

Clickable items must look clickable and be large enough to acquire quickly.
Mobile-oriented design also requires generous targets and spacing.

**Applied:** larger bid/trump controls, expanded card hit regions, raised legal
cards, strong hover states, and labeled header buttons.

### 6. Add game feel without sacrificing usability

Game-oriented interfaces can feel more engaging through polish, motion,
context, and visual response, but research shows that excessive stylization can
reduce usability.

**Applied:** a restrained card-table presentation, depth and active-player
glow, paced play, and card movement cues while retaining straightforward
controls and readable text.

### 7. Centralize settings and support flexibility

Settings should have a predictable central home, consistent navigation, and
enough flexibility for different players without scattering options through
the play screen.

**Applied:** New Game is the central match-configuration hub for mode, teams,
scoring, AI, pacing, and card design. Frequently adjusted controls remain
available in the header.

### 8. Design responsively rather than merely scaling

Desktop layouts do not port directly to phones. Text, controls, and information
hierarchy must remain readable while regions rearrange for narrower screens.

**Applied now:** scalable table geometry, large primary controls, and compact
information panels. A later mobile port should replace fixed desktop regions
with responsive layouts and context-sensitive controls.

## Design Direction

The intended experience is a readable, deliberate card table:

- The center is reserved for cards and trick comprehension.
- The bottom is reserved for the player's hand and immediate decision.
- Persistent context sits at the edges.
- Gold identifies the current action.
- Animation and delays clarify play rather than merely decorate it.
- Advanced configuration stays in the New Game dialog.

Future improvements should preserve these priorities: comprehension first,
then atmosphere and polish.
