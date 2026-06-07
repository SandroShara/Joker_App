const SUIT_LABELS = {
  H: "♥",
  D: "♦",
  C: "♣",
  S: "♠",
};

const SUIT_NAMES = {
  H: "Hearts",
  D: "Diamonds",
  C: "Clubs",
  S: "Spades",
};

const PHASE_LABELS = {
  trump_selection: "Declare Trump",
  bidding: "Bidding",
  playing: "Playing",
  trick_pause: "Trick Complete",
  complete: "Hand Complete",
  game_over: "Match Complete",
};

const AUTO_DELAYS = {
  trump_selection: 550,
  bidding: 550,
  playing: 850,
  trick_pause: 1350,
};

let state = null;
let autoTimer = null;

const els = {
  matchMeta: document.querySelector("#matchMeta"),
  difficultySelect: document.querySelector("#difficultySelect"),
  newGameButton: document.querySelector("#newGameButton"),
  newGameDialog: document.querySelector("#newGameDialog"),
  newGameForm: document.querySelector("#newGameForm"),
  cancelDialogButton: document.querySelector("#cancelDialogButton"),
  jokerDialog: document.querySelector("#jokerDialog"),
  jokerForm: document.querySelector("#jokerForm"),
  jokerSuitLabel: document.querySelector("#jokerSuitLabel"),
  cancelJokerButton: document.querySelector("#cancelJokerButton"),
  scoreList: document.querySelector("#scoreList"),
  teamScores: document.querySelector("#teamScores"),
  historyList: document.querySelector("#historyList"),
  trumpCard: document.querySelector("#trumpCard"),
  trickArea: document.querySelector("#trickArea"),
  phaseLabel: document.querySelector("#phaseLabel"),
  message: document.querySelector("#message"),
  actionPanel: document.querySelector("#actionPanel"),
  humanHand: document.querySelector("#humanHand"),
  seats: [
    document.querySelector("#seat0"),
    document.querySelector("#seat1"),
    document.querySelector("#seat2"),
    document.querySelector("#seat3"),
  ],
};

function savedSessionId() {
  return window.localStorage.getItem("jokerSessionId");
}

function setSavedSessionId(sessionId) {
  window.localStorage.setItem("jokerSessionId", sessionId);
}

async function api(path, payload = {}) {
  const response = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Request failed");
  }
  state = data;
  setSavedSessionId(state.sessionId);
  render();
  return data;
}

async function restoreOrStart() {
  const sessionId = savedSessionId();
  if (sessionId) {
    try {
      const response = await fetch(`/api/state?sessionId=${encodeURIComponent(sessionId)}`);
      if (response.ok) {
        state = await response.json();
        render();
        return;
      }
    } catch (_error) {
      // A stale browser session simply starts a new in-memory game.
    }
  }
  await startNewGame(defaultGameOptions());
}

function defaultGameOptions() {
  return {
    difficulty: "normal",
    config: {
      mode: "standard",
      pairs: false,
      xistiPenalty: 200,
      perfectSetBonus: true,
      trumplessBias: true,
    },
  };
}

async function startNewGame(options) {
  await api("/api/new", options);
}

function render() {
  if (!state) {
    return;
  }
  clearTimeout(autoTimer);
  renderTopbar();
  renderSeats();
  renderScores();
  renderHistory();
  renderTrump();
  renderTrick();
  renderStatus();
  renderHand();
  scheduleAutomation();
}

function renderTopbar() {
  els.matchMeta.textContent = [
    state.config.modeLabel,
    `Set ${state.setNumber}`,
    `Hand ${state.handNumber} of ${state.totalHands}`,
    `${state.handSize} card${state.handSize === 1 ? "" : "s"}`,
  ].join("  •  ");
  els.difficultySelect.value = state.difficulty;
}

function renderSeats() {
  state.players.forEach((player) => {
    const seat = els.seats[player.index];
    seat.classList.toggle("active", player.active);
    seat.innerHTML = `
      <div class="seat-name">
        <span>${player.name}</span>
        ${player.dealer ? '<span class="dealer-dot">D</span>' : ""}
      </div>
      <div class="seat-stats">
        Bid ${formatBid(player.bid)} &nbsp; Won ${player.tricks} &nbsp; ${player.score} pts
      </div>
      ${player.index === 0 ? "" : renderMiniCards(player.handCount)}
    `;
  });
}

