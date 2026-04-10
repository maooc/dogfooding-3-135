"""
贪吃蛇游戏 (Snake Game)
使用 Pygame 实现的经典贪吃蛇游戏，包含现代化的改进和流畅的游戏体验。

功能特点：
- 800x600 像素游戏窗口
- 方向键控制蛇的移动
- 防止反向移动的智能控制
- 三种游戏状态：开始界面、游戏中、游戏结束
- 10 FPS 的游戏速度
"""

import pygame
import random
import sys
from enum import Enum, auto
from typing import List, Tuple, Optional

# 初始化 Pygame
pygame.init()

# 游戏常量配置
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
CELL_SIZE = 20
FPS = 10

# 颜色定义 (RGB)
COLOR_BACKGROUND = (30, 30, 30)       # 深灰色背景
COLOR_GRID = (50, 50, 50)             # 网格线颜色
COLOR_SNAKE_HEAD = (100, 255, 100)    # 蛇头 - 亮绿色
COLOR_SNAKE_BODY = (50, 200, 50)      # 蛇身 - 绿色
COLOR_SNAKE_OUTLINE = (30, 150, 30)   # 蛇身边框
COLOR_FOOD = (255, 80, 80)            # 食物 - 红色
COLOR_FOOD_GLOW = (255, 120, 120)     # 食物光晕
COLOR_TEXT = (255, 255, 255)          # 白色文字
COLOR_TEXT_SHADOW = (0, 0, 0)         # 文字阴影
COLOR_TITLE = (100, 255, 150)         # 标题颜色


class Direction(Enum):
    """蛇的移动方向枚举"""
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class GameState(Enum):
    """游戏状态枚举"""
    START = auto()      # 开始界面
    PLAYING = auto()    # 游戏进行中
    GAME_OVER = auto()  # 游戏结束


