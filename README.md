# Conway's Game of Life

A pygame implementation of Conway's Game of Life with an interactive editor for drawing the initial pattern and a simulation mode that runs the classic rules.

Built for the RISC-V Coding Challenge for *Broadening the RISC-V High Precision Code Base and Reach*.

![Game of Life Demo](assets/demo.gif) 

## Project Structure

```
.
├── game_of_life.py      # Main script
├── icon.png             # Window icon
├── DejaVuSansMono.ttf   # Font used for the status bar
└── requirements.txt    # Python dependencies (just pygame)
```

## The Rules

From [Wikipedia](https://en.wikipedia.org/wiki/Conway%27s_Game_of_Life):

1. Any live cell with fewer than two live neighbours dies (underpopulation).
2. Any live cell with two or three live neighbours lives on to the next generation.
3. Any live cell with more than three live neighbours dies (overpopulation).
4. Any dead cell with exactly three live neighbours becomes a live cell (reproduction).

## Setup

```bash
git clone <repo-url>
cd RV-Conways-Game-Of-Life

pip install -r requirements.txt   # just pygame
```

## Running

```bash
python3 game_of_life.py <WIDTH> <HEIGHT>
```

Example:
```bash
python3 game_of_life.py 800 800
```

Opens a window with a grid and a status bar. Starts in **Edit** mode, draw a pattern, then press `Enter` to start the simulation.

**Controls:**

| Key | Action |
|-----|--------|
| `← ↑ ↓ →` | Move the red cursor |
| `Space` | Toggle the cell under the cursor (edit mode) |
| Mouse drag | Paint cells live (edit mode) |
| `r` | Randomize the grid |
| `c` | Clear the grid |
| `Enter` | Toggle between Edit and Running |
| `=` / `-` | Speed up / slow down the simulation |
| `q` | Quit |

## Iteration

This implementation is **purely iterative**. Game of Life is naturally a grid-sweep problem, and iteration maps directly onto it.

The core iteration lives in `game_logic_update_grid` (`game_of_life.py:18`) and uses **four nested loops**:

```python
# Outer loops iterate over each cell
for row in range(rows):
    for col in range(cols):
        live_neighbors = 0

        # Inner loops iterate over each cell's 8 neighbors
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                r = row + dr
                c = col + dc
                if 0 <= r < rows and 0 <= c < cols:
                    live_neighbors += grid[r][c]
        ...
```

- The **outer two loops** walk every cell of the grid exactly once per generation.
- The **inner two loops** iterate over the 3×3 neighborhood around each cell (skipping the cell itself) to count live neighbors.
- The result is written to the new `nxt` grid so that every cell sees the state from the *previous* generation, updating in place would let early cells influence later ones in the same sweep.

Other iterative sections:
- The **main game loop** (`while running:` at `game_of_life.py:95`) drives rendering, event polling, and simulation ticks every frame.
- **Rendering** iterates over every cell again each frame to draw grid lines and live cells.
- The `c` (clear) and `r` (randomize) handlers iterate the full grid to reset or seed it.

## Design Decisions

**Bounded grid, not toroidal.** Out-of-bounds cells are treated as permanently dead rather than wrapping around the edges. Simpler, and matches how most visual Game of Life demos behave.

**Fixed-timestep accumulator for the simulation.** Rendering runs at 60 FPS (`clock.tick(60)`) while the simulation ticks on its own independent clock:

```python
if GameMode == 1:
    sim_accumulator += dt
    while sim_accumulator >= sim_delay:
        grid = game_logic_update_grid(grid, rows, cols)
        sim_accumulator -= sim_delay
```

This decouples visual smoothness from simulation speed, so the speed controls (`=` / `-`) just adjust `sim_delay` without affecting frame rate.

**Separate edit and run modes.** `GameMode` is a simple 0/1 toggle. Edit mode exposes the cursor, mouse painting, and cell toggling; running mode hides the cursor and advances the grid. Keeping these modes disjoint makes the event-handling logic straightforward.