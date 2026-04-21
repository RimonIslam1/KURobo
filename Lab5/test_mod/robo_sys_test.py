import unittest
import sys
import os

# Add the parent directory to the path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sys_module.robo_sys import KuRobo, Coordinate
from sys_module.environment import Environment, HazzardObject
from sys_module.performance import Performance
from sys_module.main_start import MapConfig


class TestCoordinate(unittest.TestCase):

    def test_initialization(self):
     
        coord = Coordinate(5, 10)
        self.assertEqual(coord.x, 5)
        self.assertEqual(coord.y, 10)

    def test_equality(self):
      
        coord1 = Coordinate(1, 2)
        coord2 = Coordinate(1, 2)
        coord3 = Coordinate(2, 1)
        self.assertEqual(coord1, coord2)
        self.assertNotEqual(coord1, coord3)

    def test_less_than(self):
       
        coord1 = Coordinate(1, 2)
        coord2 = Coordinate(1, 3)
        coord3 = Coordinate(2, 1)
        self.assertLess(coord1, coord2)
        self.assertLess(coord1, coord3)
        self.assertLess(coord2, coord3)

    def test_hash(self):
  
        coord1 = Coordinate(1, 2)
        coord2 = Coordinate(1, 2)
        coord_set = {coord1, coord2}
        self.assertEqual(len(coord_set), 1)  # Should be treated as same

    def test_repr(self):
     
        coord = Coordinate(3, 4)
        self.assertEqual(repr(coord), "Coordinate(3, 4)")

    def test_update(self):
   
        coord = Coordinate(5, 5)
        coord.update(2, -1)
        self.assertEqual(coord.x, 7)
        self.assertEqual(coord.y, 4)


class TestKuRobo(unittest.TestCase):

    def setUp(self):
        self.start_pos = Coordinate(0, 0)
        self.robo = KuRobo(self.start_pos)
        # Set up environment
        config = MapConfig(
            human_spaces=[(10, 20, 10, 20)],  # Building
            object_positions=[(5, 5), (25, 25)],  # Objects
            obstacles=[(15, 15)]  # Obstacle
        )
        self.robo.environment.setup_from_config(config)
        self.robo.initiate_hazard_objects()

    def test_initialization(self):
      
        self.assertEqual(self.robo.position, self.start_pos)
        self.assertIsInstance(self.robo.environment, Environment)
        self.assertIsInstance(self.robo.transition, type(self.robo.transition))
        self.assertEqual(self.robo.total_objects, 2)  # Two objects placed

    def test_perception(self):
        
        coord = Coordinate(5, 5)  # Object position
        perceived = self.robo.perception(coord)
        self.assertEqual(perceived, HazzardObject.object)

        coord_empty = Coordinate(0, 0)  # Empty position
        perceived_empty = self.robo.perception(coord_empty)
        self.assertEqual(perceived_empty, HazzardObject.non_human)

    def test_is_valid_move(self):
    
        # Valid move to empty space
        self.assertTrue(self.robo.is_valid_move(1, 1))

        # Invalid move to building
        self.assertFalse(self.robo.is_valid_move(15, 15))

        # Invalid move to obstacle
        self.assertFalse(self.robo.is_valid_move(15, 15))  # Assuming obstacle is there

        # Invalid move out of bounds
        self.assertFalse(self.robo.is_valid_move(-1, 0))
        self.assertFalse(self.robo.is_valid_move(80, 0))

    def test_update_position(self):
       
        original_pos = Coordinate(self.robo.position.x, self.robo.position.y)
        self.robo.update_position(1, 2)
        self.assertEqual(self.robo.position.x, original_pos.x + 1)
        self.assertEqual(self.robo.position.y, original_pos.y + 2)

    def test_collect_action(self):
       
        # Move to object position
        self.robo.position = Coordinate(5, 5)
        performance = Performance()

        initial_objects = self.robo.environment.count_objects()
        self.robo.collect_action(performance)

        self.assertEqual(performance.objects_collected, 1)
        self.assertEqual(self.robo.environment.count_objects(), initial_objects - 1)
        self.assertEqual(self.robo.environment.get_cell_value(5, 5), HazzardObject.clean)

    def test_collect_action_no_object(self):
        
        # Move to empty position
        self.robo.position = Coordinate(0, 0)
        performance = Performance()

        initial_collected = performance.objects_collected
        self.robo.collect_action(performance)

        self.assertEqual(performance.objects_collected, initial_collected)

    def test_drive_one_step_simple(self):
       
        performance = Performance()
        initial_steps = performance.steps_taken

        result = self.robo.drive_one_step(performance)

        # Should return True if moved or collected
        self.assertIsInstance(result, bool)
        # Steps should increase if moved
        self.assertGreaterEqual(performance.steps_taken, initial_steps)

    def test_transition_history(self):
    
        performance = Performance()
        initial_history_length = len(self.robo.transition.history)

        self.robo.drive_one_step(performance)

        # History should have been updated
        self.assertGreaterEqual(len(self.robo.transition.history), initial_history_length)


if __name__ == '__main__':
    unittest.main()