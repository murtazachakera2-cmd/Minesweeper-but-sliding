import numpy as np  # type: ignore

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

## Command line training loop
total_safe = BORDER_SIZE * BORDER_SIZE - np.count_nonzero(grid == -1)

while True:
    raw = input(f"Enter coordinates as row,col (0-{BORDER_SIZE - 1}): ").strip()
    parts = [p.strip() for p in raw.split(",")]

    if len(parts) != 2 or not all(p.lstrip("-").isdigit() for p in parts):
        print("Please enter exactly two whole numbers separated by a comma, like 3,4.")
        continue

    x, y = int(parts[0]), int(parts[1])

    if not (0 <= x < BORDER_SIZE and 0 <= y < BORDER_SIZE):
        print(f"Coordinates must be between 0 and {BORDER_SIZE - 1}.")
        continue

    if player_grid[x, y] != -2:
        print("That square is already revealed. Pick another.")
        continue

    alive = update_grid(player_grid, grid, (x, y))
    print_grid(player_grid)

    if not alive:
        print("You hit a mine. Game over, you lost.")
        break

    revealed_safe = np.count_nonzero((player_grid != -2) & (grid != -1))
    if revealed_safe == total_safe:
        print("You cleared every safe square. You won!")
        break


