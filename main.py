import pygame, random, sys
pygame.init()

# --- config ---
WIDTH, HEIGHT = 10, 10
TILE = 40
MINES = 10
HEADER = 60
SCREEN = pygame.display.set_mode((WIDTH * TILE, HEIGHT * TILE + HEADER))
pygame.display.set_caption("Minesweeper 💣")

# use an emoji-capable font on Windows
font = pygame.font.SysFont("segoe ui emoji", 28)
big_font = pygame.font.SysFont("segoe ui emoji", 48)
clock = pygame.time.Clock()

# --- game data ---
def new_game():
    grid = [[' ' for _ in range(WIDTH)] for _ in range(HEIGHT)]
    visible = [[False for _ in range(WIDTH)] for _ in range(HEIGHT)]
    flagged = [[False for _ in range(WIDTH)] for _ in range(HEIGHT)]
    mines = random.sample([(x, y) for x in range(WIDTH) for y in range(HEIGHT)], MINES)
    for x, y in mines:
        grid[y][x] = 'M'
    return grid, visible, flagged, mines, "playing"

grid, visible, flagged, mines, game_state = new_game()

# --- functions ---
def count_adjacent_mines(x, y):
    return sum(
        1 for dx in (-1, 0, 1) for dy in (-1, 0, 1)
        if 0 <= x+dx < WIDTH and 0 <= y+dy < HEIGHT and grid[y+dy][x+dx] == 'M'
    )

def reveal(x, y):
    if flagged[y][x] or visible[y][x]:
        return True
    visible[y][x] = True
    if grid[y][x] == 'M':
        return False
    grid[y][x] = str(count_adjacent_mines(x, y))
    if grid[y][x] == '0':
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < WIDTH and 0 <= ny < HEIGHT:
                    if not visible[ny][nx]:
                        reveal(nx, ny)
    return True

def toggle_flag(x, y):
    if not visible[y][x]:
        flagged[y][x] = not flagged[y][x]

def check_win():
    return all(
        grid[y][x] == 'M' or visible[y][x]
        for y in range(HEIGHT) for x in range(WIDTH)
    )

def draw_header(bombs_left, state):
    pygame.draw.rect(SCREEN, (50, 50, 50), (0, 0, WIDTH*TILE, HEADER))
    # Bomb counter centered vertically at left area
    bomb_surface = font.render(f"💣 {bombs_left}", True, (255, 255, 0))
    bomb_rect = bomb_surface.get_rect()
    bomb_rect.centery = HEADER // 2
    bomb_rect.x = 12
    SCREEN.blit(bomb_surface, bomb_rect)

    # Reset button (face) centered horizontally in header
    btn_rect = pygame.Rect(WIDTH*TILE//2 - 40, 10, 80, 40)
    pygame.draw.rect(SCREEN, (90, 90, 90), btn_rect)
    face = "🙂" if state == "playing" else ("😵" if state == "lost" else "😎")
    face_surface = font.render(face, True, (255, 255, 255))
    face_rect = face_surface.get_rect(center=btn_rect.center)
    SCREEN.blit(face_surface, face_rect)
    return btn_rect

# --- main loop ---
while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if e.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()
            gx, gy = mx // TILE, (my - HEADER) // TILE

            if my < HEADER or game_state != "playing":
                grid, visible, flagged, mines, game_state = new_game()
            elif 0 <= gx < WIDTH and 0 <= gy < HEIGHT:
                if e.button == 1:
                    alive = reveal(gx, gy)
                    if not alive:
                        game_state = "lost"
                        for x, y in mines:
                            visible[y][x] = True
                elif e.button == 3:
                    toggle_flag(gx, gy)
                    if check_win():
                        game_state = "won"

    # draw background
    SCREEN.fill((180, 180, 180))
    bombs_left = MINES - sum(sum(1 for f in row if f) for row in flagged)
    draw_header(bombs_left, game_state)

    # draw grid
    for y in range(HEIGHT):
        for x in range(WIDTH):
            rect = pygame.Rect(x*TILE, y*TILE + HEADER, TILE-1, TILE-1)
            pygame.draw.rect(SCREEN, (100, 100, 100), rect)  # base tile
            if visible[y][x]:
                color = (220, 220, 220) if grid[y][x] != 'M' else (255, 100, 100)
                pygame.draw.rect(SCREEN, color, rect)
                val = grid[y][x]
                if val not in (' ', '0'):
                    # center number or bomb emoji in tile
                    char = "💣" if val == "M" else val
                    surf = font.render(char, True, (0, 0, 0))
                    surf_rect = surf.get_rect(center=rect.center)
                    SCREEN.blit(surf, surf_rect)
            else:
                # hidden tile
                pygame.draw.rect(SCREEN, (100, 100, 100), rect)
                if flagged[y][x]:
                    flag_surface = font.render("🚩", True, (255, 255, 0))
                    flag_rect = flag_surface.get_rect(center=rect.center)
                    SCREEN.blit(flag_surface, flag_rect)

            # subtle grid lines for consistent centering reference
            pygame.draw.rect(SCREEN, (60, 60, 60), rect, 1)

    # win/lose message centered on play area (excluding header)
    if game_state in ("won", "lost"):
        msg = "✅ YOU WIN!" if game_state == "won" else "💥 BOOM!"
        text = big_font.render(msg, True, (0, 0, 0))
        play_area_center_x = (WIDTH * TILE) // 2
        play_area_center_y = HEADER + (HEIGHT * TILE) // 2
        text_rect = text.get_rect(center=(play_area_center_x, play_area_center_y))
        SCREEN.blit(text, text_rect)

    pygame.display.flip()
    clock.tick(60)
