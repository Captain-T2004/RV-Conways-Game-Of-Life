import pygame
import sys
import random

pygame.init()
pygame_icon = pygame.image.load('icon.png')
pygame.display.set_icon(pygame_icon)
pygame.display.set_caption("Conway's Game of Life")

# Main Game Logic for the Conway's Game of Life
# https://en.wikipedia.org/wiki/Conway%27s_Game_of_Life
#
# 1. Any live cell with fewer than two live neighbours dies, as if by underpopulation.
# 2. Any live cell with two or three live neighbours lives on to the next generation.
# 3. Any live cell with more than three live neighbours dies, as if by overpopulation.
# 4. Any dead cell with exactly three live neighbours becomes a live cell, as if by reproduction.
#
def game_logic_update_grid(grid, rows, cols):
    # Outer loops iterate over each cell
    # Inner loops iterate over each cell's 8 neighbors
    nxt = [[0 for _ in range(cols)] for _ in range(rows)]

    # iterate over all the cells in the grid to decide the next state
    for row in range(rows):
        for col in range(cols):
            live_neighbors = 0
            
            # count live neighbors in all 8 neighbors cells 
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    r = row+dr
                    c = col+dc

                    if 0 <= r < rows and 0 <= c < cols:
                        live_neighbors += grid[r][c]
            
            # Apply rules 1, 2, 3
            if grid[row][col] == 1:
                if live_neighbors < 2 or live_neighbors > 3:
                    nxt[row][col] = 0
                else:
                    nxt[row][col] = 1

            # Apply rule 4
            else:
                if live_neighbors == 3:
                    nxt[row][col] = 1
    
    return nxt

# Just to make the screen size dynamic
if len(sys.argv) < 3:
    print("Usage: python3 gol.py <WIDTH> <HEIGHT>")
    pygame.quit()
    sys.exit(1)

WIDTH = int(sys.argv[1])
HEIGHT = int(sys.argv[2])

bg_color = (18, 18, 18)
cell_color = (0, 200, 150)
grid_line_color = (40, 40, 40)
cursor_color = (255, 80, 80)
text_color = (200, 200, 200)

CELL_SIZE = 15
STATUS_HEIGHT = 30
cursor_row, cursor_col = 25, 25
GRID_HEIGHT = HEIGHT - STATUS_HEIGHT
rows = GRID_HEIGHT // CELL_SIZE
cols = WIDTH // CELL_SIZE
grid = [[0 for _ in range(cols)] for _ in range(rows)]

font = pygame.font.Font("DejaVuSansMono.ttf", 14)

clock = pygame.time.Clock()

mouse_held = False

move_delay = 120
last_move_time = 0

sim_delay = 150
sim_accumulator = 0

screen = pygame.display.set_mode((WIDTH, HEIGHT))

running = True

GameMode = 0 # 0: Editor, 1: Running

# Game Loop
while running:
    dt = clock.tick(60)
    now = pygame.time.get_ticks()

    screen.fill(bg_color)

    # draw the grid cells on each iteration of the loop
    for row in range(rows):
        for col in range(cols):

            # draw grid lines
            pygame.draw.rect(
                screen,
                grid_line_color,
                (col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE),
                1
            )

            if grid[row][col] == 1:
                padding = 2
                pygame.draw.rect(
                    screen,
                    cell_color,
                    (
                        col * CELL_SIZE + padding,
                        row * CELL_SIZE + padding,
                        CELL_SIZE - 2*padding,
                        CELL_SIZE - 2*padding
                    )
                )
    
    # In editor mode we allow drawing the grid using mouse or a cursor controlled using the keyboard
    if GameMode == 0:
        pygame.draw.rect(
            screen,
            cursor_color,
            (cursor_col * CELL_SIZE, cursor_row * CELL_SIZE, CELL_SIZE, CELL_SIZE),
            1
        )
    
    # Draw the status line with background
    pygame.draw.rect(screen, (25, 25, 25), (0, GRID_HEIGHT, WIDTH, STATUS_HEIGHT))
    pygame.draw.line(screen, grid_line_color, (0, GRID_HEIGHT), (WIDTH, GRID_HEIGHT))
    
    mode = "EDIT" if GameMode == 0 else "Running"
    status_text = f"{mode}  ← ↑ ↓ → :move  SPC:toggle  r:random  c:clear  enter:run  q:quit  =:speed(+)  -:speed(-)"
    text_surface = font.render(status_text, True, text_color)
    screen.blit(text_surface, (5, GRID_HEIGHT + 4))

    # Update the display on each iteration with the updated grid
    pygame.display.flip()

    # Listening for Mouse and Keyboard events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_held = True

        elif event.type == pygame.MOUSEBUTTONUP:
            mouse_held = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and GameMode == 0:
                grid[cursor_row][cursor_col] ^= 1
            elif event.key == pygame.K_c:
                for row in range(rows):
                    for col in range(cols):
                        grid[row][col] = 0
            elif event.key == pygame.K_r:
                for row in range(rows):
                    for col in range(cols):
                        grid[row][col] = random.randint(0,1)
            elif event.key == pygame.K_RETURN:
                GameMode ^= 1 # toggle 0,1
            elif event.key == pygame.K_q:
                running = False
            elif event.key == pygame.K_EQUALS:
                sim_delay = max(20, sim_delay-20)
            elif event.key == pygame.K_MINUS:
                sim_delay += 20

    # Hold Mouse to draw the cells on the grid ( Edit Mode )
    if mouse_held and GameMode == 0:
        x, y = pygame.mouse.get_pos()
        if y < GRID_HEIGHT:
            col = x // CELL_SIZE
            row = y // CELL_SIZE
            if 0 <= row < rows and 0 <= col < cols:
                grid[row][col] = 1

    # Use Keyboard to draw the cells on the grid ( Edit Mode )
    keys = pygame.key.get_pressed()
    if now - last_move_time > move_delay:
        if keys[pygame.K_LEFT]:
            cursor_col = max(0, cursor_col - 1)
            last_move_time = now
        elif keys[pygame.K_RIGHT]:
            cursor_col = min(cols - 1, cursor_col + 1)
            last_move_time = now
        elif keys[pygame.K_UP]:
            cursor_row = max(0, cursor_row - 1)
            last_move_time = now
        elif keys[pygame.K_DOWN]:
            cursor_row = min(rows - 1, cursor_row + 1)
            last_move_time = now

    # Only update the grid when the GameMode is set to Running
    if GameMode == 1:
        sim_accumulator += dt
        while sim_accumulator >= sim_delay:
            grid = game_logic_update_grid(grid, rows, cols)
            sim_accumulator -= sim_delay

pygame.quit()