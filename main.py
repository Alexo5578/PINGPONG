import tkinter as tk
import random

# Константы для настройки окна и объектов
WIDTH = 800
HEIGHT = 500
PADDLE_WIDTH = 15
PADDLE_HEIGHT = 100
BALL_RADIUS = 12
PADDLE_SPEED = 20
INITIAL_BALL_SPEED = 5

class Paddle:
    """Класс, описывающий игровую ракетку."""

    def __init__(self, canvas, x, y, color="white"):
        self.canvas = canvas
        self.speed = PADDLE_SPEED
        # Отрисовка прямоугольника ракетки на холсте
        self.id = canvas.create_rectangle(
            x, y, x + PADDLE_WIDTH, y + PADDLE_HEIGHT, fill=color, outline=""
        )

    def move_up(self, event=None):
        """Движение ракетки вверх с проверкой верхней границы."""
        coords = self.canvas.coords(self.id)
        if coords[1] > 0:
            self.canvas.move(self.id, 0, -self.speed)

    def move_down(self, event=None):
        """Движение ракетки вниз с проверкой нижней границы."""
        coords = self.canvas.coords(self.id)
        if coords[3] < HEIGHT:
            self.canvas.move(self.id, 0, self.speed)

    def get_coords(self):
        """Возвращает текущие координаты ракетки [x1, y1, x2, y2]."""
        return self.canvas.coords(self.id)

class Ball:
    """Класс, описывающий игровой мяч и его физику."""

    def __init__(self, canvas, color="white"):
        self.canvas = canvas
        self.radius = BALL_RADIUS
        self.id = canvas.create_oval(
            0, 0, self.radius * 2, self.radius * 2, fill=color, outline=""
        )
        self.dx = 0
        self.dy = 0
        self.reset()

    def reset(self):
        """Возвращает мяч в центр поля и задает случайное направление."""
        start_x = WIDTH // 2 - self.radius
        start_y = HEIGHT // 2 - self.radius
        self.canvas.coords(
            self.id, start_x, start_y, start_x + self.radius * 2, start_y + self.radius * 2
        )
        # Случайный выбор направления по горизонтали и вертикали
        self.dx = INITIAL_BALL_SPEED * random.choice([-1, 1])
        self.dy = INITIAL_BALL_SPEED * random.choice([-1, 1])

    def move(self):
        """Обновляет позицию мяча и обрабатывает отскоки от верхней и нижней стенок."""
        self.canvas.move(self.id, self.dx, self.dy)
        coords = self.canvas.coords(self.id)

        # Отскок от верхней или нижней границы окна
        if coords[1] <= 0 or coords[3] >= HEIGHT:
            self.dy = -self.dy

    def get_coords(self):
        """Возвращает текущие координаты мяча [x1, y1, x2, y2]."""
        return self.canvas.coords(self.id)

class Game:
    """Основной класс игры, управляющий игровым циклом, счетом и столкновениями."""

    def __init__(self, root):
        self.root = root
        self.root.title("Пинг-понг (Лабораторная работа №3)")
        self.root.resizable(False, False)

        # Счет игроков
        self.score_left = 0
        self.score_right = 0

        # Создание игрового поля (холста)
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black", highlightthickness=0)
        self.canvas.pack()

        # Разметка поля (центральная линия и счет)
        self.canvas.create_line(WIDTH // 2, 0, WIDTH // 2, HEIGHT, fill="gray", dash=(10, 10))
        self.score_text = self.canvas.create_text(
            WIDTH // 2, 40, text="0 : 0", fill="white", font=("Arial", 32, "bold")
        )

        # Инициализация игровых объектов
        self.left_paddle = Paddle(self.canvas, 20, HEIGHT // 2 - PADDLE_HEIGHT // 2)
        self.right_paddle = Paddle(self.canvas, WIDTH - 20 - PADDLE_WIDTH, HEIGHT // 2 - PADDLE_HEIGHT // 2)
        self.ball = Ball(self.canvas)

        # Привязка клавиш управления (W/S для левого игрока, Стрелки для правого)
        self.root.bind("<w>", self.left_paddle.move_up)
        self.root.bind("<s>", self.left_paddle.move_down)
        self.root.bind("<W>", self.left_paddle.move_up)
        self.root.bind("<S>", self.left_paddle.move_down)
        self.root.bind("<Up>", self.right_paddle.move_up)
        self.root.bind("<Down>", self.right_paddle.move_down)

        # Запуск игрового цикла
        self.update()

    def check_collisions(self):
        """Проверка столкновений мяча с ракетками и выхода за пределы поля."""
        ball_coords = self.ball.get_coords()
        left_coords = self.left_paddle.get_coords()
        right_coords = self.right_paddle.get_coords()

        # Проверка столкновения с левой ракеткой
        if (ball_coords[0] <= left_coords[2] and
                ball_coords[2] >= left_coords[0] and
                ball_coords[3] >= left_coords[1] and
                ball_coords[1] <= left_coords[3]):
            self.ball.dx = abs(self.ball.dx) * 1.05  # Небольшое ускорение при отскоке

        # Проверка столкновения с правой ракеткой
        elif (ball_coords[2] >= right_coords[0] and
              ball_coords[0] <= right_coords[2] and
              ball_coords[3] >= right_coords[1] and
              ball_coords[1] <= right_coords[3]):
            self.ball.dx = -abs(self.ball.dx) * 1.05  # Небольшое ускорение при отскоке

        # Проверка забитого гола (выход за левую или правую границу)
        if ball_coords[0] <= 0:
            self.score_right += 1
            self.update_score()
            self.ball.reset()
        elif ball_coords[2] >= WIDTH:
            self.score_left += 1
            self.update_score()
            self.ball.reset()

    def update_score(self):
        """Обновляет текст со счетом на экране."""
        self.canvas.itemconfig(self.score_text, text=f"{self.score_left} : {self.score_right}")

    def update(self):
        """Главный цикл анимации (вызывается каждые 16 мс ~ 60 FPS)."""
        self.ball.move()
        self.check_collisions()
        self.root.after(16, self.update)

if __name__ == "__main__":
    root = tk.Tk()
    game = Game(root)
    root.mainloop()