function renderMiniCards(count) {
  const cards = Array.from({ length: count }, () => '<span class="mini-card"></span>').join("");
  return `<div class="mini-card-row">${cards}</div>`;
}

function renderScores() {
  els.scoreList.innerHTML = state.players
    .map((player) => `
      <div class="score-row ${player.active ? "active" : ""}">
        <div>
          <strong>${player.name}</strong>
          <span>Bid ${formatBid(player.bid)} · Tricks ${player.tricks}</span>
        </div>
        <div class="score-value">${player.score}</div>
      </div>
    `)
    .join("");

  if (state.teamScores) {
    els.teamScores.hidden = false;
    els.teamScores.textContent = `Team Gold ${state.teamScores[0]} · Team Blue ${state.teamScores[1]}`;
  } else {
    els.teamScores.hidden = true;
  }
}

function renderHistory() {
  if (!state.recentHands.length) {
    els.historyList.innerHTML = '<div class="empty-state">Completed hands will appear here.</div>';
    return;
  }
  els.historyList.innerHTML = state.recentHands
    .slice()
    .reverse()
    .map((hand) => `
      <div class="history-item">
        <b>Hand ${hand.hand_number}</b> · ${hand.hand_size} cards · Dealer ${hand.dealerName}<br>
        Bids ${hand.bids.join("-")} · Tricks ${hand.tricks.join("-")}<br>
        Scores ${hand.scores.map(formatSigned).join("  ")}
      </div>
    `)
    .join("");
}

function renderTrump() {
  const trumpLabel = state.trump ? `${SUIT_LABELS[state.trump]} Trump` : "No Trump";
  if (state.trumpIndicator) {
    els.trumpCard.innerHTML = `
      <div>Trump Card</div>
      ${cardImage(state.trumpIndicator)}
      <div>${trumpLabel}</div>
    `;
  } else {
    els.trumpCard.innerHTML = `
      <div>Trump</div>
      <div class="card-back">${state.phase === "trump_selection" ? "?" : (state.trump ? SUIT_LABELS[state.trump] : "NT")}</div>
      <div>${state.phase === "trump_selection" ? "Declared by dealer" : trumpLabel}</div>
    `;
  }
}

function renderTrick() {
  if (!state.trick.length) {
    els.trickArea.innerHTML = '<div class="empty-state">Current trick</div>';
    return;
  }
  els.trickArea.innerHTML = state.trick
    .map((play) => `
      <div class="played-card">
        ${cardImage(play)}
        <span>${state.players[play.player].name}<br>${play.playLabel}</span>
      </div>
    `)
    .join("");
}

function renderStatus() {
  els.phaseLabel.textContent = PHASE_LABELS[state.phase] || state.phase;
  els.message.textContent = state.message;
  els.actionPanel.innerHTML = "";

  if (state.legalTrumps.length) {
    [
      [null, "NT"],
      ["H", "♥"],
      ["D", "♦"],
      ["C", "♣"],
      ["S", "♠"],
    ].forEach(([value, label]) => {
      const button = actionButton(label, () => api("/api/trump", withSession({ trump: value })));
      els.actionPanel.append(button);
    });
    return;
  }

  if (state.phase === "bidding" && state.currentPlayer === 0) {
    const legal = new Set(state.legalBids);
    for (let bid = 0; bid <= state.handSize; bid += 1) {
      const button = actionButton(String(bid), () => api("/api/bid", withSession({ bid })));
      button.disabled = !legal.has(bid);
      els.actionPanel.append(button);
    }
    return;
  }

  if (state.phase === "complete") {
    els.actionPanel.append(actionButton("Next hand", () => api("/api/advance-hand", withSession())));
    return;
  }

  if (state.phase === "game_over") {
    els.actionPanel.append(actionButton("New game", () => els.newGameDialog.showModal()));
    return;
  }

  const hint = document.createElement("span");
  hint.className = "empty-state";
  hint.textContent = state.currentPlayer === 0 ? "Choose a highlighted card." : "AI players are thinking.";
  els.actionPanel.append(hint);
}

