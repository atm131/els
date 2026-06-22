"""
游戏逻辑控制 - 状态管理、分数、等级、游戏循环
"""

from settings import LINE_SCORES, LINES_PER_LEVEL, get_drop_interval
from board import Board
from tetromino import BagRandomizer


class GameState:
    """管理游戏状态"""
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"

    def __init__(self):
        self.reset()

    def reset(self):
        """重置游戏"""
        self.board = Board()
        self.bag = BagRandomizer()
        self.score = 0
        self.level = 1
        self.lines = 0
        self.state = self.PLAYING
        self.current = self.bag.next()
        self.next_piece = self.bag.next()
        self.drop_timer = 0
        self.drop_interval = get_drop_interval(self.level)

    def spawn_next(self):
        """生成下一个方块"""
        self.current = self.next_piece
        self.next_piece = self.bag.next()
        # 检查游戏结束
        if self.board.is_game_over(self.current):
            self.state = self.GAME_OVER

    def lock_and_advance(self):
        """锁定当前方块并推进"""
        cleared = self.board.lock_piece(self.current)
        # 计分
        self.lines += cleared
        self.score += LINE_SCORES.get(cleared, 800) * self.level
        # 升级
        new_level = self.lines // LINES_PER_LEVEL + 1
        if new_level != self.level:
            self.level = new_level
            self.drop_interval = get_drop_interval(self.level)
        # 生成下一个
        self.spawn_next()

    def move(self, dc, dr):
        """尝试移动方块，成功返回True"""
        new_cells = self.current.copy_at(dc, dr)
        if self.board.is_valid_position(new_cells):
            self.current.move(dc, dr)
            return True
        return False

    def rotate(self, direction=1):
        """尝试旋转（含简易墙踢）"""
        rotated = self.current.rotated_cells(direction)
        if self.board.is_valid_position(rotated):
            self.current.rotate(direction)
            return True
        # 简易墙踢：左移或右移一格再试
        for kick in [1, -1, 2, -2]:
            kicked = [(c + kick, r) for c, r in rotated]
            if self.board.is_valid_position(kicked):
                self.current.rotate(direction)
                self.current.move(kick, 0)
                return True
        return False

    def hard_drop(self):
        """硬降（直接落到底部），返回下落行数"""
        rows_dropped = 0
        while self.move(0, 1):
            rows_dropped += 1
        self.score += rows_dropped * 2
        self.lock_and_advance()
        return rows_dropped

    def get_ghost(self):
        """获取投影位置"""
        return self.board.get_ghost_cells(self.current)

    def toggle_pause(self):
        if self.state == self.PLAYING:
            self.state = self.PAUSED
        elif self.state == self.PAUSED:
            self.state = self.PLAYING
