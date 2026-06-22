"""
俄罗斯方块 - 入口文件
运行方式: python main.py
依赖: pip install pygame
"""

import sys
import pygame
from settings import (
    CELL_SIZE, COLS, ROWS, SCREEN_WIDTH, SCREEN_HEIGHT,
    SIDEBAR_WIDTH, FPS, COLORS, TETROMINOES,
)
from game import GameState


class Renderer:
    """负责所有绘制操作"""

    def __init__(self, screen):
        self.screen = screen
        self.font_large = pygame.font.SysFont("simhei", 36, bold=True)
        self.font_medium = pygame.font.SysFont("simhei", 24)
        self.font_small = pygame.font.SysFont("simhei", 18)

    def draw_board(self, board):
        """绘制游戏面板"""
        board_rect = (0, 0, COLS * CELL_SIZE, ROWS * CELL_SIZE)
        pygame.draw.rect(self.screen, COLORS["bg"], board_rect)

        # 画网格线
        for r in range(ROWS + 1):
            y = r * CELL_SIZE
            pygame.draw.line(self.screen, COLORS["grid"], (0, y), (COLS * CELL_SIZE, y))
        for c in range(COLS + 1):
            x = c * CELL_SIZE
            pygame.draw.line(self.screen, COLORS["grid"], (x, 0), (x, ROWS * CELL_SIZE))

        # 画已固定的方块
        for r in range(ROWS):
            for c in range(COLS):
                if board.grid[r][c] is not None:
                    self._draw_cell(c, r, COLORS[board.grid[r][c]])

    def draw_piece(self, tetromino):
        """绘制当前活动方块"""
        color = COLORS[tetromino.shape_type]
        for col, row in tetromino.get_cells():
            if row >= 0:
                self._draw_cell(col, row, color)

    def draw_ghost(self, ghost_cells, shape_type):
        """绘制投影（半透明效果）"""
        color = COLORS[shape_type]
        ghost_color = tuple(c // 4 for c in color)
        for col, row in ghost_cells:
            if row >= 0:
                self._draw_cell(col, row, ghost_color, border=True)

    def draw_sidebar(self, game_state):
        """绘制右侧信息栏"""
        x_offset = COLS * CELL_SIZE + 15

        # 分隔线
        pygame.draw.line(
            self.screen, COLORS["gray"],
            (COLS * CELL_SIZE, 0),
            (COLS * CELL_SIZE, SCREEN_HEIGHT), 2
        )

        # 分数
        self._draw_text("分数", x_offset, 20, self.font_medium, COLORS["white"])
        self._draw_text(str(game_state.score), x_offset, 50, self.font_large, COLORS["I"])

        # 等级
        self._draw_text("等级", x_offset, 110, self.font_medium, COLORS["white"])
        self._draw_text(str(game_state.level), x_offset, 140, self.font_large, COLORS["L"])

        # 消除行数
        self._draw_text("行数", x_offset, 200, self.font_medium, COLORS["white"])
        self._draw_text(str(game_state.lines), x_offset, 230, self.font_large, COLORS["S"])

        # 下一个方块预览
        self._draw_text("下一个", x_offset, 310, self.font_medium, COLORS["white"])
        self._draw_preview(game_state.next_piece, x_offset + 10, 350)

        # 操作说明
        instructions = [
            "← → 移动",
            "↑ 旋转",
            "↓ 加速",
            "空格 硬降",
            "P 暂停",
            "R 重新开始",
            "ESC 退出",
        ]
        y = 470
        for text in instructions:
            self._draw_text(text, x_offset, y, self.font_small, COLORS["gray"])
            y += 22

    def _draw_preview(self, piece, x, y):
        """绘制小方块预览"""
        color = COLORS[piece.shape_type]
        for dc, dr in TETROMINOES[piece.shape_type][0]:
            rect = pygame.Rect(x + dc * 22, y + dr * 22, 20, 20)
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, COLORS["white"], rect, 1)

    def _draw_cell(self, col, row, color, border=False):
        """绘制单个格子"""
        x = col * CELL_SIZE
        y = row * CELL_SIZE
        rect = pygame.Rect(x + 1, y + 1, CELL_SIZE - 2, CELL_SIZE - 2)

        if border:
            pygame.draw.rect(self.screen, color, rect, 2)
        else:
            pygame.draw.rect(self.screen, color, rect)
            # 高光效果
            highlight = tuple(min(255, c + 40) for c in color)
            pygame.draw.line(self.screen, highlight, (x + 2, y + 2), (x + CELL_SIZE - 3, y + 2))
            pygame.draw.line(self.screen, highlight, (x + 2, y + 2), (x + 2, y + CELL_SIZE - 3))

    def _draw_text(self, text, x, y, font, color):
        surface = font.render(text, True, color)
        self.screen.blit(surface, (x, y))

    def draw_overlay(self, text, sub_text=None):
        """绘制全屏覆盖提示（暂停/游戏结束）"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))

        self._draw_text_centered(text, SCREEN_HEIGHT // 2 - 30, self.font_large, COLORS["white"])
        if sub_text:
            self._draw_text_centered(sub_text, SCREEN_HEIGHT // 2 + 20, self.font_small, COLORS["gray"])

    def _draw_text_centered(self, text, y, font, color):
        surface = font.render(text, True, color)
        rect = surface.get_rect(center=(SCREEN_WIDTH // 2, y))
        self.screen.blit(surface, rect)


class Game:
    """主游戏类 - 事件循环与调度"""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("俄罗斯方块")
        self.clock = pygame.time.Clock()
        self.renderer = Renderer(self.screen)
        self.game_state = GameState()
        self.running = True

        # 控制参数
        self.das_delay = 170    # 延迟自动移位初始延迟(ms)
        self.das_rate = 50      # 自动移位速率(ms)
        self.das_direction = 0
        self.das_timer = 0
        self.das_active = False

    def run(self):
        """主循环"""
        while self.running:
            dt = self.clock.tick(FPS)
            self._handle_events()
            self._update(dt)
            self._draw()
        pygame.quit()
        sys.exit()

    def _handle_events(self):
        """处理输入事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                self._on_key_down(event.key)

            if event.type == pygame.KEYUP:
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    if event.key == pygame.K_LEFT and self.das_direction == -1:
                        self.das_direction = 0
                    elif event.key == pygame.K_RIGHT and self.das_direction == 1:
                        self.das_direction = 0

    def _on_key_down(self, key):
        """按键按下处理"""
        gs = self.game_state

        if key == pygame.K_ESCAPE:
            self.running = False

        elif key == pygame.K_r:
            gs.reset()

        elif key == pygame.K_p:
            gs.toggle_pause()

        if gs.state != GameState.PLAYING:
            return

        if key == pygame.K_LEFT:
            gs.move(-1, 0)
            self.das_direction = -1
            self.das_timer = 0
            self.das_active = False

        elif key == pygame.K_RIGHT:
            gs.move(1, 0)
            self.das_direction = 1
            self.das_timer = 0
            self.das_active = False

        elif key == pygame.K_DOWN:
            if gs.move(0, 1):
                gs.score += 1  # 软降加分

        elif key == pygame.K_UP:
            gs.rotate()

        elif key == pygame.K_SPACE:
            gs.hard_drop()

    def _update(self, dt):
        """更新游戏状态"""
        gs = self.game_state
        if gs.state != GameState.PLAYING:
            return

        # DAS（延迟自动移位）处理
        if self.das_direction != 0:
            self.das_timer += dt
            if not self.das_active and self.das_timer >= self.das_delay:
                self.das_active = True
                self.das_timer = 0
            if self.das_active and self.das_timer >= self.das_rate:
                gs.move(self.das_direction, 0)
                self.das_timer = 0

        # 自然下落
        gs.drop_timer += dt
        if gs.drop_timer >= gs.drop_interval:
            gs.drop_timer = 0
            if not gs.move(0, 1):
                gs.lock_and_advance()

    def _draw(self):
        """渲染画面"""
        self.screen.fill(COLORS["black"])
        gs = self.game_state

        self.renderer.draw_board(gs.board)

        if gs.state == GameState.PLAYING:
            self.renderer.draw_ghost(gs.get_ghost(), gs.current.shape_type)
            self.renderer.draw_piece(gs.current)

        self.renderer.draw_sidebar(gs)

        if gs.state == GameState.PAUSED:
            self.renderer.draw_overlay("暂 停", "按 P 继续")

        elif gs.state == GameState.GAME_OVER:
            self.renderer.draw_overlay("游戏结束", f"最终得分: {gs.score}  按 R 重新开始")

        pygame.display.flip()


if __name__ == "__main__":
    game = Game()
    game.run()
