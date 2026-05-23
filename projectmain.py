import pygame
import random
import heapq

# ======================================
# INITIALIZE
# ======================================
pygame.init()

# ======================================
# WINDOW SETTINGS
# ======================================
WIDTH = 1000
HEIGHT = 700

GRID_WIDTH = 600
GRID_HEIGHT = 600

ROWS = 15
CELL_SIZE = GRID_WIDTH // ROWS

PANEL_X = 620

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Autonomous Navigation Dashboard")

clock = pygame.time.Clock()

# ======================================
# COLORS
# ======================================
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)

LIGHT_GRAY = (220, 220, 220)

GREEN = (34, 197, 94)
RED = (239, 68, 68)

BLUE = (59, 130, 246)

YELLOW = (250, 204, 21)

ORANGE = (249, 115, 22)

DARK_BLUE = (15, 23, 42)

CYAN = (0, 255, 255)

PURPLE = (168, 85, 247)

BG = (236, 240, 245)

# ======================================
# FONTS
# ======================================
TITLE_FONT = pygame.font.SysFont("arial", 26, bold=True)
HEADING_FONT = pygame.font.SysFont("arial", 18, bold=True)
TEXT_FONT = pygame.font.SysFont("consolas", 16)
SMALL_FONT = pygame.font.SysFont("arial", 14)

# ======================================
# NODE CLASS
# ======================================
class Node:

    def __init__(self, row, col):

        self.row = row
        self.col = col

        self.x = col * CELL_SIZE
        self.y = row * CELL_SIZE

        self.color = WHITE
        self.neighbors = []

    def get_pos(self):
        return self.row, self.col

    def is_obstacle(self):
        return self.color == BLACK

    def reset(self):
        self.color = WHITE

    def make_start(self):
        self.color = GREEN

    def make_end(self):
        self.color = RED

    def make_obstacle(self):
        self.color = BLACK

    def make_open(self):
        self.color = ORANGE

    def make_closed(self):
        self.color = YELLOW

    def make_path(self):
        self.color = BLUE

    def draw(self, win):

        pygame.draw.rect(
            win,
            self.color,
            (
                self.x + 2,
                self.y + 2,
                CELL_SIZE - 4,
                CELL_SIZE - 4
            ),
            border_radius=8
        )

    def update_neighbors(self, grid):

        self.neighbors = []

        directions = [
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1)
        ]

        for dr, dc in directions:

            r = self.row + dr
            c = self.col + dc

            if 0 <= r < ROWS and 0 <= c < ROWS:

                if not grid[r][c].is_obstacle():

                    self.neighbors.append(grid[r][c])

    def __lt__(self, other):
        return False

# ======================================
# CREATE GRID
# ======================================
def make_grid():

    grid = []

    for i in range(ROWS):

        grid.append([])

        for j in range(ROWS):

            node = Node(i, j)

            grid[i].append(node)

    return grid

# ======================================
# DRAW GRID
# ======================================
def draw_grid(win):

    for i in range(ROWS + 1):

        pygame.draw.line(
            win,
            LIGHT_GRAY,
            (0, i * CELL_SIZE),
            (GRID_WIDTH, i * CELL_SIZE)
        )

        pygame.draw.line(
            win,
            LIGHT_GRAY,
            (i * CELL_SIZE, 0),
            (i * CELL_SIZE, GRID_HEIGHT)
        )

# ======================================
# HEURISTIC
# ======================================
def heuristic(p1, p2):

    x1, y1 = p1
    x2, y2 = p2

    return abs(x1 - x2) + abs(y1 - y2)

# ======================================
# GPS
# ======================================
def simulate_gps(node):

    latitude = 28.000 + (node.row / 1000)
    longitude = 77.000 + (node.col / 1000)

    return latitude, longitude

# ======================================
# SENSOR
# ======================================
def simulate_sensor(grid, node):

    detected = []

    directions = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1)
    ]

    for dr, dc in directions:

        r = node.row + dr
        c = node.col + dc

        if 0 <= r < ROWS and 0 <= c < ROWS:

            if grid[r][c].is_obstacle():

                detected.append((r, c))

    return detected

# ======================================
# RANDOM OBSTACLES
# ======================================
def generate_obstacles(grid, count=35):

    generated = 0

    while generated < count:

        r = random.randint(0, ROWS - 1)
        c = random.randint(0, ROWS - 1)

        if (r, c) not in [(0, 0), (ROWS - 1, ROWS - 1)]:

            if not grid[r][c].is_obstacle():

                grid[r][c].make_obstacle()
                generated += 1

# ======================================
# WELCOME SCREEN
# ======================================
def welcome_screen():

    waiting = True

    while waiting:

        screen.fill(DARK_BLUE)

        title = TITLE_FONT.render(
            "AUTONOMOUS NAVIGATION SYSTEM",
            True,
            WHITE
        )

        text = TEXT_FONT.render(
            "Press SPACE to Start",
            True,
            YELLOW
        )

        screen.blit(title, (180, 280))
        screen.blit(text, (320, 340))

        pygame.display.update()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                pygame.quit()
                quit()

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_SPACE:

                    waiting = False

# ======================================
# RECONSTRUCT PATH
# ======================================
def reconstruct_path(came_from, current, draw_func):

    while current in came_from:

        current = came_from[current]

        if current.color not in [GREEN, RED]:

            current.make_path()

        draw_func()

        pygame.draw.circle(
            screen,
            CYAN,
            (
                current.x + CELL_SIZE // 2,
                current.y + CELL_SIZE // 2
            ),
            10
        )

        pygame.display.update()

        pygame.time.delay(70)

