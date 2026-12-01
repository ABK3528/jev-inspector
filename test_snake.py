import unittest
from snake_game import SnakeGame, run_headless_simulation

class TestSnakeGame(unittest.TestCase):
    def test_initial_state(self):
        game = SnakeGame(width=10, height=10, seed=123)
        self.assertEqual(len(game.snake), 1)
        self.assertEqual(game.score, 0)
        self.assertFalse(game.game_over)
        self.assertIsNotNone(game.food)

    def test_eat_food_growth(self):
        game = SnakeGame(width=5, height=5)
        # Force food right in front of snake
        head = game.snake[0]
        game.food = (head[0], head[1] + 1)
        alive = game.step((0, 1))
        self.assertTrue(alive)
        self.assertEqual(len(game.snake), 2)
        self.assertEqual(game.score, 10)

    def test_wall_collision(self):
        game = SnakeGame(width=5, height=5)
        # Move up until hitting top wall
        for _ in range(5):
            game.step((-1, 0))
        self.assertTrue(game.game_over)

    def test_bfs_navigation(self):
        res = run_headless_simulation(max_steps=50, seed=99)
        self.assertGreater(res["final_score"], 0)
        self.assertGreater(res["length"], 1)

if __name__ == "__main__":
    unittest.main()