class Snake:
    """
    蛇类 - 管理蛇的状态、移动和渲染
    
    属性:
        body: 蛇身各节段的坐标列表，从头部到尾部
        direction: 当前移动方向
        grow_pending: 待生长的节段数（吃到食物后增加）
    """
    
    def __init__(self, start_pos: Tuple[int, int], initial_length: int = 3):
        """
        初始化蛇
        
        Args:
            start_pos: 蛇头的初始位置 (x, y)
            initial_length: 蛇的初始长度
        """
        x, y = start_pos
        # 蛇身从头部向尾部排列
        self.body: List[Tuple[int, int]] = [
            (x - i * CELL_SIZE, y) for i in range(initial_length)
        ]
        self.direction = Direction.RIGHT
        self.grow_pending = 0
    
    @property
    def head(self) -> Tuple[int, int]:
        """获取蛇头位置"""
        return self.body[0]
    
    @property
    def length(self) -> int:
        """获取蛇的长度"""
        return len(self.body)
    
    def can_change_direction(self, new_direction: Direction) -> bool:
        """
        检查是否可以改变到指定方向
        防止蛇直接反向移动
        
        Args:
            new_direction: 想要改变的方向
            
        Returns:
            是否允许改变方向
        """
        # 获取当前方向的向量
        current_dx, current_dy = self.direction.value
        new_dx, new_dy = new_direction.value
        
        # 如果新方向与当前方向相反，则不允许
        return not (current_dx == -new_dx and current_dy == -new_dy)
    
    def change_direction(self, new_direction: Direction) -> bool:
        """
        尝试改变蛇的移动方向
        
        Args:
            new_direction: 新方向
            
        Returns:
            是否成功改变方向
        """
        if self.can_change_direction(new_direction):
            self.direction = new_direction
            return True
        return False
    
    def move(self) -> Tuple[int, int]:
        """
        移动蛇一步
        
        Returns:
            新的蛇头位置
        """
        # 计算新蛇头位置
        head_x, head_y = self.head
        dx, dy = self.direction.value
        new_head = (head_x + dx * CELL_SIZE, head_y + dy * CELL_SIZE)
        
        # 插入新蛇头
        self.body.insert(0, new_head)
        
        # 如果没有待生长的节段，移除尾部
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.body.pop()
        
        return new_head
    
    def grow(self, amount: int = 1):
        """
        增加蛇的长度
        
        Args:
            amount: 增加的长度
        """
        self.grow_pending += amount
    
    def check_self_collision(self) -> bool:
        """
        检查蛇头是否撞到自己的身体
        
        Returns:
            是否发生碰撞
        """
        return self.head in self.body[1:]
    
    def check_wall_collision(self, width: int, height: int) -> bool:
        """
        检查蛇头是否撞到墙壁
        
        Args:
            width: 游戏区域宽度
            height: 游戏区域高度
            
        Returns:
            是否发生碰撞
        """
        head_x, head_y = self.head
        return head_x < 0 or head_x >= width or head_y < 0 or head_y >= height
    
    def check_collision(self, width: int, height: int) -> bool:
        """
        检查蛇是否发生碰撞（墙壁或自身）
        
        Args:
            width: 游戏区域宽度
            height: 游戏区域高度
            
        Returns:
            是否发生碰撞
        """
        return self.check_wall_collision(width, height) or self.check_self_collision()
    
    def draw(self, surface: pygame.Surface):
        """
        在指定表面上绘制蛇
        
        Args:
            surface: 绘制的目标表面
        """
        for i, segment in enumerate(self.body):
            x, y = segment
            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
            
            if i == 0:
                # 绘制蛇头 - 使用更亮的颜色
                pygame.draw.rect(surface, COLOR_SNAKE_HEAD, rect)
                pygame.draw.rect(surface, COLOR_SNAKE_OUTLINE, rect, 2)
                
                # 绘制眼睛
                self._draw_eyes(surface, x, y)
            else:
                # 绘制蛇身 - 颜色渐变效果
                gradient = max(0.5, 1 - i * 0.05)
                body_color = (
                    int(COLOR_SNAKE_BODY[0] * gradient),
                    int(COLOR_SNAKE_BODY[1] * gradient),
                    int(COLOR_SNAKE_BODY[2] * gradient)
                )
                pygame.draw.rect(surface, body_color, rect)
                pygame.draw.rect(surface, COLOR_SNAKE_OUTLINE, rect, 1)
    
    def _draw_eyes(self, surface: pygame.Surface, x: int, y: int):
        """
        根据移动方向绘制蛇的眼睛
        
        Args:
            surface: 绘制的目标表面
            x: 蛇头 x 坐标
            y: 蛇头 y 坐标
        """
        eye_size = 4
        eye_offset = 5
        
        # 根据方向确定眼睛位置
        if self.direction == Direction.RIGHT:
            eye1_pos = (x + CELL_SIZE - 6, y + eye_offset)
            eye2_pos = (x + CELL_SIZE - 6, y + CELL_SIZE - eye_offset - eye_size)
        elif self.direction == Direction.LEFT:
            eye1_pos = (x + 4, y + eye_offset)
            eye2_pos = (x + 4, y + CELL_SIZE - eye_offset - eye_size)
        elif self.direction == Direction.UP:
            eye1_pos = (x + eye_offset, y + 4)
            eye2_pos = (x + CELL_SIZE - eye_offset - eye_size, y + 4)
        else:  # DOWN
            eye1_pos = (x + eye_offset, y + CELL_SIZE - 6)
            eye2_pos = (x + CELL_SIZE - eye_offset - eye_size, y + CELL_SIZE - 6)
        
        # 绘制眼睛（白色底 + 黑色瞳孔）
        for eye_pos in [eye1_pos, eye2_pos]:
            pygame.draw.rect(surface, (255, 255, 255), 
                           (eye_pos[0], eye_pos[1], eye_size, eye_size))
            pygame.draw.rect(surface, (0, 0, 0),
                           (eye_pos[0] + 1, eye_pos[1] + 1, eye_size - 2, eye_size - 2))