# ======================================
# A STAR
# ======================================
def a_star(draw_func, grid, start, end):

    count = 0

    open_set = []

    heapq.heappush(open_set, (0, count, start))

    came_from = {}

    g_score = {
        node: float("inf")
        for row in grid
        for node in row
    }

    g_score[start] = 0

    f_score = {
        node: float("inf")
        for row in grid
        for node in row
    }

    f_score[start] = heuristic(
        start.get_pos(),
        end.get_pos()
    )

    open_set_hash = {start}

    while open_set:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                pygame.quit()
                quit()

        current = heapq.heappop(open_set)[2]

        if current in open_set_hash:

            open_set_hash.remove(current)

        if current == end:

            reconstruct_path(
                came_from,
                end,
                draw_func
            )

            return True

        for neighbor in current.neighbors:

            temp_g = g_score[current] + 1

            if temp_g < g_score[neighbor]:

                came_from[neighbor] = current

                g_score[neighbor] = temp_g

                f_score[neighbor] = (
                    temp_g +
                    heuristic(
                        neighbor.get_pos(),
                        end.get_pos()
                    )
                )

                if neighbor not in open_set_hash:

                    count += 1

                    heapq.heappush(
                        open_set,
                        (
                            f_score[neighbor],
                            count,
                            neighbor
                        )
                    )

                    open_set_hash.add(neighbor)

                    if neighbor != end:

                        neighbor.make_open()

        draw_func()

        if current != start:

            current.make_closed()

    return False

# ======================================
# SIDE PANEL
# ======================================
def draw_side_panel(win, gps, sensor_data):

    panel = pygame.Rect(
        PANEL_X,
        0,
        WIDTH - PANEL_X,
        HEIGHT
    )

    pygame.draw.rect(
        win,
        DARK_BLUE,
        panel,
        border_radius=20
    )

    # TITLE BAR
    pygame.draw.rect(
        win,
        PURPLE,
        (PANEL_X, 0, WIDTH - PANEL_X, 70),
        border_top_left_radius=20,
        border_top_right_radius=20
    )

    title = TITLE_FONT.render(
        "AI DASHBOARD",
        True,
        WHITE
    )

    win.blit(title, (690, 18))

    # GPS
    gps_title = HEADING_FONT.render(
        "GPS LOCATION",
        True,
        YELLOW
    )

    win.blit(gps_title, (650, 100))

    lat = TEXT_FONT.render(
        f"Latitude  : {gps[0]:.4f}",
        True,
        WHITE
    )

    lon = TEXT_FONT.render(
        f"Longitude : {gps[1]:.4f}",
        True,
        WHITE
    )

    win.blit(lat, (650, 145))
    win.blit(lon, (650, 180))

    # SENSOR
    sensor_title = HEADING_FONT.render(
        "SENSOR DETECTION",
        True,
        YELLOW
    )

    win.blit(sensor_title, (650, 260))

    if len(sensor_data) == 0:

        no_obs = TEXT_FONT.render(
            "No Nearby Obstacles",
            True,
            GREEN
        )

        win.blit(no_obs, (650, 305))

    else:

        for i, obs in enumerate(sensor_data):

            obs_text = SMALL_FONT.render(
                f"Obstacle : {obs}",
                True,
                RED
            )

            win.blit(obs_text, (650, 305 + i * 20))

    # LEGEND
    legend_title = HEADING_FONT.render(
        "LEGEND",
        True,
        YELLOW
    )

    win.blit(legend_title, (650, 430))

    legends = [
        ("Start", GREEN),
        ("Destination", RED),
        ("Obstacle", BLACK),
        ("Visited", YELLOW),
        ("Path", BLUE),
        ("Open", ORANGE)
    ]

    for i, (name, color) in enumerate(legends):

        y = 470 + i * 28

        pygame.draw.rect(
            win,
            color,
            (650, y, 18, 18),
            border_radius=4
        )

        text = SMALL_FONT.render(
            name,
            True,
            WHITE
        )

        win.blit(text, (680, y))

    # CONTROLS
    controls_title = HEADING_FONT.render(
        "CONTROLS",
        True,
        YELLOW
    )

    win.blit(controls_title, (650, 640))

    controls = [
        "SPACE = Start AI",
        "R = Reset Grid"
    ]

    for i, txt in enumerate(controls):

        t = SMALL_FONT.render(
            txt,
            True,
            WHITE
        )

        win.blit(t, (650, 665 + i * 18))

# ======================================
# DRAW
# ======================================
def draw(win, grid, gps, sensor_data):

    win.fill(BG)

    for row in grid:

        for node in row:

            node.draw(win)

    draw_grid(win)

    draw_side_panel(win, gps, sensor_data)

    pygame.display.update()

# ======================================
# MAIN
# ======================================
def main():

    welcome_screen()

    grid = make_grid()

    start = grid[0][0]
    end = grid[ROWS - 1][ROWS - 1]

    start.make_start()
    end.make_end()

    generate_obstacles(grid)

    running = True
    algorithm_started = False

    while running:

        for row in grid:

            for node in row:

                node.update_neighbors(grid)

        gps = simulate_gps(start)

        sensor_data = simulate_sensor(grid, start)

        draw(screen, grid, gps, sensor_data)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_SPACE and not algorithm_started:

                    a_star(
                        lambda: draw(
                            screen,
                            grid,
                            gps,
                            sensor_data
                        ),
                        grid,
                        start,
                        end
                    )

                    algorithm_started = True

                if event.key == pygame.K_r:

                    grid = make_grid()

                    start = grid[0][0]
                    end = grid[ROWS - 1][ROWS - 1]

                    start.make_start()
                    end.make_end()

                    generate_obstacles(grid)

                    algorithm_started = False

        clock.tick(60)

    pygame.quit()

# ======================================
# RUN
# ======================================
if __name__ == "__main__":

    main()
