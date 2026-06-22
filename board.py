"""
游戏面板 - 管理已固定的方块、碰撞检测、消行
"""

from settings import COLS, ROWS, COLORS


class Board:
    """10x20 的游戏面板"""

    def __init__(self):
        # grid[row][col] = None 或颜色名
        self.grid = [[None] * COLS for _ in range(ROWS)]

    def is_valid_position(self, cells):
        """检测一组坐标是否合法（在边界内且不重叠）"""
        for col, row in cells:
            # 允许方块在顶部以上（row < 0）
            if row >= 0:
                if col < 0 or col >= COLS or row >= ROWS:
                    return False
                if self.grid[row][col] is not None:
                    return False
        return True

    def lock_piece(self, tetromino):
        """将当前方块固定到面板上，返回消行数"""
        for col, row in tetromino.get_cells():
            if 0 <= row < ROWS and 0 <= col < COLS:
                self.grid[row][col] = tetromino.shape_type
        return self._clear_lines()

    def _clear_lines(self):
        """消除满行，返回消除的行数"""
        lines_cleared = 0
        new_grid = []
        for row in self.grid:
            if all(cell is not None for cell in row):
                lines_cleared += 1
            else:
                new_grid.append(row)
        # 在顶部补上空的行
        for _ in range(lines_cleared):
            new_grid.insert(0, [None] * COLS)
        self.grid = new_grid
        return lines_cleared

    def is_game_over(self, tetromino):
        """检测新方块是否能放入（不能则为游戏结束）"""
        return not self.is_valid_position(tetromino.get_cells())

    def get_ghost_cells(self, tetromino):
        """计算投影（ghost piece）位置"""
        ghost_row = tetromino.row
        while True:
            next_cells = tetromino.get_cells(row=ghost_row + 1)
            if self.is_valid_position(next_cells):
                ghost_row += 1
            else:
                break
        return tetromino.get_cells(row=ghost_row)