function renderHand() {
  if (!state.humanHand.length) {
    els.humanHand.innerHTML = '<div class="empty-state">No cards in hand.</div>';
    return;
  }
  els.humanHand.innerHTML = "";
  state.humanHand.forEach((card) => {
    const legal = state.legalCards[card.id];
    const button = document.createElement("button");
    button.type = "button";
    button.className = `card-button ${legal ? "legal" : ""}`;
    button.disabled = !legal;
    button.setAttribute("aria-label", card.label);
    button.innerHTML = cardImage(card);
    button.addEventListener("click", () => {
      if (!legal) {
        return;
      }
      if (legal.needsJokerChoice) {
        openJokerDialog(card, legal);
      } else {
        api("/api/play", withSession({ card: card.id }));
      }
    });
    els.humanHand.append(button);
  });
}

function scheduleAutomation() {
  if (!state) {
    return;
  }
  if (state.phase === "trick_pause") {
    autoTimer = setTimeout(() => api("/api/resolve-trick", withSession()), AUTO_DELAYS.trick_pause);
    return;
  }
  if (state.currentPlayer !== 0 && ["trump_selection", "bidding", "playing"].includes(state.phase)) {
    autoTimer = setTimeout(() => api("/api/step-ai", withSession()), AUTO_DELAYS[state.phase]);
  }
}

function openJokerDialog(card, legal) {
  els.jokerForm.elements.card.value = card.id;
  els.jokerSuitLabel.hidden = !legal.needsDeclaredSuit;
  els.jokerDialog.showModal();
}

function actionButton(label, onClick) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = label;
  button.addEventListener("click", onClick);
  return button;
}

function cardImage(card) {
  return `<img class="card" src="${card.image}" alt="${card.label || card.playLabel}">`;
}

function formatBid(value) {
  return value === null || value === undefined ? "–" : value;
}

function formatSigned(value) {
  return value > 0 ? `+${value}` : String(value);
}

function withSession(payload = {}) {
  return { sessionId: state.sessionId, ...payload };
}

els.newGameButton.addEventListener("click", () => {
  els.newGameForm.elements.mode.value = state?.config.mode || "standard";
  els.newGameForm.elements.difficulty.value = state?.difficulty || "normal";
  els.newGameForm.elements.xistiPenalty.value = state?.config.xistiPenalty ?? 200;
  els.newGameForm.elements.pairs.checked = Boolean(state?.config.pairs);
  els.newGameForm.elements.perfectSetBonus.checked = state?.config.perfectSetBonus ?? true;
  els.newGameForm.elements.trumplessBias.checked = state?.config.trumplessBias ?? true;
  els.newGameDialog.showModal();
});

els.cancelDialogButton.addEventListener("click", () => els.newGameDialog.close());
els.cancelJokerButton.addEventListener("click", () => els.jokerDialog.close());

els.newGameForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = new FormData(els.newGameForm);
  els.newGameDialog.close();
  await startNewGame({
    difficulty: String(form.get("difficulty")),
    config: {
      mode: String(form.get("mode")),
      pairs: form.has("pairs"),
      xistiPenalty: Number(form.get("xistiPenalty")) || 0,
      perfectSetBonus: form.has("perfectSetBonus"),
      trumplessBias: form.has("trumplessBias"),
    },
  });
});

els.jokerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = new FormData(els.jokerForm);
  const payload = {
    card: String(form.get("card")),
    jokerHigh: form.get("jokerHigh") === "true",
  };
  if (!els.jokerSuitLabel.hidden) {
    payload.declaredSuit = String(form.get("declaredSuit"));
  }
  els.jokerDialog.close();
  await api("/api/play", withSession(payload));
});

els.difficultySelect.addEventListener("change", () => {
  api("/api/difficulty", withSession({ difficulty: els.difficultySelect.value }));
});

restoreOrStart().catch((error) => {
  els.message.textContent = error.message;
});
