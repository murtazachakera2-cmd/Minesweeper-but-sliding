import numpy as np  # type: ignore
import pygame 

BORDER_SIZE = 10


rng = np.random.default_rng()

grid = rng.choice([0, -1], size=(BORDER_SIZE, BORDER_SIZE), p=[0.8, 0.2])
for col in range(BORDER_SIZE):
    for row in range(BORDER_SIZE):
        if grid[row, col] == -1:
            for i in range(-1, 2):
                for j in range(-1, 2):
                    if 0 <= row + i < BORDER_SIZE and 0 <= col + j < BORDER_SIZE:
                        if grid[row + i, col + j] != -1:
                            grid[row + i, col + j] += 1

player_grid = np.full((BORDER_SIZE, BORDER_SIZE), -2)

def update_grid(player_grid, grid, move):
    rows, cols = grid.shape
    r, c = move

    if grid[r, c] == -1:
        player_grid[r, c] = -1
        return False

    visited = set()
    stack = [(r, c)]

    while stack:
        row, col = stack.pop()
        if (row, col) in visited:
            continue
        visited.add((row, col))

        player_grid[row, col] = grid[row, col]

        if grid[row, col] != 0:
            continue

        for i in range(-1, 2):
            for j in range(-1, 2):
                nr, nc = row + i, col + j
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in visited:
                    stack.append((nr, nc))

    return True

def print_grid(player_grid):
    rows, cols = player_grid.shape

    header = "    " + " ".join(str(c) for c in range(cols))
    print(header)
    print("   " + "-" * (2 * cols + 1))

    for r in range(rows):
        cells = []
        for c in range(cols):
            value = player_grid[r, c]
            if value == -2:
                cells.append("#")
            elif value == 0:
                cells.append(".")
            elif value == -1:
                cells.append("*")
            else:
                cells.append(str(value))
        print(f"{r:2} | " + " ".join(cells))


## PYGAME CREATION
running = True
pygame.init()
WIDTH, HEIGHT = 1000, 1100
HEADER_H = 100
CELL = WIDTH // BORDER_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Minesweeper")
clock = pygame.time.Clock()
font_header = pygame.font.SysFont(None, 48)
font_cell = pygame.font.SysFont(None, 64)

## INIT colors
WHITE = (255,255,255)
GREY = (190,190,190)
BLACK = (0,0,0)
RED = (255,0,0)
HEADER_BG = (60,60,60)
NUM_COLORS = {1: (0,0,255), 2: (0,128,0), 3: RED, 4: (0,0,128),
              5: (128,0,0), 6: (0,128,128), 7:(0,0,0), 8: (128,128,128)}
total_mines = int(np.count_nonzero(grid == -1))
flags = np.zeros((BORDER_SIZE, BORDER_SIZE), dtype=bool)
total_safe = BORDER_SIZE * BORDER_SIZE - total_mines

running = True
game_over = False
won_game = False
start_time = None
end_time = None

def draw_board():
    screen.fill(WHITE)

    #Header
    pygame.draw.rect(screen,HEADER_BG, (0,0, WIDTH, HEADER_H))
    pygame.draw.line(screen, BLACK, (0,HEADER_H), (WIDTH, HEADER_H), 2)

    flag_amt = int(flags.sum())
    mines_text = font_header.render(f"Mines: {flag_amt} / {total_mines}", True, WHITE)
    screen.blit(mines_text, (20,HEADER_H // 2 - mines_text.get_height() // 2))

    if start_time is None:
        elapsed_ms = 0
    else:
        if end_time is not None:
            now_time = end_time
        else:
            now_time = pygame.time.get_ticks()
        elapsed_ms = now_time - start_time

    timer_text = font_header.render(f"Time: {elapsed_ms // 1000}s", True, WHITE)
    screen.blit(timer_text, (WIDTH - timer_text.get_width() - 20,
                             HEADER_H // 2 - timer_text.get_height() // 2))

    if game_over: 
        if won_game:
            msg = "You won!"
        else:
            msg = "Game over :("

        msg_text = font_header.render(msg, True, WHITE)
        screen.blit(msg_text, (WIDTH // 2 - msg_text.get_width() // 2,
                          HEADER_H // 2 - msg_text.get_height() // 2))

    for r in range(BORDER_SIZE):
        for c in range(BORDER_SIZE):
            rect = pygame.Rect(
                c * CELL, HEADER_H + r * CELL,CELL,CELL
            )
            value = player_grid[r, c]
            if value == -2:
                # Hidden cell
                pygame.draw.rect(screen, GREY, rect)
                if flags[r, c]:
                    flag_text = font_cell.render("F", True, RED)
                    screen.blit(flag_text, flag_text.get_rect(center=rect.center))
            else:
                # Revealed cell
                pygame.draw.rect(screen, WHITE, rect)
                if value == -1:
                    mine_symbol = font_cell.render("*", True, RED)
                    screen.blit(mine_symbol, mine_symbol.get_rect(center=rect.center))
                elif value > 0:
                    number_text = font_cell.render(str(value), True, NUM_COLORS[value])
                    screen.blit(number_text, number_text.get_rect(center=rect.center))

            pygame.draw.rect(screen, BLACK, rect, 1)
            


while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            x, y = event.pos

            if y < HEADER_H:
                continue

            col = x // CELL
            row = (y - HEADER_H) // CELL

            if event.button == 3:
                if player_grid[row, col] == -2:
                    flags[row, col] = not flags[row, col]

            elif event.button == 1:
                if flags[row, col] or player_grid[row, col] != -2:
                    continue

                if start_time is None:
                    start_time = pygame.time.get_ticks()

                alive = update_grid(player_grid, grid, (row, col))

                if not alive:
                    player_grid[grid == -1] = -1
                    game_over = True
                    end_time = pygame.time.get_ticks()
                else:
                    revealed_safe = np.count_nonzero((player_grid != -2) & (grid !=-1))
                    if revealed_safe == total_safe:
                        game_over = True
                        won_game = True
                        end_time = pygame.time.get_ticks()
    draw_board()
    pygame.display.flip()
    clock.tick(30)

    




pygame.quit()



