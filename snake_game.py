#!/usr/bin/env python3
"""
Terminal Snake Game with BFS Auto-Pilot & Headless Benchmark Mode
Designed for evaluating Claude Code vs Standard Agent execution efficacy.
"""

import sys
import random
import time
from collections import deque

WIDTH = 20
HEIGHT = 10

class SnakeGame:
    def __init__(self, width=WIDTH, height=HEIGHT, seed=42):
        self.width = width
        self.height = height
        self.rng = random.Random(seed)
        self.snake = [(height // 2, width // 2)]
        self.direction = (0, 1)  # (dy, dx) -> Moving Right
        self.score = 0
        self.food = None
        self.game_over = False
        self.steps = 0
        self._spawn_food()

    def _spawn_food(self):
        empty_cells = [
            (y, x)
            for y in range(self.height)
            for x in range(self.width)
            if (y, x) not in self.snake
        ]
        if not empty_cells:
            self.game_over = True
            return
        self.food = self.rng.choice(empty_cells)

    def step(self, action=None):
        """action: tuple (dy, dx) or None to keep current direction"""
        if self.game_over:
            return False

        if action:
            # Prevent 180-degree instant suicide if length > 1
            if len(self.snake) > 1 and (action[0] == -self.direction[0] and action[1] == -self.direction[1]):
                pass
            else:
                self.direction = action

        head_y, head_x = self.snake[0]
        dy, dx = self.direction
        new_head = (head_y + dy, head_x + dx)

        # Wall collision
        if not (0 <= new_head[0] < self.height and 0 <= new_head[1] < self.width):
            self.game_over = True
            return False

        # Self collision (exclude tail tip if not eating)
        tail = self.snake[-1]
        body_to_check = self.snake[:-1] if new_head != self.food else self.snake
        if new_head in body_to_check:
            self.game_over = True
            return False

        self.snake.insert(0, new_head)
        self.steps += 1

        if new_head == self.food:
            self.score += 10
            self._spawn_food()
        else:
            self.snake.pop()

        return True

    def find_best_move(self):
        """BFS Pathfinding towards food, with tail-chase fallback"""
        head = self.snake[0]
        if not self.food:
            return self.direction

        # BFS to Food
        queue = deque([(head, [])])
        visited = {head}
        obstacles = set(self.snake[:-1])

        path_to_food = None
        while queue:
            curr, path = queue.popleft()
            if curr == self.food:
                path_to_food = path
                break

            for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                ny, nx = curr[0] + dy, curr[1] + dx
                neighbor = (ny, nx)
                if 0 <= ny < self.height and 0 <= nx < self.width:
                    if neighbor not in obstacles and neighbor not in visited:
                        visited.add(neighbor)
                        queue.append((neighbor, path + [(dy, dx)]))

        if path_to_food and len(path_to_food) > 0:
            return path_to_food[0]

        # Fallback: Move to any valid open adjacent cell
        for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            ny, nx = head[0] + dy, head[1] + dx
            neighbor = (ny, nx)
            if 0 <= ny < self.height and 0 <= nx < self.width:
                if neighbor not in obstacles:
                    return (dy, dx)

        return self.direction

    def render(self):
        grid = [["." for _ in range(self.width)] for _ in range(self.height)]
        if self.food:
            fy, fx = self.food
            grid[fy][fx] = "★"
        for idx, (sy, sx) in enumerate(self.snake):
            grid[sy][sx] = "▲" if idx == 0 else "■"
        
        border = "+" + "-" * self.width + "+"
        lines = [border]
        for row in grid:
            lines.append("|" + "".join(row) + "|")
        lines.append(border)
        lines.append(f"Score: {self.score} | Steps: {self.steps} | Length: {len(self.snake)}")
        return "\n".join(lines)

def run_headless_simulation(max_steps=200, seed=42):
    game = SnakeGame(seed=seed)
    for _ in range(max_steps):
        move = game.find_best_move()
        alive = game.step(move)
        if not alive:
            break
    return {
        "final_score": game.score,
        "steps": game.steps,
        "length": len(game.snake),
        "game_over": game.game_over
    }

if __name__ == "__main__":
    if "--demo" in sys.argv:
        g = SnakeGame()
        print("Starting Auto-Pilot Snake Demo:")
        for i in range(15):
            m = g.find_best_move()
            g.step(m)
            print(f"\n--- Step {i+1} ---")
            print(g.render())
            time.sleep(0.05)
    else:
        res = run_headless_simulation()
        print(f"Simulation Result: {res}")
