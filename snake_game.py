"""
贪吃蛇游戏 - Pygame 实现
经典贪吃蛇游戏，包含现代化的游戏体验
"""

import pygame
import random
from enum import Enum
from typing import List, Tuple


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class GameState(Enum):
    START = 1
    PLAYING = 2
    GAME_OVER = 3


class Snake:
    def __init__(self, screen_width: int, screen_height: int, segment_size: int):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.segment_size = segment_size
        self.reset()

    def reset(self):
        center_x = self.screen_width // 2
        center_y = self.screen_height // 2
        self.body: List[Tuple[int, int]] = [
            (center_x - i * self.segment_size, center_y)
            for i in range(3)
        ]
        self.direction = Direction.RIGHT
        self.grow_pending = False

    def get_head(self) -> Tuple[int, int]:
        return self.body[0]

    def change_direction(self, new_direction: Direction):
        opposite = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
        }
        if new_direction != opposite.get(self.direction):
            self.direction = new_direction

    def move(self):
        head_x, head_y = self.get_head()
        dx, dy = self.direction.value
        new_head = (
            head_x + dx * self.segment_size,
            head_y + dy * self.segment_size
        )
        self.body.insert(0, new_head)
        if not self.grow_pending:
            self.body.pop()
        self.grow_pending = False

    def grow(self):
        self.grow_pending = True

    def check_wall_collision(self) -> bool:
        head_x, head_y = self.get_head()
        if head_x < 0 or head_x >= self.screen_width:
            return True
        if head_y < 0 or head_y >= self.screen_height:
            return True
        return False

    def check_self_collision(self) -> bool:
        head = self.get_head()
        return head in self.body[1:]

    def check_collision_with(self, position: Tuple[int, int]) -> bool:
        return position in self.body


class Food:
    def __init__(self, screen_width: int, screen_height: int, segment_size: int):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.segment_size = segment_size
        self.position: Tuple[int, int] = (0, 0)

    def spawn(self, snake: Snake):
        max_x = self.screen_width // self.segment_size
        max_y = self.screen_height // self.segment_size
        while True:
            x = random.randint(0, max_x - 1) * self.segment_size
            y = random.randint(0, max_y - 1) * self.segment_size
            if not snake.check_collision_with((x, y)):
                self.position = (x, y)
                break


class Game:
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 600
    SEGMENT_SIZE = 20
    FPS = 10

    COLORS = {
        'background': (20, 20, 30),
        'snake_body': (34, 139, 34),
        'snake_head': (50, 205, 50),
        'food': (220, 20, 60),
        'text': (255, 255, 255),
        'score': (255, 215, 0),
    }

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pygame.display.set_caption('贪吃蛇游戏')
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)

        self.snake = Snake(self.SCREEN_WIDTH, self.SCREEN_HEIGHT, self.SEGMENT_SIZE)
        self.food = Food(self.SCREEN_WIDTH, self.SCREEN_HEIGHT, self.SEGMENT_SIZE)
        self.state = GameState.START
        self.score = 0
        self.food.spawn(self.snake)

    def handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.START:
                    self.start_game()
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_SPACE:
                        self.restart_game()
                elif self.state == GameState.PLAYING:
                    self.handle_direction_input(event.key)
        return True

    def handle_direction_input(self, key):
        direction_map = {
            pygame.K_UP: Direction.UP,
            pygame.K_DOWN: Direction.DOWN,
            pygame.K_LEFT: Direction.LEFT,
            pygame.K_RIGHT: Direction.RIGHT,
        }
        if key in direction_map:
            self.snake.change_direction(direction_map[key])

    def start_game(self):
        self.state = GameState.PLAYING

    def restart_game(self):
        self.snake.reset()
        self.food.spawn(self.snake)
        self.score = 0
        self.state = GameState.PLAYING

    def update(self):
        if self.state != GameState.PLAYING:
            return

        self.snake.move()

        if self.snake.get_head() == self.food.position:
            self.snake.grow()
            self.score += 10
            self.food.spawn(self.snake)

        if self.snake.check_wall_collision() or self.snake.check_self_collision():
            self.state = GameState.GAME_OVER

    def render(self):
        self.screen.fill(self.COLORS['background'])

        if self.state == GameState.START:
            self.render_start_screen()
        elif self.state == GameState.PLAYING:
            self.render_game()
        elif self.state == GameState.GAME_OVER:
            self.render_game_over()

        pygame.display.flip()

    def render_start_screen(self):
        title = self.font_large.render('贪吃蛇', True, self.COLORS['text'])
        title_rect = title.get_rect(center=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT // 3))
        self.screen.blit(title, title_rect)

        hint = self.font_medium.render('按任意键开始游戏', True, self.COLORS['text'])
        hint_rect = hint.get_rect(center=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT // 2))
        self.screen.blit(hint, hint_rect)

        controls = self.font_small.render('使用方向键控制移动', True, self.COLORS['text'])
        controls_rect = controls.get_rect(center=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT * 2 // 3))
        self.screen.blit(controls, controls_rect)

    def render_game(self):
        self.render_snake()
        self.render_food()
        self.render_score()

    def render_snake(self):
        for i, segment in enumerate(self.snake.body):
            color = self.COLORS['snake_head'] if i == 0 else self.COLORS['snake_body']
            rect = pygame.Rect(segment[0], segment[1], self.SEGMENT_SIZE, self.SEGMENT_SIZE)
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, (0, 0, 0), rect, 1)

    def render_food(self):
        rect = pygame.Rect(self.food.position[0], self.food.position[1], 
                          self.SEGMENT_SIZE, self.SEGMENT_SIZE)
        pygame.draw.rect(self.screen, self.COLORS['food'], rect)
        pygame.draw.rect(self.screen, (0, 0, 0), rect, 1)

    def render_score(self):
        score_text = self.font_small.render(f'得分: {self.score}', True, self.COLORS['score'])
        self.screen.blit(score_text, (10, 10))

    def render_game_over(self):
        self.render_game()

        overlay = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        game_over = self.font_large.render('游戏结束', True, self.COLORS['text'])
        game_over_rect = game_over.get_rect(center=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT // 3))
        self.screen.blit(game_over, game_over_rect)

        final_score = self.font_medium.render(f'最终得分: {self.score}', True, self.COLORS['score'])
        final_score_rect = final_score.get_rect(center=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT // 2))
        self.screen.blit(final_score, final_score_rect)

        restart = self.font_small.render('按空格键重新开始', True, self.COLORS['text'])
        restart_rect = restart.get_rect(center=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT * 2 // 3))
        self.screen.blit(restart, restart_rect)

    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.render()
            self.clock.tick(self.FPS)

        pygame.quit()


def main():
    game = Game()
    game.run()


if __name__ == '__main__':
    main()
