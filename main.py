import numpy as np  # type: ignore
import pygame 
import asyncio

BORDER_SIZE = 10


rng = np.random.default_rng()
def neighbors(r,c):
    for i in (-1,0,1):
         nr = r + i
         if not 0 <= nr < BORDER_SIZE:
              continue
         for j in (-1,0,1):
              if i == 0 and j == 0:
                   continue
              yield nr, (c + j) % BORDER_SIZE

def make_grid(safe_r, safe_c):
    mines = rng.random((BORDER_SIZE, BORDER_SIZE)) < 0.2
    for i in (-1, 0, 1):
         nr = safe_r + i
         if not 0 <= nr < BORDER_SIZE:
            continue
         for j in (-1, 0, 1):
            mines[nr, (safe_c + j) % BORDER_SIZE] = False
    grid = np.where(mines, -1, 0)

    for r in range(BORDER_SIZE):
        for c in range(BORDER_SIZE):
            if grid[r, c] == -1:
                for nr, nc in neighbors(r, c):
                    if grid[nr, nc] != -1:
                        grid[nr, nc] += 1
    return grid


def update_grid(player_grid, grid, flags, move):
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

        for nr, nc in neighbors(row,col):
             if (nr, nc) not in visited and not flags[nr,nc]:
                stack.append((nr,nc))

    return True


## PYGAME CREATION
running = True
pygame.init()
WIDTH, HEIGHT = 1000, 1100
HEADER_H = 100
CELL = WIDTH // BORDER_SIZE
BOARD_W = BORDER_SIZE * CELL
SCROLL_SPEED = 1.0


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

RETRY_RECT = pygame.Rect(WIDTH // 2 - 120, HEIGHT // 2 - 40,240, 80)

running = True

def new_game():
    global grid,total_mines,total_safe,player_grid,flags
    global game_over, won_game, start_time, end_time, scroll_x

    grid = None
    player_grid = np.full((BORDER_SIZE,BORDER_SIZE),-2)
    total_mines = 0
    total_safe = 0
    flags = np.zeros((BORDER_SIZE, BORDER_SIZE), dtype=bool)
    game_over = False
    won_game = False
    start_time = None
    end_time = None
    scroll_x = 0.0


new_game()

def draw_cell(c,r,x):
    rect = pygame.Rect(
        x, HEADER_H + r * CELL,CELL,CELL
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

def draw_board():
    screen.fill(WHITE)

    #Header
    pygame.draw.rect(screen,HEADER_BG, (0,0, WIDTH, HEADER_H))
    pygame.draw.line(screen, BLACK, (0,HEADER_H), (WIDTH, HEADER_H), 2)

    flag_amt = int(flags.sum())
    mines_text = font_header.render(f"Mines: {flag_amt} / {total_mines if grid is not None else "?"}", True, WHITE)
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

    offset = int(scroll_x)
    for r in range(BORDER_SIZE):
        for c in range(BORDER_SIZE):
            base_x = (c * CELL - offset) % BOARD_W
            for x in (base_x, base_x - BOARD_W):
                if x + CELL > 0:
                    draw_cell(c,r,x)

    # Retry button, only after the game ends
    if game_over:
        pygame.draw.rect(screen, HEADER_BG, RETRY_RECT)
        retry_text = font_header.render("Retry (R)", True, WHITE)
        screen.blit(retry_text, retry_text.get_rect(center=RETRY_RECT.center))


async def main(): 
     global running, grid,total_mines,total_safe,player_grid,flags
     global game_over, won_game, start_time, end_time, scroll_x
     while running:

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r and game_over:
                new_game()

            elif event.type == pygame.MOUSEBUTTONDOWN and not game_over:
                x, y = event.pos
            

                if y < HEADER_H:
                    continue

                col = int(((x + int(scroll_x)) % BOARD_W) // CELL)
                row = (y - HEADER_H) // CELL

                if event.button == 3:
                    if player_grid[row, col] == -2:
                        flags[row, col] = not flags[row, col]

                elif event.button == 1:
                    if flags[row, col] or player_grid[row, col] != -2:
                        continue

                    if grid is None:
                        grid = make_grid(row,col)
                        total_mines = int(np.count_nonzero(grid == -1))
                        total_safe = BORDER_SIZE * BORDER_SIZE - total_mines

                    if start_time is None:
                        start_time = pygame.time.get_ticks()

                    alive = update_grid(player_grid, grid,flags, (row, col))
    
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
        
        if start_time is not None:
            scroll_x = (scroll_x + SCROLL_SPEED) % BOARD_W

        draw_board()
        pygame.display.flip()

        await asyncio.sleep(0)
        clock.tick(30)

     pygame.quit()
asyncio.run(main())


