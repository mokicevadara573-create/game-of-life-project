import tkinter as tk
import random
import copy


class GameOfLife:
    def __init__(self, root, rows=20, cols=20, cell_size=20):
        self.root = root
        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size

        # Цвета
        self.color_alive = "black"
        self.color_dead = "white"
        self.color_grid = "gray"

        # Инициализация мира (0 - мертва, 1 - жива)
        self.world = [[0 for _ in range(cols)] for _ in range(rows)]

        # Статистика
        self.generation_count = 0
        self.births_count = 0
        self.deaths_count = 0

        # Настройка GUI
        self.canvas_width = cols * cell_size
        self.canvas_height = rows * cell_size
        self.canvas = tk.Canvas(root, width=self.canvas_width, height=self.canvas_height, bg=self.color_dead)
        self.canvas.pack()

        # Панель управления
        control_frame = tk.Frame(root)
        control_frame.pack(fill=tk.X)

        self.btn_start = tk.Button(control_frame, text="Старт", command=self.start_game)
        self.btn_start.pack(side=tk.LEFT, padx=5)

        self.btn_stop = tk.Button(control_frame, text="Стоп", command=self.stop_game)
        self.btn_stop.pack(side=tk.LEFT, padx=5)

        self.btn_clear = tk.Button(control_frame, text="Очистить", command=self.clear_world)
        self.btn_clear.pack(side=tk.LEFT, padx=5)

        self.btn_random = tk.Button(control_frame, text="Случайно", command=self.randomize_world)
        self.btn_random.pack(side=tk.LEFT, padx=5)

        # Метки статистики
        self.stat_label = tk.Label(root, text="Поколение: 0 | Рождено: 0 | Умерло: 0")
        self.stat_label.pack()

        # Привязка клика для ручного рисования
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        # Флаг запуска
        self.running = False
        self.after_id = None

        # Первая отрисовка
        self.draw_world()

    def on_canvas_click(self, event):
        """Переключение состояния клетки по клику"""
        col = event.x // self.cell_size
        row = event.y // self.cell_size
        if 0 <= row < self.rows and 0 <= col < self.cols:
            self.world[row][col] = 1 if self.world[row][col] == 0 else 0
            self.draw_world()

    def randomize_world(self):
        """Заполнение мира случайными клетками"""
        for r in range(self.rows):
            for c in range(self.cols):
                self.world[r][c] = random.choice([0, 1])
        self.reset_stats()
        self.draw_world()

    def clear_world(self):
        """Очистка мира (Исправление нового мира)"""
        self.world = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.reset_stats()
        self.draw_world()

    def reset_stats(self):
        self.generation_count = 0
        self.births_count = 0
        self.deaths_count = 0
        self.update_stats_label()

    def update_stats_label(self):
        self.stat_label.config(
            text=f"Поколение: {self.generation_count} | Рождено: {self.births_count} | Умерло: {self.deaths_count}")

    def count_neighbors(self, row, col):
        """Подсчет живых соседей с учетом границ (без зацикливания)"""
        total = 0
        for i in range(-1, 2):
            for j in range(-1, 2):
                if i == 0 and j == 0:
                    continue
                r, c = row + i, col + j
                if 0 <= r < self.rows and 0 <= c < self.cols:
                    total += self.world[r][c]
        return total

    def next_generation(self):
        """Вычисление следующего поколения"""
        new_world = copy.deepcopy(self.world)
        births = 0
        deaths = 0

        for r in range(self.rows):
            for c in range(self.cols):
                neighbors = self.count_neighbors(r, c)
                is_alive = self.world[r][c] == 1

                # Правила игры
                if is_alive:
                    if neighbors < 2 or neighbors > 3:
                        new_world[r][c] = 0  # Умирает
                        deaths += 1
                    else:
                        new_world[r][c] = 1  # Выживает
                else:
                    if neighbors == 3:
                        new_world[r][c] = 1  # Рождается
                        births += 1

        self.world = new_world
        self.generation_count += 1
        self.births_count = births
        self.deaths_count = deaths
        self.update_stats_label()

    def draw_world(self):
        """Отрисовка текущего состояния мира"""
        self.canvas.delete("all")
        for r in range(self.rows):
            for c in range(self.cols):
                x1 = c * self.cell_size
                y1 = r * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                color = self.color_alive if self.world[r][c] == 1 else self.color_dead
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=self.color_grid)

    def game_loop(self):
        """Цикл игры"""
        if self.running:
            self.next_generation()
            self.draw_world()
            # Задержка 100 мс между поколениями
            self.after_id = self.root.after(100, self.game_loop)

    def start_game(self):
        if not self.running:
            self.running = True
            self.game_loop()

    def stop_game(self):
        self.running = False
        if self.after_id:
            self.root.after_cancel(self.after_id)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Игра Жизнь - Проект")
    # Размер поля 20x20, как рекомендовано в задании
    game = GameOfLife(root, rows=20, cols=20, cell_size=20)
    root.mainloop()