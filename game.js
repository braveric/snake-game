/**
 * Snake — dependency-free, no build step.
 * The game core is a set of pure functions: state in, new state out.
 * Only the thin shell at the bottom touches the DOM, timers and storage.
 */
(() => {
  "use strict";

  // ---------------------------------------------------------------- config --

  const CONFIG = Object.freeze({
    cols: 20,
    rows: 20,
    startLength: 4,
    foodPerLevel: 4,
    baseTickMs: 150,
    minTickMs: 70,
    tickStepMs: 7,
    storageKey: "snake.best",
  });

  const DIRECTIONS = Object.freeze({
    up: Object.freeze({ x: 0, y: -1 }),
    down: Object.freeze({ x: 0, y: 1 }),
    left: Object.freeze({ x: -1, y: 0 }),
    right: Object.freeze({ x: 1, y: 0 }),
  });

  const STATUS = Object.freeze({
    ready: "ready",
    running: "running",
    paused: "paused",
    over: "over",
  });

  // ------------------------------------------------------------- pure core --

  const samePoint = (a, b) => a.x === b.x && a.y === b.y;

  const isOpposite = (a, b) => a.x + b.x === 0 && a.y + b.y === 0;

  const inBounds = ({ x, y }) => x >= 0 && y >= 0 && x < CONFIG.cols && y < CONFIG.rows;

  const translate = (point, dir) => ({ x: point.x + dir.x, y: point.y + dir.y });

  const levelOf = (score) => 1 + Math.floor(score / CONFIG.foodPerLevel);

  const tickMsOf = (score) =>
    Math.max(CONFIG.minTickMs, CONFIG.baseTickMs - (levelOf(score) - 1) * CONFIG.tickStepMs);

  const allCells = () =>
    Array.from({ length: CONFIG.cols * CONFIG.rows }, (_, i) => ({
      x: i % CONFIG.cols,
      y: Math.floor(i / CONFIG.cols),
    }));

  const spawnFood = (snake, random = Math.random) => {
    const free = allCells().filter((cell) => !snake.some((part) => samePoint(part, cell)));
    return free.length === 0 ? null : free[Math.floor(random() * free.length)];
  };

  const initialSnake = () => {
    const y = Math.floor(CONFIG.rows / 2);
    const x = Math.floor(CONFIG.cols / 3);
    return Array.from({ length: CONFIG.startLength }, (_, i) => ({ x: x - i, y }));
  };

  const createState = (best = 0, random = Math.random) => {
    const snake = initialSnake();
    return Object.freeze({
      status: STATUS.ready,
      snake,
      prevSnake: snake,
      direction: DIRECTIONS.right,
      queue: [],
      food: spawnFood(snake, random),
      score: 0,
      best,
      bestAtStart: best,
      ate: false,
    });
  };

  /**
   * Takes the first queued turn that is not a 180° reversal and keeps the rest
   * of the queue for later ticks, so a fast two-turn flick is never swallowed.
   */
  const resolveDirection = (state) => {
    const index = state.queue.findIndex((dir) => !isOpposite(dir, state.direction));
    return index === -1
      ? { direction: state.direction, queue: [] }
      : { direction: state.queue[index], queue: state.queue.slice(index + 1) };
  };

  const advance = (state) => {
    if (state.status !== STATUS.running) return state;

    const { direction, queue } = resolveDirection(state);
    const head = translate(state.snake[0], direction);
    const eats = state.food !== null && samePoint(head, state.food);
    const body = eats ? state.snake : state.snake.slice(0, -1);
    const crashed = !inBounds(head) || body.some((part) => samePoint(part, head));

    if (crashed) {
      return Object.freeze({
        ...state,
        status: STATUS.over,
        direction,
        queue: [],
        prevSnake: state.snake,
        ate: false,
        best: Math.max(state.best, state.score),
      });
    }

    const snake = [head, ...body];
    const score = eats ? state.score + 1 : state.score;
    const food = eats ? spawnFood(snake) : state.food;

    return Object.freeze({
      ...state,
      snake,
      prevSnake: state.snake,
      direction,
      queue,
      food,
      score,
      best: Math.max(state.best, score),
      ate: eats,
      status: food === null ? STATUS.over : STATUS.running,
    });
  };

  const withStatus = (state, status) => Object.freeze({ ...state, status });

  const steer = (state, name) => {
    const dir = DIRECTIONS[name];
    if (!dir) return state;
    if (state.status === STATUS.over) return state;
    // Steering out of "ready" starts the run immediately — feels responsive.
    const started = state.status === STATUS.ready ? withStatus(state, STATUS.running) : state;
    if (started.status !== STATUS.running) return started;
    return Object.freeze({ ...started, queue: [...started.queue, dir].slice(-2) });
  };

  const togglePause = (state) => {
    if (state.status === STATUS.ready) return withStatus(state, STATUS.running);
    if (state.status === STATUS.running) return withStatus(state, STATUS.paused);
    if (state.status === STATUS.paused) return withStatus(state, STATUS.running);
    return withStatus(createState(state.best), STATUS.running);
  };

  const restart = (state) => withStatus(createState(state.best), STATUS.running);

  const reduce = (state, action) => {
    switch (action.type) {
      case "tick":
        return advance(state);
      case "steer":
        return steer(state, action.direction);
      case "toggle":
        return togglePause(state);
      case "restart":
        return restart(state);
      case "pause":
        return state.status === STATUS.running ? withStatus(state, STATUS.paused) : state;
      default:
        return state;
    }
  };

  // --------------------------------------------------------------- drawing --

  const THEME = Object.freeze({
    boardA: "#0a1024",
    boardB: "#070c1c",
    grid: "rgba(255, 255, 255, 0.035)",
    headA: "#9dffc8",
    headB: "#3fd48a",
    bodyA: "#54d896",
    bodyB: "#2f8ee0",
    food: "#ff6b6b",
    foodGlow: "rgba(255, 107, 107, 0.35)",
    eye: "#06210f",
  });

  const lerp = (a, b, t) => a + (b - a) * t;

  const mixHex = (from, to, t) => {
    const parse = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
    const [r1, g1, b1] = parse(from);
    const [r2, g2, b2] = parse(to);
    return `rgb(${Math.round(lerp(r1, r2, t))}, ${Math.round(lerp(g1, g2, t))}, ${Math.round(lerp(b1, b2, t))})`;
  };

  const roundedRect = (ctx, x, y, w, h, r) => {
    const radius = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + radius, y);
    ctx.arcTo(x + w, y, x + w, y + h, radius);
    ctx.arcTo(x + w, y + h, x, y + h, radius);
    ctx.arcTo(x, y + h, x, y, radius);
    ctx.arcTo(x, y, x + w, y, radius);
    ctx.closePath();
  };

  const drawBoard = (ctx, size, cell) => {
    const bg = ctx.createLinearGradient(0, 0, size, size);
    bg.addColorStop(0, THEME.boardA);
    bg.addColorStop(1, THEME.boardB);
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, size, size);

    ctx.strokeStyle = THEME.grid;
    ctx.lineWidth = 1;
    Array.from({ length: CONFIG.cols + 1 }, (_, i) => i * cell).forEach((p) => {
      ctx.beginPath();
      ctx.moveTo(Math.round(p) + 0.5, 0);
      ctx.lineTo(Math.round(p) + 0.5, size);
      ctx.moveTo(0, Math.round(p) + 0.5);
      ctx.lineTo(size, Math.round(p) + 0.5);
      ctx.stroke();
    });
  };

  const drawFood = (ctx, food, cell, time) => {
    if (!food) return;
    const pulse = 0.5 + 0.5 * Math.sin(time / 260);
    const cx = (food.x + 0.5) * cell;
    const cy = (food.y + 0.5) * cell;
    const r = cell * (0.28 + pulse * 0.05);

    ctx.fillStyle = THEME.foodGlow;
    ctx.beginPath();
    ctx.arc(cx, cy, r * 1.9, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = THEME.food;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "rgba(255, 255, 255, 0.55)";
    ctx.beginPath();
    ctx.arc(cx - r * 0.3, cy - r * 0.32, r * 0.24, 0, Math.PI * 2);
    ctx.fill();
  };

  /** Interpolated segment positions so movement reads smoothly between ticks. */
  const segmentPositions = (state, t) =>
    state.snake.map((part, i) => {
      const prev = state.prevSnake[i] || part;
      return { x: lerp(prev.x, part.x, t), y: lerp(prev.y, part.y, t) };
    });

  const drawEyes = (ctx, head, dir, cell) => {
    const cx = (head.x + 0.5) * cell;
    const cy = (head.y + 0.5) * cell;
    const off = cell * 0.19;
    const along = cell * 0.13;
    const r = Math.max(1.5, cell * 0.075);
    const perp = { x: -dir.y, y: dir.x };

    ctx.fillStyle = THEME.eye;
    [-1, 1].forEach((side) => {
      ctx.beginPath();
      ctx.arc(cx + dir.x * along + perp.x * off * side, cy + dir.y * along + perp.y * off * side, r, 0, Math.PI * 2);
      ctx.fill();
    });
  };

  const drawSnake = (ctx, state, cell, t) => {
    const parts = segmentPositions(state, t);
    const last = Math.max(parts.length - 1, 1);

    ctx.save();
    ctx.shadowColor = "rgba(80, 220, 160, 0.35)";
    ctx.shadowBlur = cell * 0.5;

    parts
      .map((part, i) => ({ part, i }))
      .reverse()
      .forEach(({ part, i }) => {
        const ratio = i / last;
        const pad = cell * (0.08 + ratio * 0.06);
        const isHead = i === 0;
        ctx.fillStyle = isHead
          ? mixHex(THEME.headA, THEME.headB, 0.35)
          : mixHex(THEME.bodyA, THEME.bodyB, ratio);
        roundedRect(ctx, part.x * cell + pad, part.y * cell + pad, cell - pad * 2, cell - pad * 2, cell * 0.32);
        ctx.fill();
      });

    ctx.restore();
    drawEyes(ctx, parts[0], state.direction, cell);
  };

  const render = (ctx, state, size, time) => {
    const cell = size / CONFIG.cols;
    const t = state.status === STATUS.running ? Math.min(1, state.progress ?? 1) : 1;
    drawBoard(ctx, size, cell);
    drawFood(ctx, state.food, cell, time);
    drawSnake(ctx, state, cell, t);
  };

  // ------------------------------------------------------------------ shell --

  const KEY_TO_DIRECTION = Object.freeze({
    ArrowUp: "up",
    ArrowDown: "down",
    ArrowLeft: "left",
    ArrowRight: "right",
    w: "up",
    a: "left",
    s: "down",
    d: "right",
  });

  const readBest = () => {
    try {
      return Number(localStorage.getItem(CONFIG.storageKey)) || 0;
    } catch {
      return 0;
    }
  };

  const writeBest = (value) => {
    try {
      localStorage.setItem(CONFIG.storageKey, String(value));
    } catch {
      /* storage unavailable (private mode / file://) — scores just won't persist */
    }
  };

  const OVERLAY_COPY = Object.freeze({
    [STATUS.ready]: () => ({
      eyebrow: "Ready",
      title: "Press Space to play",
      text: `Arrow keys or WASD to steer. Eat the red dots to grow — every ${CONFIG.foodPerLevel} raises the level and the speed.`,
      button: "Start game",
      over: false,
      hidden: false,
    }),
    [STATUS.paused]: () => ({
      eyebrow: "Paused",
      title: "Take a breath",
      text: "Press Space or P to jump back in.",
      button: "Resume",
      over: false,
      hidden: false,
    }),
    [STATUS.over]: (state) => ({
      eyebrow: "Game over",
      title: state.score > state.bestAtStart ? `New best: ${state.score}` : `Score: ${state.score}`,
      text: `You reached level ${levelOf(state.score)} with a snake ${state.snake.length} segments long.`,
      button: "Play again",
      over: true,
      hidden: false,
    }),
    [STATUS.running]: () => ({ hidden: true, over: false }),
  });

  const boot = () => {
    const canvas = document.getElementById("board");
    const ctx = canvas.getContext("2d");
    const el = {
      score: document.getElementById("score"),
      best: document.getElementById("best"),
      level: document.getElementById("level"),
      overlay: document.getElementById("overlay"),
      eyebrow: document.getElementById("overlay-eyebrow"),
      title: document.getElementById("overlay-title"),
      text: document.getElementById("overlay-text"),
      overlayBtn: document.getElementById("overlay-btn"),
      toggleBtn: document.getElementById("toggle-btn"),
      restartBtn: document.getElementById("restart-btn"),
    };

    // The single mutable cell in the app; everything else is pure.
    let state = createState(readBest());
    let accumulator = 0;
    let lastFrame = 0;

    const dispatch = (action) => {
      const next = reduce(state, action);
      if (next === state) return;
      if (action.type === "restart" || action.type === "toggle") accumulator = 0;
      if (next.best > state.best) writeBest(next.best);
      state = next;
      paint();
    };

    const paint = () => {
      const copy = OVERLAY_COPY[state.status](state);
      el.score.textContent = String(state.score);
      el.best.textContent = String(state.best);
      el.level.textContent = String(levelOf(state.score));
      el.overlay.hidden = Boolean(copy.hidden);
      el.overlay.classList.toggle("overlay--over", Boolean(copy.over));
      if (!copy.hidden) {
        el.eyebrow.textContent = copy.eyebrow;
        el.title.textContent = copy.title;
        el.text.textContent = copy.text;
        el.overlayBtn.textContent = copy.button;
      }
      el.toggleBtn.textContent = state.status === STATUS.running ? "Pause" : "Play";
    };

    const resize = () => {
      const rect = canvas.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      const size = Math.max(1, Math.round(rect.width));
      canvas.width = Math.round(size * dpr);
      canvas.height = Math.round(size * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      render(ctx, { ...state, progress: 1 }, size, performance.now());
    };

    const frame = (time) => {
      const delta = Math.min(100, time - lastFrame || 0);
      lastFrame = time;

      if (state.status === STATUS.running) {
        accumulator += delta;
        const tick = tickMsOf(state.score);
        while (accumulator >= tick && state.status === STATUS.running) {
          accumulator -= tick;
          dispatch({ type: "tick" });
        }
      }

      const tick = tickMsOf(state.score);
      const size = canvas.width / (window.devicePixelRatio || 1);
      render(ctx, { ...state, progress: accumulator / tick }, size, time);
      requestAnimationFrame(frame);
    };

    document.addEventListener("keydown", (event) => {
      // Ignore OS key-repeat: holding Space/P should not flip pause on and off.
      if (event.repeat) return;
      const key = event.key.length === 1 ? event.key.toLowerCase() : event.key;
      const direction = KEY_TO_DIRECTION[key];
      if (direction) {
        event.preventDefault();
        dispatch({ type: "steer", direction });
        return;
      }
      if (key === " " || key === "p" || key === "Enter") {
        event.preventDefault();
        dispatch({ type: "toggle" });
        return;
      }
      if (key === "r") {
        event.preventDefault();
        dispatch({ type: "restart" });
      }
    });

    el.overlayBtn.addEventListener("click", () => dispatch({ type: "toggle" }));
    el.toggleBtn.addEventListener("click", () => dispatch({ type: "toggle" }));
    el.restartBtn.addEventListener("click", () => dispatch({ type: "restart" }));
    window.addEventListener("blur", () => dispatch({ type: "pause" }));
    window.addEventListener("resize", resize);

    document.querySelectorAll("[data-dir]").forEach((btn) =>
      btn.addEventListener("click", () => dispatch({ type: "steer", direction: btn.dataset.dir })),
    );

    const swipe = { x: 0, y: 0 };
    canvas.addEventListener(
      "touchstart",
      (event) => {
        swipe.x = event.touches[0].clientX;
        swipe.y = event.touches[0].clientY;
      },
      { passive: true },
    );
    canvas.addEventListener("touchend", (event) => {
      const dx = event.changedTouches[0].clientX - swipe.x;
      const dy = event.changedTouches[0].clientY - swipe.y;
      if (Math.hypot(dx, dy) < 24) {
        dispatch({ type: "toggle" });
        return;
      }
      const direction =
        Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? "right" : "left") : dy > 0 ? "down" : "up";
      dispatch({ type: "steer", direction });
    });

    resize();
    paint();
    requestAnimationFrame(frame);
  };

  document.addEventListener("DOMContentLoaded", boot);
})();
