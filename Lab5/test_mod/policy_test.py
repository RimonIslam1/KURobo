import unittest
import sys
import os
import random

# Add the parent directory to the path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from policy_module.policy import Policy
from sys_module.environment import Environment, HazzardObject, Move
from sys_module.robo_sys import Coordinate
from sys_module.main_start import MapConfig


class TestPolicy(unittest.TestCase):

    def setUp(self):
        self.policy = Policy()
        self.env = Environment()
        # Set up a simple environment for testing
        config = MapConfig(
            human_spaces=[(0, 10, 0, 10)],  # Building at top-left
            object_positions=[(5, 5), (15, 15)],  # Objects at these positions
            obstacles=[(12, 12)]  # Obstacle
        )
        self.env.setup_from_config(config)

    def test_getRandomMove(self):
       
        move = Policy.getRandomMove()
        self.assertIn(move, [Move.RIGHT, Move.LEFT, Move.UP, Move.DOWN])

    def test_getRandomMove_distribution(self):
        
        moves = [Policy.getRandomMove() for _ in range(100)]
        unique_moves = set(moves)
        # Should get all four directions over 100 tries (with high probability)
        self.assertTrue(len(unique_moves) >= 3)  # At least 3 different moves

    def test_shortest_path_simple(self):
       
        start = Coordinate(0, 0)
        path = self.policy.shortest_path(self.env, start, HazzardObject.object)
        self.assertIsInstance(path, list)
        if path:  # If path found
            self.assertEqual(path[0], start)
            # Check that final position has object
            final_pos = path[-1]
            self.assertEqual(self.env.get_cell_value(final_pos.x, final_pos.y), HazzardObject.object)

    def test_shortest_path_no_path(self):
        
        # Create environment with object surrounded by obstacles
        env = Environment()
        config = MapConfig(
            human_spaces=[(0, 20, 0, 20)],  # Large building blocking everything
            object_positions=[(10, 10)],
            obstacles=[]
        )
        env.setup_from_config(config)

        start = Coordinate(0, 0)
        path = self.policy.shortest_path(env, start, HazzardObject.object)
        self.assertEqual(path, [])  # No path should be found

    def test_shortest_path_start_at_object(self):
       
        start = Coordinate(5, 5)  # This is an object position
        path = self.policy.shortest_path(self.env, start, HazzardObject.object)
        self.assertEqual(len(path), 1)
        self.assertEqual(path[0], start)

    def test_shortest_path_avoid_obstacles(self):
   
        start = Coordinate(10, 10)
        path = self.policy.shortest_path(self.env, start, HazzardObject.object)

        if path:
            # Check that no position in path is an obstacle
            for pos in path:
                cell_value = self.env.get_cell_value(pos.x, pos.y)
                self.assertNotEqual(cell_value, HazzardObject.obstacle)
                self.assertNotEqual(cell_value, HazzardObject.human_space)

    def test_shortest_path_avoid_human_spaces(self):
      
        start = Coordinate(15, 0)  # Outside building
        path = self.policy.shortest_path(self.env, start, HazzardObject.object)

        if path:
            # Check that no position in path is in human space
            for pos in path:
                cell_value = self.env.get_cell_value(pos.x, pos.y)
                self.assertNotEqual(cell_value, HazzardObject.human_space)

    def test_obstacle_avoidance_placeholder(self):
      
        # This method is currently pass, so just test it doesn't raise error
        try:
            self.policy.obstacle_avoidance()
        except Exception as e:
            self.fail(f"obstacle_avoidance raised an exception: {e}")


if __name__ == '__main__':
    unittest.main()