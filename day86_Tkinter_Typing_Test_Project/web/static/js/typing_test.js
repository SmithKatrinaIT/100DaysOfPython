/*
 * Browser version of the Typing Speed Test.
 * The pieces mirror the desktop (Tkinter) package one folder up, for reference only:
 *   TypingStats  -> typing_test/scoring.py
 *   Countdown    -> typing_test/timer.py
 *   WordDisplay  -> typing_test/ui/word_display.py
 *   ScoreStore   -> typing_test/score_store.py (saved in the browser instead of a file)
 *   TypingTestApp -> typing_test/app.py
 */
(function () {
  "use strict";

  const CONFIG = window.TYPING_TEST_CONFIG;
  const CHARS_PER_WORD = 5; // WPM formula only: every 5 correct characters count as one "word"

  // --- Scoring (same formulas as scoring.py) ---

  function perMinute(count, elapsedSeconds) {
    if (elapsedSeconds <= 0) return 0;
    return Math.round(count / (elapsedSeconds / 60));
  }

  class TypingStats {
    constructor() {
      this.correctChars = 0;
      this.totalTypedChars = 0;
      this.wordsAttempted = 0;
      this.mistakes = []; // [expected, typed]
    }

    recordWord(typed, expected) {
      this.wordsAttempted += 1;
      this.totalTypedChars += typed.length + 1; // +1 counts the space
      if (typed === expected) {
        this.correctChars += expected.length + 1; // +1 counts the space
        return true;
      }
      this.mistakes.push([expected, typed]);
      return false;
    }

    correctedCpm(elapsed) { return perMinute(this.correctChars, elapsed); }
    wpm(elapsed) { return perMinute(this.correctChars / CHARS_PER_WORD, elapsed); }
    rawCpm(elapsed) { return perMinute(this.totalTypedChars, elapsed); }

    accuracy() {
      if (this.totalTypedChars === 0) return 0;
      return Math.round((this.correctChars / this.totalTypedChars) * 100);
    }

    result(elapsed, timeUp) {
      return {
        correctedCpm: this.correctedCpm(elapsed),
        wpm: this.wpm(elapsed),
        rawCpm: this.rawCpm(elapsed),
        accuracy: this.accuracy(),
        wordsAttempted: this.wordsAttempted,
        mistakes: this.mistakes.slice(),
        timeUp: timeUp,
      };
    }
  }

  // --- One-second countdown (same behavior as timer.py) ---

  class Countdown {
    constructor(duration, onTick, onFinish) {
      this.duration = duration;
      this.remaining = duration;
      this.onTick = onTick;
      this.onFinish = onFinish;
      this.timeoutId = null;
    }

    get elapsedSeconds() { return this.duration - this.remaining; }

    start() { // starts or resumes; the first tick comes one second from now
      this.stop();
      this.timeoutId = setTimeout(() => this.tick(), 1000);
    }

    stop() { // used for pause; keeps the time left
      if (this.timeoutId !== null) {
        clearTimeout(this.timeoutId);
        this.timeoutId = null;
      }
    }

    reset() {
      this.stop();
      this.remaining = this.duration;
    }

    tick() {
      this.timeoutId = null;
      this.remaining -= 1;
      this.onTick(this.remaining);
      if (this.remaining <= 0) {
        this.onFinish();
      } else {
        this.timeoutId = setTimeout(() => this.tick(), 1000);
      }
    }
  }

  // --- Word display: one <span class="word"> per word, one <span class="char"> per letter ---

  class WordDisplay {
    constructor(element) {
      this.el = element;
      this.words = [];
      this.wordEls = [];
      this.currentEl = null;
    }

    load(words) {
      this.words = words.slice();
      this.wordEls = [];
      this.currentEl = null;
      this.el.classList.remove("masked");
      this.el.replaceChildren();

      for (const word of this.words) {
        const wordEl = document.createElement("span");
        wordEl.className = "word";
        for (const ch of word) {
          const charEl = document.createElement("span");
          charEl.className = "char";
          charEl.textContent = ch; // textContent, never innerHTML
          wordEl.appendChild(charEl);
        }
        this.el.appendChild(wordEl);
        this.el.appendChild(document.createTextNode(" ")); // lets lines wrap between words
        this.wordEls.push(wordEl);
      }

      this.el.scrollTop = 0;
      this.highlight(0);
    }

    highlight(index) {
      this.clearHighlight();
      const wordEl = this.wordEls[index];
      if (!wordEl) return;
      wordEl.classList.add("current");
      this.currentEl = wordEl;
      this.scrollTo(wordEl);
    }

    clearHighlight() {
      if (this.currentEl) this.currentEl.classList.remove("current");
      this.currentEl = null;
    }

    scrollTo(wordEl) {
      // When the current word is outside the visible lines, scroll so its line is at the top
      const style = getComputedStyle(this.el);
      const paddingTop = parseFloat(style.paddingTop) || 0;
      const paddingBottom = parseFloat(style.paddingBottom) || 0;
      const top = wordEl.offsetTop;
      const bottom = top + wordEl.offsetHeight;
      const visibleTop = this.el.scrollTop + paddingTop;
      const visibleBottom = this.el.scrollTop + this.el.clientHeight - paddingBottom;
      if (top < visibleTop || bottom > visibleBottom) {
        this.el.scrollTop = top - paddingTop;
      }
    }

    showTypedChars(index, typed) {
      const expected = this.words[index];
      const charEls = this.wordEls[index].children;
      for (let i = 0; i < charEls.length; i++) {
        charEls[i].classList.remove("correct", "wrong");
        if (i < typed.length) {
          charEls[i].classList.add(typed[i] === expected[i] ? "correct" : "wrong");
        }
      }
    }

    markWord(index, correct) {
      for (const charEl of this.wordEls[index].children) {
        charEl.classList.remove("correct", "wrong");
        charEl.classList.add(correct ? "correct" : "wrong");
      }
    }

    mask() { // hide the words behind dots of the same length
      this.el.classList.add("masked");
      for (const wordEl of this.wordEls) {
        for (const charEl of wordEl.children) charEl.textContent = "•";
      }
    }

    unmask() {
      this.wordEls.forEach((wordEl, i) => {
        const word = this.words[i];
        Array.from(wordEl.children).forEach((charEl, j) => { charEl.textContent = word[j]; });
      });
      this.el.classList.remove("masked");
      if (this.currentEl) this.scrollTo(this.currentEl);
    }
  }

  // --- Score history, kept in this browser (a server file would mix everyone's scores) ---

  const ScoreStore = {
    key: "typingSpeedTestScores",

    load() {
      try {
        const data = JSON.parse(localStorage.getItem(this.key) || "[]");
        return Array.isArray(data) ? data : [];
      } catch (err) {
        return []; // storage disabled (private mode) or corrupted
      }
    },

    add(cpm, wpm, accuracy) {
      const scores = this.load();
      scores.push({ timestamp: new Date().toISOString(), cpm: cpm, wpm: wpm, accuracy: accuracy });
      try {
        localStorage.setItem(this.key, JSON.stringify(scores));
      } catch (err) {
        /* storage full or disabled: the test still works, the score just isn't kept */
      }
    },
  };

  // --- The app: wires the pieces to the page and handles events ---

  class TypingTestApp {
    constructor() {
      this.dom = {
        container: document.getElementById("container"),
        statsBar: document.getElementById("stats-bar"),
        cpm: document.getElementById("cpm"),
        wpm: document.getElementById("wpm"),
        timeLeft: document.getElementById("time-left"),
        pauseBtn: document.getElementById("pause-btn"),
        entry: document.getElementById("type-entry"),
        restartBtn: document.getElementById("restart-btn"),
        overlay: document.getElementById("results-overlay"),
        againBtn: document.getElementById("again-btn"),
        closeBtn: document.getElementById("close-btn"),
      };

      this.wordDisplay = new WordDisplay(document.getElementById("word-display"));
      this.countdown = new Countdown(CONFIG.duration, (r) => this.onTick(r), () => this.finishTest());
      this.stats = new TypingStats();
      this.testStarted = false;
      this.isPaused = false;
      this.currentWordIndex = 0;
      this.sessionBestCpm = 0;
      this.loadRequestId = 0;

      this.dom.entry.addEventListener("input", () => this.onInput());
      this.dom.pauseBtn.addEventListener("click", () => this.togglePause());
      this.dom.restartBtn.addEventListener("click", () => this.restartTest());
      this.dom.againBtn.addEventListener("click", () => this.restartTest());
      // Closing the results returns to the launch state, same as a restart
      this.dom.closeBtn.addEventListener("click", () => this.restartTest());
      this.wordDisplay.el.addEventListener("click", () => this.dom.entry.focus());
      window.addEventListener("resize", () => this.positionOverlay());

      this.wordDisplay.load(CONFIG.initialWords);
      this.dom.entry.focus();
    }

    // --- Typing ---

    onInput() {
      if (this.isPaused || this.dom.entry.disabled) return;
      const value = this.dom.entry.value;

      if (!value.includes(" ")) {
        if (!this.testStarted && value.length > 0) this.startTest();
        if (this.testStarted) this.showLiveFeedback(value);
        return;
      }

      // A space submits the word. Handling it here (not on keydown) also works with
      // phone keyboards and with pasted text containing several words.
      if (!this.testStarted) {
        if (value.trim() === "") { // space as the very first key does nothing
          this.dom.entry.value = "";
          return;
        }
        this.startTest();
      }

      const parts = value.split(" ");
      const unfinished = parts.pop();
      for (const part of parts) {
        if (!this.testStarted) break; // the words ran out
        if (part !== "") this.submitWord(part);
      }

      this.dom.entry.value = this.testStarted ? unfinished : "";
      this.setEntryError(false);
      if (this.testStarted && unfinished) this.showLiveFeedback(unfinished);
    }

    showLiveFeedback(typed) {
      if (this.currentWordIndex >= this.wordDisplay.words.length) return;
      const expected = this.wordDisplay.words[this.currentWordIndex];
      this.wordDisplay.showTypedChars(this.currentWordIndex, typed);
      // Turn the entry red when the typed text no longer matches the start of the word
      this.setEntryError(!expected.startsWith(typed));
    }

    submitWord(typed) {
      const words = this.wordDisplay.words;
      if (this.countdown.remaining <= 0 || this.currentWordIndex >= words.length) return;

      const correct = this.stats.recordWord(typed, words[this.currentWordIndex]);
      this.wordDisplay.markWord(this.currentWordIndex, correct);

      this.currentWordIndex += 1;
      this.updateLiveMetrics();

      if (this.currentWordIndex < words.length) {
        this.wordDisplay.highlight(this.currentWordIndex);
      } else {
        this.finishTest();
      }
    }

    setEntryError(isError) {
      this.dom.entry.classList.toggle("error", isError);
    }

    // --- Timer & metrics ---

    startTest() {
      this.testStarted = true;
      this.dom.pauseBtn.disabled = false;
      this.countdown.start();
    }

    onTick(remaining) {
      this.dom.timeLeft.textContent = String(remaining);
      this.updateLiveMetrics();
    }

    updateLiveMetrics() {
      const elapsed = this.countdown.elapsedSeconds;
      if (elapsed > 0) {
        this.setMetrics(this.stats.correctedCpm(elapsed), this.stats.wpm(elapsed));
      }
    }

    setMetrics(cpm, wpm) {
      this.dom.cpm.textContent = String(cpm);
      this.dom.wpm.textContent = String(wpm);
    }

    // --- Pause / finish / restart ---

    togglePause() {
      if (!this.testStarted) return;
      const btn = this.dom.pauseBtn;

      if (!this.isPaused) {
        this.isPaused = true;
        this.countdown.stop();
        this.dom.entry.disabled = true;
        btn.textContent = "Resume";
        btn.className = "btn btn-success";
        this.wordDisplay.mask();
      } else {
        this.isPaused = false;
        this.dom.entry.disabled = false;
        this.dom.entry.focus();
        btn.textContent = "Pause";
        btn.className = "btn btn-warning";
        this.wordDisplay.unmask();
        this.countdown.start();
      }
    }

    finishTest() {
      this.testStarted = false;
      this.countdown.stop(); // needed when the words run out before the time does
      this.dom.entry.disabled = true;
      this.wordDisplay.clearHighlight();
      this.dom.pauseBtn.disabled = true;
      this.dom.pauseBtn.hidden = true; // nothing to pause on the results screen

      const result = this.stats.result(this.countdown.elapsedSeconds, this.countdown.remaining <= 0);
      this.setMetrics(result.correctedCpm, result.wpm);
      this.sessionBestCpm = Math.max(this.sessionBestCpm, result.correctedCpm);
      ScoreStore.add(result.correctedCpm, result.wpm, result.accuracy);

      this.showResults(result);
    }

    showResults(result) {
      const set = (id, text) => { document.getElementById(id).textContent = text; };

      set("results-heading", result.timeUp
        ? "Time's Up! Here are your final results:"
        : "Test stopped. Here are your final results:");
      set("results-cpm", `${result.correctedCpm} Characters Per Minute`);
      set("results-wpm", `(${result.wpm} Words Per Minute)`);
      set("results-best", `Your Session Best: ${this.sessionBestCpm} Characters Per Minute`);
      set("results-summary",
        `In reality, you typed ${result.rawCpm} Characters Per Minute, ` +
        `but you made ${result.mistakes.length} mistake(s) (out of ${result.wordsAttempted} words), ` +
        "which were not counted in your corrected score.");
      set("results-mistakes-heading", result.mistakes.length ? "Your mistakes were:" : "No mistakes—clean run!");

      const list = document.getElementById("results-mistakes");
      list.replaceChildren();
      for (const [expected, typed] of result.mistakes) {
        const item = document.createElement("li");
        item.textContent = `Instead of "${expected}", you typed "${typed}".`;
        list.appendChild(item);
      }
      list.hidden = result.mistakes.length === 0;

      this.dom.overlay.hidden = false;
      this.positionOverlay();
      // Don't move focus to a button here: the user is usually still typing when the
      // test ends, and a space on a focused button would click it and skip the results.
      if (document.activeElement instanceof HTMLElement) document.activeElement.blur();
    }

    positionOverlay() {
      // Cover everything below the stats bar, like the desktop overlay
      if (this.dom.overlay.hidden) return;
      const bar = this.dom.statsBar;
      this.dom.overlay.style.top = `${bar.offsetTop + bar.offsetHeight + 12}px`;
    }

    restartTest() {
      this.dom.overlay.hidden = true;
      this.countdown.reset();
      this.testStarted = false;
      this.isPaused = false;
      this.currentWordIndex = 0;
      this.stats = new TypingStats();

      this.setMetrics(0, 0);
      this.dom.timeLeft.textContent = String(CONFIG.duration);
      this.dom.pauseBtn.textContent = "Pause";
      this.dom.pauseBtn.className = "btn btn-warning";
      this.dom.pauseBtn.disabled = true;
      this.dom.pauseBtn.hidden = false;

      this.dom.entry.value = "";
      this.setEntryError(false);
      this.loadNewWords();
    }

    async loadNewWords() {
      // Keep the entry disabled until the new words arrive, so typing can't hit the old list
      const requestId = ++this.loadRequestId;
      this.dom.entry.disabled = true;
      let words;
      try {
        const response = await fetch(`${CONFIG.wordsUrl}?count=${CONFIG.wordCount}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        words = (await response.json()).words;
      } catch (err) {
        // Server unreachable: reuse the current words in a new order so the test still works
        words = this.wordDisplay.words.slice().sort(() => Math.random() - 0.5);
      }
      if (requestId !== this.loadRequestId) return; // a newer Restart replaced this one

      this.wordDisplay.load(words);
      this.dom.entry.disabled = false;
      this.dom.entry.focus();
    }
  }

  new TypingTestApp();
})();
