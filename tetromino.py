"""
方块类 - 管理方块的形状、旋转、位置
"""

import random
from settings import TETROMINOES, COLS, ROWS


class Tetromino:
    """俄罗斯方块中的活动方块"""

    def __init__(self, shape_type=None):
        if shape_type is None:
            shape_type = random.choice(list(TETROMINOES.keys()))
        self.shape_type = shape_type
        self.rotation = 0
        # 初始位置：顶部居中
        self.col = COLS // 2 - 2
        self.row = -1

    def get_cells(self, rotation=None, col=None, row=None):
        """获取当前方块占据的所有格子坐标"""
        rot = rotation if rotation is not None else self.rotation
        c = col if col is not None else self.col
        r = row if row is not None else self.row
        cells = []
        for dc, dr in TETROMINOES[self.shape_type][rot]:
            cells.append((c + dc, r + dr))
        return cells

    def rotated_cells(self, direction=1):
        """获取旋转后的格子坐标（不实际旋转，仅预览）"""
        new_rot = (self.rotation + direction) % 4
        return self.get_cells(rotation=new_rot)

    def rotate(self, direction=1):
        """执行旋转"""
        self.rotation = (self.rotation + direction) % 4

    def move(self, dc, dr):
        """移动方块"""
        self.col += dc
        self.row += dr

    def copy_at(self, dc, dr):
        """返回移动后的坐标预览"""
        return self.get_cells(col=self.col + dc, row=self.row + dr)


class BagRandomizer:
    """
    7-bag 随机发生器，确保每7个方块包含所有类型各一次
    比纯随机更公平，接近官方俄罗斯方块标准
    """

    def __init__(self):
        self.bag = []

    def next(self):
        if not self.bag:
            self.bag = list(TETROMINOES.keys())
            random.shuffle(self.bag)
        return Tetromino(self.bag.pop())

    def peek(self, count=3):
        """预览接下来的方块类型"""
        result = []
        backup = self.bag[:]
        for _ in range(count):
            if not self.bag:
                self.bag = list(TETROMINOES.keys())
                random.shuffle(self.bag)
            result.append(self.bag[-1])  # peek from end
            self.bag.pop()
        # 恢复
        self.bag = backup
        return result
