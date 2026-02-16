"""Модуль игры Змейка с использованием Pygame."""

from random import randint

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE


# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


# Цвета:
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 10

# Настройка игрового окна:
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pg.display.set_caption('Змейка')

# Настройка времени:
clock = pg.time.Clock()


class GameObject:
    """Базовый класс для объектов игры."""

    def __init__(self, position=None, body_color=None):
        """Инициализация объекта."""
        if position is None:
            position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Абстрактный метод отрисовки."""
        # Этот метод должен быть переопределен в дочерних классах.
        raise NotImplementedError('Метод draw должен быть переопределен.')


class Apple(GameObject):
    """Класс яблока для игры."""

    def __init__(self, occupied_positions=None):
        """Инициализация яблока, красным цветом."""
        super().__init__(body_color=APPLE_COLOR)
        # Передаем занятые позиции при создании яблока.
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions):
        """Случайно меняет позицию яблока на игровом поле."""
        while True:
            new_position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE
            )
            # Если позиция свободна или список занятых позиций пуст.
            if (not occupied_positions
                    or new_position not in occupied_positions):
                self.position = new_position
                break

    def draw(self):
        """Отрисовывает яблоко."""
        rect = pg.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, self.body_color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Класс змейки, управляющейся игроком."""

    def __init__(self):
        """Инициализация змейки средней длины со стандартным направлением."""
        center_position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        super().__init__(position=center_position, body_color=SNAKE_COLOR)
        self.reset()

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def get_head_position(self):
        """Возвращает позицию головы змейки."""
        return self.positions[0]

    def get_occupied_positions(self):
        """Возвращает список занятых змейкой позиций."""
        return self.positions

    def update_direction(self):
        """Обновляет направление движения змейки."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Перемещает змейку в направлении движения."""
        head_x, head_y = self.get_head_position()
        dir_x, dir_y = self.direction
        new_x = (head_x + dir_x * GRID_SIZE) % SCREEN_WIDTH
        new_y = (head_y + dir_y * GRID_SIZE) % SCREEN_HEIGHT
        new_head = (new_x, new_y)

        # Сохраняем последний сегмент для затирания, если змейка не выросла.
        if len(self.positions) == self.length:
            self.last = self.positions[-1]
        else:
            self.last = None
        # Добавляем новую голову.
        self.positions.insert(0, new_head)
        # Удаляем хвост если змейка не выросла.
        if len(self.positions) > self.length:
            self.positions.pop()

    def check_self_collision(self):
        """Проверяет, столкнулась ли змейка сама с собой."""
        head_position = self.get_head_position()
        return head_position in self.positions[1:]

    def draw(self):
        """Отрисовывает змейку на поверхности."""
        if self.last:
            last_rect = pg.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

        # Отрисовка всех сегментов змейки
        for position in self.positions:
            rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, self.body_color, rect)
            pg.draw.rect(screen, BORDER_COLOR, rect, 1)


def handle_keys(game_object):
    """Обработка нажатий клавиш для управления змейкой."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit('Игра завершена пользователем')
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pg.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pg.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pg.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Основная функция запуска и управления игрой."""
    pg.init()
    # Создание экземпляров классов
    snake = Snake()
    # Передаем позиции змейки при создании яблока.
    apple = Apple(snake.get_occupied_positions())
    # Очищаем экран перед началом игры
    screen.fill(BOARD_BACKGROUND_COLOR)
    # Основной игровой цикл
    while True:
        clock.tick(SPEED)
        # Обработка событий клавиш
        handle_keys(snake)
        # Обновление направления движения змейки
        snake.update_direction()
        # Движение змейки
        snake.move()
        # Проверка столкновения змейки с собой
        if snake.check_self_collision():
            # Очищаем экран и сбрасываем игру
            screen.fill(BOARD_BACKGROUND_COLOR)
            snake.reset()
            # Перемещаем яблоко после сброса.
            apple.randomize_position(snake.get_occupied_positions())
        # Проверка, съела ли змейка яблоко
        if snake.get_head_position() == apple.position:
            snake.length += 1
            # Передаем позиции змейки.
            apple.randomize_position(snake.get_occupied_positions())
        # Отрисовка объектов
        apple.draw()
        snake.draw()
        # Обновление экрана
        pg.display.update()


if __name__ == '__main__':
    main()
