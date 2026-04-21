import unittest
import sys
import os
import numpy as np

# Add the parent directory to the path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sys_module.environment import Environment, HazzardObject, Move, Transition
from sys_module.main_start import MapConfig


class TestEnvironment(unittest.TestCase):

    def setUp(self):
        self.env = Environment()

    def test_initialization(self):
        
        self.assertEqual(self.env.height_x, 80)
        self.assertEqual(self.env.width_y, 100)
        self.assertEqual(self.env.ku_campus.shape, (80, 100))
        self.assertEqual(len(self.env.human_spaces), 0)

    def test_create_human_space(self):
       
        self.env.create_human_space(0, 10, 0, 20)
        self.assertEqual(np.sum(self.env.ku_campus == HazzardObject.human_space), 200)  # 10x20 area
        self.assertEqual(len(self.env.human_spaces), 1)
        self.assertEqual(self.env.human_spaces[0], (0, 10, 0, 20))

    def test_setup_from_config(self):
      
        human_spaces = [(0, 10, 0, 20), (20, 30, 30, 50)]
        object_positions = [(5, 5), (25, 35)]
        obstacles = [(15, 15), (35, 45)]

        config = MapConfig(human_spaces, object_positions, obstacles)
        self.env.setup_from_config(config)

        # Check human spaces
        self.assertEqual(len(self.env.human_spaces), 2)
        # Check objects
        self.assertEqual(self.env.get_cell_value(5, 5), HazzardObject.object)
        self.assertEqual(self.env.get_cell_value(25, 35), HazzardObject.object)
        # Check obstacles
        self.assertEqual(self.env.get_cell_value(15, 15), HazzardObject.obstacle)
        self.assertEqual(self.env.get_cell_value(35, 45), HazzardObject.obstacle)

    def test_count_objects(self):
     
        self.assertEqual(self.env.count_objects(), 0)
        self.env.ku_campus[10, 10] = HazzardObject.object
        self.env.ku_campus[20, 20] = HazzardObject.object
        self.assertEqual(self.env.count_objects(), 2)

    def test_get_cell_value(self):
       
        # Default should be non_human (0)
        self.assertEqual(self.env.get_cell_value(0, 0), HazzardObject.non_human)
        # Out of bounds should return human_space
        self.assertEqual(self.env.get_cell_value(-1, 0), HazzardObject.human_space)
        self.assertEqual(self.env.get_cell_value(80, 0), HazzardObject.human_space)

    def test_set_cell_value(self):
       
        self.env.set_cell_value(5, 5, HazzardObject.object)
        self.assertEqual(self.env.get_cell_value(5, 5), HazzardObject.object)
        # Out of bounds should not change anything
        self.env.set_cell_value(-1, 0, HazzardObject.obstacle)
        self.assertEqual(self.env.get_cell_value(-1, 0), HazzardObject.human_space)

    def test_place_obstacles(self):
    
        self.env.place_obstacles(10, 10)
        self.assertEqual(self.env.get_cell_value(10, 10), HazzardObject.obstacle)

    def test_place_random_obstacles(self):
      
        initial_obstacles = np.sum(self.env.ku_campus == HazzardObject.obstacle)
        self.env.place_random_obstacles(5)
        final_obstacles = np.sum(self.env.ku_campus == HazzardObject.obstacle)
        self.assertEqual(final_obstacles - initial_obstacles, 5)


class TestTransition(unittest.TestCase):

    def setUp(self):
        self.transition = Transition()

    def test_initial_history(self):
       
        self.assertEqual(len(self.transition.history), 0)

    def test_save_sequence(self):
       
        from sys_module.robo_sys import Coordinate
        coord1 = Coordinate(1, 2)
        coord2 = Coordinate(3, 4)
        coord3 = Coordinate(1, 2)  # Duplicate

        self.transition.save_sequence(coord1)
        self.assertEqual(len(self.transition.history), 1)
        self.assertEqual(self.transition.history[0], (1, 2))

        self.transition.save_sequence(coord2)
        self.assertEqual(len(self.transition.history), 2)
        self.assertEqual(self.transition.history[1], (3, 4))

        self.transition.save_sequence(coord3)  # Should not add duplicate
        self.assertEqual(len(self.transition.history), 2)


if __name__ == '__main__':
    unittest.main()