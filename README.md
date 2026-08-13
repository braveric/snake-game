# snake-game

A polished, dependency-free Snake game that runs in any modern browser. No build step, no
package manager, no server required — three static files and a `<canvas>`.

## Play

**Fastest way:** clone or download the repo and open `index.html` in your browser
(double-click it, or `open index.html` on macOS / `xdg-open index.html` on Linux).

**Optional local server** (only needed if your browser restricts `file://` pages):

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

## Controls

| Action  | Keys                                          |
| ------- | --------------------------------------------- |
| Move    | Arrow keys or `W` `A` `S` `D`                 |
| Pause   | `Space`, `P` or `Enter`                       |
| Restart | `R`                                           |

On phones and tablets, swipe on the board or use the on-screen D-pad; a tap toggles pause.
The game also auto-pauses when the tab loses focus. Buttons under the board mirror the
pause and restart keys.

## Rules

- Eat the red dots to grow one segment and score one point.
- Every 4 dots raises the level, and each level makes the snake tick faster (150 ms down to
  a 70 ms floor).
- Hitting a wall or your own body ends the run. Your best score is kept in `localStorage`.

## Files

| File         | Purpose                                                                  |
| ------------ | ------------------------------------------------------------------------ |
| `index.html` | Markup: board, stats, overlay, touch controls                            |
| `styles.css` | Theme, layout and responsive/touch styling                               |
| `game.js`    | Game logic and rendering                                                 |

`game.js` keeps the rules as pure functions (`advance`, `steer`, `reduce`, …) that take a
state and return the next one. A thin shell at the bottom of the file owns the only mutable
variable and wires up the canvas, keyboard, timers and storage, so the game rules can be
reasoned about — or tested — without a DOM.

Tuning knobs (grid size, starting length, speed curve) live in the `CONFIG` object at the
top of `game.js`.
