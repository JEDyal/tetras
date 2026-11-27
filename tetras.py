import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Game constants
SCREEN_WIDTH = 300
SCREEN_HEIGHT = 600
GRID_SIZE = 30
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)

COLORS = [CYAN, BLUE, ORANGE, YELLOW, GREEN, MAGENTA, RED]

# Tetromino shapes (4 rotations each)
SHAPES = [
    # I
    [[(0, 0), (1, 0), (2, 0), (3, 0)],
     [(0, 0), (0, 1), (0, 2), (0, 3)]],
    # O
    [[(0, 0), (1, 0), (0, 1), (1, 1)]],
    # T
    [[(1, 0), (0, 1), (1, 1), (2, 1)],
     [(0, 0), (0, 1), (1, 1), (0, 2)],
     [(0, 1), (1, 1), (2, 1), (1, 2)],
     [(1, 0), (0, 1), (1, 1), (1, 2)]],
    # S
    [[(1, 0), (2, 0), (0, 1), (1, 1)],
     [(0, 0), (0, 1), (1, 1), (1, 2)]],
    # Z
    [[(0, 0), (1, 0), (1, 1), (2, 1)],
     [(1, 0), (0, 1), (1, 1), (0, 2)]],
    # J
    [[(0, 0), (0, 1), (1, 1), (2, 1)],
     [(0, 0), (1, 0), (0, 1), (0, 2)],
     [(0, 1), (1, 1), (2, 1), (2, 0)],
     [(0, 2), (0, 1), (1, 1), (2, 1)]],
    # L
    [[(2, 0), (0, 1), (1, 1), (2, 1)],
     [(0, 0), (0, 1), (0, 2), (1, 2)],
     [(0, 1), (1, 1), (2, 1), (0, 2)],
     [(0, 0), (1, 0), (1, 1), (1, 2)]]
]

class Tetromino:
    def __init__(self):
        self.shape_index = random.randint(0, len(SHAPES) - 1)
        self.rotation = 0
        self.color = COLORS[self.shape_index]
        self.x = GRID_WIDTH // 2
        self.y = 0

    def get_blocks(self):
        shape = SHAPES[self.shape_index]
        rotation_shape = shape[self.rotation % len(shape)]
        return [(self.x + x, self.y + y) for x, y in rotation_shape]

    def rotate(self):
        self.rotation = (self.rotation + 1) % len(SHAPES[self.shape_index])

    def move_left(self):
        self.x -= 1

    def move_right(self):
        self.x += 1

    def move_down(self):
        self.y += 1

    def move_up(self):
        self.y -= 1


class TetrisGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Tetris.1.1")
        self.clock = pygame.time.Clock()
        self.reset_game()

    def reset_game(self):
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = Tetromino()
        self.score = 0
        self.game_over = False
        self.paused = True
        self.fall_speed = 0.01  # Slower fall speed
        self.fall_counter = 0

    def is_valid_position(self, blocks):
        for x, y in blocks:
            if x < 0 or x >= GRID_WIDTH or y >= GRID_HEIGHT:
                return False
            if y >= 0 and self.grid[y][x] != 0:
                return False
        return True

    def place_piece(self):
        for x, y in self.current_piece.get_blocks():
            if y >= 0:
                self.grid[y][x] = self.current_piece.color
        self.clear_lines()
        self.current_piece = Tetromino()
        if not self.is_valid_position(self.current_piece.get_blocks()):
            self.game_over = True

    def clear_lines(self):
        lines_to_clear = []
        for y in range(GRID_HEIGHT):
            if all(self.grid[y][x] != 0 for x in range(GRID_WIDTH)):
                lines_to_clear.append(y)

        for y in sorted(lines_to_clear, reverse=True):
            del self.grid[y]
            self.grid.insert(0, [0 for _ in range(GRID_WIDTH)])
            self.score += 100

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    if not self.game_over:
                        self.paused = not self.paused
                elif self.game_over:
                    if event.key == pygame.K_SPACE:
                        self.reset_game()
                elif not self.paused:
                    if event.key == pygame.K_LEFT:
                        self.current_piece.move_left()
                        if not self.is_valid_position(self.current_piece.get_blocks()):
                            self.current_piece.move_right()
                    elif event.key == pygame.K_RIGHT:
                        self.current_piece.move_right()
                        if not self.is_valid_position(self.current_piece.get_blocks()):
                            self.current_piece.move_left()
                    elif event.key == pygame.K_DOWN:
                        self.current_piece.move_down()
                        if not self.is_valid_position(self.current_piece.get_blocks()):
                            self.current_piece.move_up()
                    elif event.key == pygame.K_UP:
                        self.current_piece.rotate()
                        if not self.is_valid_position(self.current_piece.get_blocks()):
                            self.current_piece.rotation -= 1
        return True

    def update(self):
        if not self.game_over and not self.paused:
            self.fall_counter += self.fall_speed
            if self.fall_counter >= 1:
                self.fall_counter = 0
                self.current_piece.move_down()
                if not self.is_valid_position(self.current_piece.get_blocks()):
                    self.current_piece.move_up()
                    self.place_piece()

    def draw(self):
        self.screen.fill(BLACK)

        # Draw grid
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
                if self.grid[y][x] != 0:
                    pygame.draw.rect(self.screen, self.grid[y][x], rect)
                pygame.draw.rect(self.screen, GRAY, rect, 1)

        # Draw current piece
        for x, y in self.current_piece.get_blocks():
            if y >= 0:
                rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
                pygame.draw.rect(self.screen, self.current_piece.color, rect)
                pygame.draw.rect(self.screen, WHITE, rect, 2)

        # Draw score
        font = pygame.font.Font(None, 24)
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))

        if self.paused:
            font_large = pygame.font.Font(None, 48)
            pause_text = font_large.render("PAUSED", True, YELLOW)
            self.screen.blit(pause_text, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 30))

            font_small = pygame.font.Font(None, 24)
            resume_text = font_small.render("P to Resume", True, WHITE)
            self.screen.blit(resume_text, (SCREEN_WIDTH // 2 - 70, SCREEN_HEIGHT // 2 + 30))

        if self.game_over:
            font_large = pygame.font.Font(None, 48)
            game_over_text = font_large.render("GAME OVER", True, RED)
            self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 - 60))

            font_small = pygame.font.Font(None, 32)
            restart_text = font_small.render("SPACE to Restart", True, WHITE)
            self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - 110, SCREEN_HEIGHT // 2 + 20))

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = TetrisGame()
    game.run()
