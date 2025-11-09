import tkinter
import random  
import time

ROWS = 25
COLS = 25
TILE_SIZE = 25

WINDOW_WIDTH = TILE_SIZE * COLS
WINDOW_HEIGHT = TILE_SIZE * ROWS

class Tile:
    def __init__(self, x, y):
        self.x = x
        self.y = y

# game window
window = tkinter.Tk()
window.title("Snake")
window.resizable(False, False)

canvas = tkinter.Canvas(window, bg="black", width=WINDOW_WIDTH, height=WINDOW_HEIGHT, borderwidth=0, highlightthickness=0)
canvas.pack()
window.update()

# center the window
window_width = window.winfo_width()
window_height = window.winfo_height()
screen_width = window.winfo_screenwidth()
screen_height = window.winfo_screenheight()
window.geometry(f"{window_width}x{window_height}+{int((screen_width/2)-(window_width/2))}+{int((screen_height/2)-(window_height/2))}")

# initialize game
snake = Tile(TILE_SIZE * 5, TILE_SIZE * 5)
food = Tile(TILE_SIZE * 10, TILE_SIZE * 10)
velocityX = 0
velocityY = 0
snake_body = []
game_over = False
score = 0

# speed control
game_speed = 150  # in ms
speed_up = None
speed_visible = False
game_started = False

# timers
game_start_time = None
last_speed_spawn = None  # last time a speed-up was spawned
speed_spawn_delay = 10   # 10s after start
speed_duration = 7       # stays for 7s
speed_respawn_delay = 20 # 20s between appearances
game_timer = 0           # elapsed time in seconds

def reset_game():
    global snake, food, velocityX, velocityY, snake_body, game_over, score
    global game_speed, speed_up, speed_visible, game_started, game_start_time, last_speed_spawn, game_timer
    snake = Tile(TILE_SIZE * 5, TILE_SIZE * 5)
    food = Tile(TILE_SIZE * 10, TILE_SIZE * 10)
    velocityX = 0
    velocityY = 0
    snake_body = []
    game_over = False
    score = 0
    game_speed = 150
    speed_up = None
    speed_visible = False
    game_started = False
    game_start_time = None
    last_speed_spawn = None
    game_timer = 0

def change_direction(e):
    global velocityX, velocityY, game_over, game_started, game_start_time

    # start game movement
    if not game_started and e.keysym in ["Up", "Down", "Left", "Right"]:
        game_started = True
        game_start_time = time.time()

    # restart game
    if game_over and e.keysym == "space":
        reset_game()
        return
    if game_over:
        return

    # movement control
    if e.keysym == "Up" and velocityY != 1:
        velocityX = 0
        velocityY = -1
    elif e.keysym == "Down" and velocityY != -1:
        velocityX = 0
        velocityY = 1
    elif e.keysym == "Left" and velocityX != 1:
        velocityX = -1
        velocityY = 0
    elif e.keysym == "Right" and velocityX != -1:
        velocityX = 1
        velocityY = 0

def spawn_speed_up():
    """Spawn speed-up at a random location."""
    global speed_up, speed_visible, last_speed_spawn
    speed_up = Tile(random.randint(0, COLS - 1) * TILE_SIZE,
                    random.randint(0, ROWS - 1) * TILE_SIZE)
    speed_visible = True
    last_speed_spawn = time.time()

def remove_speed_up():
    """Remove the speed-up if not collected."""
    global speed_up, speed_visible, last_speed_spawn
    speed_up = None
    speed_visible = False
    last_speed_spawn = time.time()  # reset timer for next spawn

def move():
    global snake, food, snake_body, game_over, score, game_speed, speed_up, speed_visible, last_speed_spawn

    if game_over:
        return

    # check boundaries
    if snake.x < 0 or snake.x >= WINDOW_WIDTH or snake.y < 0 or snake.y >= WINDOW_HEIGHT:
        game_over = True
        return

    # check self-collision
    for tile in snake_body:
        if snake.x == tile.x and snake.y == tile.y:
            game_over = True
            return

    # collision with food
    if snake.x == food.x and snake.y == food.y:
        snake_body.append(Tile(food.x, food.y))
        food.x = random.randint(0, COLS - 1) * TILE_SIZE
        food.y = random.randint(0, ROWS - 1) * TILE_SIZE
        score += 1

    # collision with speed-up
    if speed_visible and speed_up and snake.x == speed_up.x and snake.y == speed_up.y:
        remove_speed_up()
        game_speed = max(50, game_speed - 10)  # make faster (minimum 50ms)

    # update snake body
    for i in range(len(snake_body) - 1, - 1, - 1):
        tile = snake_body[i]
        if i == 0:
            tile.x = snake.x
            tile.y = snake.y
        else:
            prev_tile = snake_body[i - 1]
            tile.x = prev_tile.x
            tile.y = prev_tile.y

    # move snake
    snake.x += velocityX * TILE_SIZE
    snake.y += velocityY * TILE_SIZE

def draw():
    global speed_visible, last_speed_spawn, game_timer

    move()
    canvas.delete("all")

    # update timer while playing
    if game_started and not game_over:
        game_timer = int(time.time() - game_start_time)

    # draw food
    canvas.create_rectangle(food.x, food.y, food.x + TILE_SIZE, food.y + TILE_SIZE, fill='red')

    # draw snake
    canvas.create_rectangle(snake.x, snake.y, snake.x + TILE_SIZE, snake.y + TILE_SIZE, fill='lime green')
    for tile in snake_body:
        canvas.create_rectangle(tile.x, tile.y, tile.x + TILE_SIZE, tile.y + TILE_SIZE, fill='green')

    # handle speed-up logic
    now = time.time()

    if game_started:
        if not speed_visible:
            # first spawn 10s after game start
            if last_speed_spawn is None and now - game_start_time >= 10:
                spawn_speed_up()
            # respawn 20s after last disappearance
            elif last_speed_spawn and now - last_speed_spawn >= speed_respawn_delay:
                spawn_speed_up()
        else:
            # remove after 7 seconds visible
            if last_speed_spawn and now - last_speed_spawn >= speed_duration:
                remove_speed_up()

    # draw speed-up
    if speed_visible and speed_up:
        canvas.create_rectangle(speed_up.x, speed_up.y, speed_up.x + TILE_SIZE, speed_up.y + TILE_SIZE, fill='blue')

    # draw text
    if game_over:
        canvas.create_text(WINDOW_WIDTH/2, WINDOW_HEIGHT/2 - 100, font="Arial 30", text=f"Game Over", fill="white")
        canvas.create_text(WINDOW_WIDTH/2, WINDOW_HEIGHT/2, font="Arial 20", text=f"Score: {score}", fill="white")
        canvas.create_text(WINDOW_WIDTH/2, WINDOW_HEIGHT/2 + 40, font="Arial 20", text=f"Time: {game_timer}s", fill="white")
        canvas.create_text(WINDOW_WIDTH/2, WINDOW_HEIGHT/2 + 150, font="Arial 20", text="Press SPACE to start", fill="white")
    else:
        canvas.create_text(40, 20, font="Arial 10", text=f"Score: {score}", fill="white")
        canvas.create_text(WINDOW_WIDTH / 2, 20, font="Arial 10", text=f"Time: {game_timer}s", fill="white")
        canvas.create_text(WINDOW_WIDTH - 70, 20, font="Arial 10", text=f"Speed: {game_speed}ms", fill="white")

    window.after(game_speed, draw)

draw()
window.bind("<KeyRelease>", change_direction)
window.mainloop()