class Food:
    """
    食物类 - 管理食物的位置和渲染
    
    属性:
        position: 食物的位置 (x, y)
    """
    
    def __init__(self):
        """初始化食物（位置将在 spawn 方法中设置）"""
        self.position: Optional[Tuple[int, int]] = None
    
    def spawn(self, width: int, height: int, snake_body: List[Tuple[int, int]]) -> Tuple[int, int]:
        """
        在游戏区域内随机生成食物，确保不生成在蛇身上
        
        Args:
            width: 游戏区域宽度
            height: 游戏区域高度
            snake_body: 蛇身各节段位置列表
            
        Returns:
            食物的新位置
        """
        # 计算网格数量
        cols = width // CELL_SIZE
        rows = height // CELL_SIZE
        
        # 获取所有可用位置
        available_positions = [
            (x * CELL_SIZE, y * CELL_SIZE)
            for x in range(cols)
            for y in range(rows)
            if (x * CELL_SIZE, y * CELL_SIZE) not in snake_body
        ]
        
        # 随机选择一个位置
        self.position = random.choice(available_positions)
        return self.position
    
    def draw(self, surface: pygame.Surface):
        """
        在指定表面上绘制食物
        
        Args:
            surface: 绘制的目标表面
        """
        if self.position is None:
            return
            
        x, y = self.position
        center = (x + CELL_SIZE // 2, y + CELL_SIZE // 2)
        
        # 绘制光晕效果
        pygame.draw.circle(surface, COLOR_FOOD_GLOW, center, CELL_SIZE // 2 + 2)
        # 绘制食物主体
        pygame.draw.circle(surface, COLOR_FOOD, center, CELL_SIZE // 2 - 1)


class Game:
    """
    游戏主类 - 管理游戏状态、主循环和渲染
    
    负责：
    - 初始化 Pygame 和创建窗口
    - 管理游戏状态（开始、进行中、结束）
    - 处理输入事件
    - 更新游戏逻辑
    - 渲染游戏画面
    """
    
    def __init__(self):
        """初始化游戏"""
        # 创建游戏窗口
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("贪吃蛇游戏 - Snake Game")
        
        # 创建时钟控制帧率
        self.clock = pygame.time.Clock()
        
        # 初始化字体
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        
        # 初始化游戏状态
        self.state = GameState.START
        self.score = 0
        self.high_score = 0
        
        # 初始化游戏对象
        self.snake: Optional[Snake] = None
        self.food: Optional[Food] = None
        
        # 按键映射
        self.key_to_direction = {
            pygame.K_UP: Direction.UP,
            pygame.K_DOWN: Direction.DOWN,
            pygame.K_LEFT: Direction.LEFT,
            pygame.K_RIGHT: Direction.RIGHT,
            pygame.K_w: Direction.UP,
            pygame.K_s: Direction.DOWN,
            pygame.K_a: Direction.LEFT,
            pygame.K_d: Direction.RIGHT,
        }
    
    def reset_game(self):
        """重置游戏状态，开始新游戏"""
        # 计算初始位置（屏幕中央）
        start_x = (WINDOW_WIDTH // 2 // CELL_SIZE) * CELL_SIZE
        start_y = (WINDOW_HEIGHT // 2 // CELL_SIZE) * CELL_SIZE
        
        # 创建蛇和食物
        self.snake = Snake((start_x, start_y), initial_length=3)
        self.food = Food()
        self.food.spawn(WINDOW_WIDTH, WINDOW_HEIGHT, self.snake.body)
        
        self.score = 0
        self.state = GameState.PLAYING
    
    def handle_events(self) -> bool:
        """
        处理输入事件
        
        Returns:
            是否继续运行游戏（False 表示退出）
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                # ESC 键退出游戏
                if event.key == pygame.K_ESCAPE:
                    return False
                
                # 根据游戏状态处理按键
                if self.state == GameState.START:
                    # 开始界面按任意键开始游戏
                    self.reset_game()
                
                elif self.state == GameState.PLAYING:
                    # 游戏中处理方向键
                    if event.key in self.key_to_direction:
                        new_direction = self.key_to_direction[event.key]
                        self.snake.change_direction(new_direction)
                
                elif self.state == GameState.GAME_OVER:
                    # 游戏结束界面按任意键重新开始
                    if event.key == pygame.K_SPACE:
                        self.reset_game()
                    elif event.key == pygame.K_RETURN:
                        self.state = GameState.START
        
        return True
    
    def update(self):
        """更新游戏逻辑"""
        if self.state != GameState.PLAYING:
            return
        
        # 移动蛇
        self.snake.move()
        
        # 检查是否吃到食物
        if self.snake.head == self.food.position:
            self.snake.grow()
            self.score += 10
            self.food.spawn(WINDOW_WIDTH, WINDOW_HEIGHT, self.snake.body)
        
        # 检查碰撞
        if self.snake.check_collision(WINDOW_WIDTH, WINDOW_HEIGHT):
            self.state = GameState.GAME_OVER
            if self.score > self.high_score:
                self.high_score = self.score
    
    def draw_grid(self):
        """绘制背景网格"""
        for x in range(0, WINDOW_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, COLOR_GRID, (x, 0), (x, WINDOW_HEIGHT))
        for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, COLOR_GRID, (0, y), (WINDOW_WIDTH, y))
    
    def draw_text_with_shadow(self, text: str, font: pygame.font.Font, 
                              color: Tuple[int, int, int], 
                              x: int, y: int, center: bool = True):
        """
        绘制带阴影的文字
        
        Args:
            text: 要绘制的文字
            font: 字体对象
            color: 文字颜色
            x: x 坐标
            y: y 坐标
            center: 是否居中显示
        """
        text_surface = font.render(text, True, color)
        shadow_surface = font.render(text, True, COLOR_TEXT_SHADOW)
        
        if center:
            rect = text_surface.get_rect(center=(x, y))
            shadow_rect = shadow_surface.get_rect(center=(x + 2, y + 2))
        else:
            rect = text_surface.get_rect(topleft=(x, y))
            shadow_rect = shadow_surface.get_rect(topleft=(x + 2, y + 2))
        
        self.screen.blit(shadow_surface, shadow_rect)
        self.screen.blit(text_surface, rect)
    
    def draw(self):
        """渲染游戏画面"""
        # 填充背景
        self.screen.fill(COLOR_BACKGROUND)
        
        if self.state == GameState.START:
            self.draw_start_screen()
        elif self.state == GameState.PLAYING:
            self.draw_playing_screen()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over_screen()
        
        # 更新显示
        pygame.display.flip()
    
    def draw_start_screen(self):
        """绘制开始界面"""
        # 绘制标题
        self.draw_text_with_shadow(
            "贪吃蛇", self.font_large, COLOR_TITLE, 
            WINDOW_WIDTH // 2, WINDOW_HEIGHT // 3
        )
        
        # 绘制副标题
        self.draw_text_with_shadow(
            "SNAKE GAME", self.font_medium, (150, 255, 150),
            WINDOW_WIDTH // 2, WINDOW_HEIGHT // 3 + 60
        )
        
        # 绘制操作说明
        instructions = [
            "使用方向键或 WASD 控制蛇的移动",
            "",
            "按任意键开始游戏"
        ]
        
        y_offset = WINDOW_HEIGHT // 2
        for line in instructions:
            if line:
                self.draw_text_with_shadow(
                    line, self.font_small, COLOR_TEXT,
                    WINDOW_WIDTH // 2, y_offset
                )
            y_offset += 40
    
    def draw_playing_screen(self):
        """绘制游戏进行中的画面"""
        # 绘制网格
        self.draw_grid()
        
        # 绘制食物和蛇
        self.food.draw(self.screen)
        self.snake.draw(self.screen)
        
        # 绘制分数
        score_text = f"分数: {self.score}"
        self.draw_text_with_shadow(
            score_text, self.font_small, COLOR_TEXT,
            80, 30, center=False
        )
        
        # 绘制最高分
        high_score_text = f"最高分: {self.high_score}"
        self.draw_text_with_shadow(
            high_score_text, self.font_small, COLOR_TEXT,
            WINDOW_WIDTH - 150, 30, center=False
        )
    
    def draw_game_over_screen(self):
        """绘制游戏结束界面"""
        # 绘制半透明背景
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        # 绘制游戏结束文字
        self.draw_text_with_shadow(
            "游戏结束", self.font_large, (255, 80, 80),
            WINDOW_WIDTH // 2, WINDOW_HEIGHT // 3
        )
        
        # 绘制最终分数
        self.draw_text_with_shadow(
            f"最终分数: {self.score}", self.font_medium, COLOR_TEXT,
            WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
        )
        
        # 显示是否打破记录
        if self.score >= self.high_score and self.score > 0:
            self.draw_text_with_shadow(
                "新纪录!", self.font_medium, (255, 215, 0),
                WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 50
            )
        
        # 绘制重新开始提示
        self.draw_text_with_shadow(
            "按空格键重新开始", self.font_small, COLOR_TEXT,
            WINDOW_WIDTH // 2, WINDOW_HEIGHT * 2 // 3
        )
        
        self.draw_text_with_shadow(
            "按回车键返回主菜单", self.font_small, COLOR_TEXT,
            WINDOW_WIDTH // 2, WINDOW_HEIGHT * 2 // 3 + 40
        )
    
    def run(self):
        """游戏主循环"""
        running = True
        
        while running:
            # 处理事件
            running = self.handle_events()
            
            # 更新游戏逻辑
            self.update()
            
            # 渲染画面
            self.draw()
            
            # 控制帧率
            self.clock.tick(FPS)
        
        # 退出游戏
        pygame.quit()
        sys.exit()


def main():
    """程序入口点"""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
