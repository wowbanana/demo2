"""
贪吃蛇桌面游戏
使用 Python tkinter 实现，无需额外安装依赖。
运行: python snake_game.py
"""

import tkinter as tk
import random
from enum import Enum
from collections import deque


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class SnakeGame:
    # 游戏配置
    CELL_SIZE = 25          # 每格像素大小
    GRID_WIDTH = 20         # 网格列数
    GRID_HEIGHT = 20        # 网格行数
    CANVAS_WIDTH = CELL_SIZE * GRID_WIDTH
    CANVAS_HEIGHT = CELL_SIZE * GRID_HEIGHT
    INITIAL_SPEED = 150     # 初始速度（毫秒/步）
    SPEED_INCREMENT = 3     # 每吃一个食物加速的毫秒数
    MIN_SPEED = 50          # 最快速度

    # 颜色方案
    COLOR_BG = "#1a1a2e"
    COLOR_GRID = "#16213e"
    COLOR_SNAKE_HEAD = "#00d2ff"
    COLOR_SNAKE_BODY = "#0f9b8e"
    COLOR_SNAKE_BODY_ALT = "#0c7b6f"
    COLOR_FOOD = "#ff6b6b"
    COLOR_FOOD_GLOW = "#ff8787"
    COLOR_TEXT = "#e0e0e0"
    COLOR_GAME_OVER = "#ff4757"
    COLOR_SCORE_PANEL = "#0f3460"

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🐍 贪吃蛇")
        self.root.resizable(False, False)
        self.root.configure(bg=self.COLOR_BG)

        # 窗口居中
        self._center_window()

        # 构建界面
        self._build_ui()

        # 游戏状态
        self.reset_game()

        # 绑定键盘
        self.root.bind("<KeyPress>", self.on_key_press)

        # 启动游戏循环
        self.game_loop()

    def _center_window(self):
        """将窗口居中显示"""
        win_w = self.CANVAS_WIDTH + 40
        win_h = self.CANVAS_HEIGHT + 120
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w - win_w) // 2
        y = (screen_h - win_h) // 2
        self.root.geometry(f"{win_w}x{win_h}+{x}+{y}")

    def _build_ui(self):
        """构建界面组件"""
        # 顶部信息栏
        self.info_frame = tk.Frame(self.root, bg=self.COLOR_SCORE_PANEL, height=50)
        self.info_frame.pack(fill=tk.X, padx=10, pady=(10, 5))
        self.info_frame.pack_propagate(False)

        # 分数标签
        self.score_label = tk.Label(
            self.info_frame,
            text="🏆 分数: 0",
            font=("Consolas", 18, "bold"),
            fg="#ffd700",
            bg=self.COLOR_SCORE_PANEL,
        )
        self.score_label.pack(side=tk.LEFT, padx=15)

        # 最高分标签
        self.high_score = 0
        self.high_score_label = tk.Label(
            self.info_frame,
            text="👑 最高分: 0",
            font=("Consolas", 14),
            fg="#a0a0a0",
            bg=self.COLOR_SCORE_PANEL,
        )
        self.high_score_label.pack(side=tk.RIGHT, padx=15)

        # 游戏画布
        self.canvas = tk.Canvas(
            self.root,
            width=self.CANVAS_WIDTH,
            height=self.CANVAS_HEIGHT,
            bg=self.COLOR_BG,
            highlightthickness=0,
        )
        self.canvas.pack(padx=10, pady=5)

        # 底部控制栏
        self.control_frame = tk.Frame(self.root, bg=self.COLOR_BG)
        self.control_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.status_label = tk.Label(
            self.control_frame,
            text="按 ↑↓←→ 或 W/A/S/D 开始游戏",
            font=("Microsoft YaHei", 10),
            fg=self.COLOR_TEXT,
            bg=self.COLOR_BG,
        )
        self.status_label.pack(side=tk.LEFT, padx=5)

        self.restart_btn = tk.Button(
            self.control_frame,
            text="🔄 重新开始",
            font=("Microsoft YaHei", 10),
            command=self.reset_game,
            bg="#2d3436",
            fg=self.COLOR_TEXT,
            activebackground="#636e72",
            activeforeground="white",
            relief=tk.FLAT,
            cursor="hand2",
            padx=12,
            pady=4,
        )
        self.restart_btn.pack(side=tk.RIGHT, padx=5)

    def reset_game(self):
        """重置游戏状态"""
        # 蛇：初始在中间，长度 3，朝右
        cx, cy = self.GRID_WIDTH // 2, self.GRID_HEIGHT // 2
        self.snake = deque([
            (cx, cy),       # 头
            (cx - 1, cy),   # 身
            (cx - 2, cy),   # 尾
        ])
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
        self.food = None
        self.score = 0
        self.speed = self.INITIAL_SPEED
        self.game_over = False
        self.paused = False

        self.score_label.config(text="🏆 分数: 0")
        self.status_label.config(text="游戏中...", fg="#00d2ff")
        self._spawn_food()
        self._draw()

    def _spawn_food(self):
        """在空白位置生成食物"""
        occupied = set(self.snake)
        available = [
            (x, y)
            for x in range(self.GRID_WIDTH)
            for y in range(self.GRID_HEIGHT)
            if (x, y) not in occupied
        ]
        if available:
            self.food = random.choice(available)

    def game_loop(self):
        """主游戏循环"""
        if not self.game_over and not self.paused:
            self._update()
            self._draw()

        self.root.after(self.speed, self.game_loop)

    def _update(self):
        """更新游戏逻辑（移动蛇、检测碰撞）"""
        # 应用方向变更（防止反向）
        self.direction = self.next_direction
        dx, dy = self.direction.value
        head_x, head_y = self.snake[0]
        new_head = (head_x + dx, head_y + dy)

        # 撞墙检测
        if (
            new_head[0] < 0
            or new_head[0] >= self.GRID_WIDTH
            or new_head[1] < 0
            or new_head[1] >= self.GRID_HEIGHT
        ):
            self._trigger_game_over()
            return

        # 撞自己检测（新头不能和除尾部以外的身体重叠）
        if new_head in list(self.snake)[:-1]:
            self._trigger_game_over()
            return

        # 移动：在头部插入新位置
        self.snake.appendleft(new_head)

        # 判断是否吃到食物
        if new_head == self.food:
            self.score += 10
            self.speed = max(self.MIN_SPEED, self.speed - self.SPEED_INCREMENT)
            self.score_label.config(text=f"🏆 分数: {self.score}")
            self._spawn_food()
        else:
            # 没吃到就移除尾部
            self.snake.pop()

    def _trigger_game_over(self):
        """触发游戏结束"""
        self.game_over = True
        self.status_label.config(text="游戏结束！按空格键或点击按钮重新开始", fg=self.COLOR_GAME_OVER)

        # 更新最高分
        if self.score > self.high_score:
            self.high_score = self.score
            self.high_score_label.config(text=f"👑 最高分: {self.high_score}")

        self._draw()

    def _draw(self):
        """绘制整个画面"""
        self.canvas.delete("all")

        # 绘制网格
        for x in range(0, self.CANVAS_WIDTH, self.CELL_SIZE):
            self.canvas.create_line(x, 0, x, self.CANVAS_HEIGHT,
                                    fill=self.COLOR_GRID, width=1)
        for y in range(0, self.CANVAS_HEIGHT, self.CELL_SIZE):
            self.canvas.create_line(0, y, self.CANVAS_WIDTH, y,
                                    fill=self.COLOR_GRID, width=1)

        # 绘制食物（带光晕效果）
        if self.food:
            fx, fy = self.food
            x1 = fx * self.CELL_SIZE
            y1 = fy * self.CELL_SIZE
            x2 = x1 + self.CELL_SIZE
            y2 = y1 + self.CELL_SIZE
            # 光晕
            glow_pad = 3
            self.canvas.create_oval(
                x1 - glow_pad, y1 - glow_pad,
                x2 + glow_pad, y2 + glow_pad,
                fill=self.COLOR_FOOD_GLOW, outline="",
                stipple="gray25",
            )
            # 食物本体
            self.canvas.create_oval(
                x1 + 2, y1 + 2, x2 - 2, y2 - 2,
                fill=self.COLOR_FOOD, outline="#cc0000", width=1,
            )

        # 绘制蛇
        for i, (sx, sy) in enumerate(self.snake):
            x1 = sx * self.CELL_SIZE + 1
            y1 = sy * self.CELL_SIZE + 1
            x2 = x1 + self.CELL_SIZE - 2
            y2 = y1 + self.CELL_SIZE - 2

            if i == 0:
                # 蛇头
                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=self.COLOR_SNAKE_HEAD,
                    outline="#00e5ff",
                    width=1,
                )
                # 眼睛
                eye_r = 3
                dx, dy = self.direction.value
                if dx == 1:    # 向右
                    eye1 = (x2 - 6, y1 + 6)
                    eye2 = (x2 - 6, y2 - 6)
                elif dx == -1:  # 向左
                    eye1 = (x1 + 6, y1 + 6)
                    eye2 = (x1 + 6, y2 - 6)
                elif dy == -1:  # 向上
                    eye1 = (x1 + 6, y1 + 6)
                    eye2 = (x2 - 6, y1 + 6)
                else:           # 向下
                    eye1 = (x1 + 6, y2 - 6)
                    eye2 = (x2 - 6, y2 - 6)
                for ex, ey in (eye1, eye2):
                    self.canvas.create_oval(
                        ex - eye_r, ey - eye_r,
                        ex + eye_r, ey + eye_r,
                        fill="white", outline="",
                    )
            else:
                # 蛇身（交替颜色）
                color = self.COLOR_SNAKE_BODY if i % 2 == 0 else self.COLOR_SNAKE_BODY_ALT
                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color,
                    outline="#0e7064",
                    width=1,
                )

        # 绘制游戏结束蒙层
        if self.game_over:
            self.canvas.create_rectangle(
                0, 0, self.CANVAS_WIDTH, self.CANVAS_HEIGHT,
                fill="#000000", stipple="gray50",
            )
            self.canvas.create_text(
                self.CANVAS_WIDTH // 2, self.CANVAS_HEIGHT // 2 - 15,
                text="游 戏 结 束",
                font=("Microsoft YaHei", 28, "bold"),
                fill=self.COLOR_GAME_OVER,
            )
            self.canvas.create_text(
                self.CANVAS_WIDTH // 2, self.CANVAS_HEIGHT // 2 + 25,
                text=f"最终得分: {self.score}",
                font=("Consolas", 16),
                fill="white",
            )
            self.canvas.create_text(
                self.CANVAS_WIDTH // 2, self.CANVAS_HEIGHT // 2 + 55,
                text="按 Space 重新开始",
                font=("Microsoft YaHei", 12),
                fill="#a0a0a0",
            )

    def on_key_press(self, event):
        """处理键盘输入"""
        key = event.keysym

        if self.game_over:
            if key == "space":
                self.reset_game()
            return

        # 方向控制（禁止反向）
        if key in ("Up", "w", "W"):
            if self.direction != Direction.DOWN:
                self.next_direction = Direction.UP
        elif key in ("Down", "s", "S"):
            if self.direction != Direction.UP:
                self.next_direction = Direction.DOWN
        elif key in ("Left", "a", "A"):
            if self.direction != Direction.RIGHT:
                self.next_direction = Direction.LEFT
        elif key in ("Right", "d", "D"):
            if self.direction != Direction.LEFT:
                self.next_direction = Direction.RIGHT
        elif key == "space":
            self.paused = not self.paused
            if self.paused:
                self.status_label.config(text="⏸ 已暂停 — 按空格继续", fg="#ffd700")
            else:
                self.status_label.config(text="游戏中...", fg="#00d2ff")

    def run(self):
        """启动游戏"""
        self.root.mainloop()


if __name__ == "__main__":
    game = SnakeGame()
    game.run()
