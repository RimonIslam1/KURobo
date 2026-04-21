import unittest
import sys
import os

# Add the parent directory to the path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sys_module.performance import Performance


class TestPerformance(unittest.TestCase):

    def setUp(self):
        self.performance = Performance()

    def test_initialization(self):
        
        self.assertEqual(self.performance.objects_collected, 0)
        self.assertEqual(self.performance.steps_taken, 0)

    def test_update(self):
       
        self.performance.update(collected=5, steps=10)
        self.assertEqual(self.performance.objects_collected, 5)
        self.assertEqual(self.performance.steps_taken, 10)

        self.performance.update(collected=3, steps=7)
        self.assertEqual(self.performance.objects_collected, 8)
        self.assertEqual(self.performance.steps_taken, 17)

    def test_calculate_zero_steps(self):
        
        result = self.performance.calculate()
        self.assertEqual(result, 0)

    def test_calculate_normal_case(self):
    
        self.performance.update(collected=10, steps=20)
        result = self.performance.calculate()
        expected = (10 / 20) * 100  # 50.0
        self.assertEqual(result, expected)

    def test_calculate_partial_collection(self):
       
        self.performance.update(collected=7, steps=15)
        result = self.performance.calculate()
        expected = (7 / 15) * 100  # 46.666...
        self.assertAlmostEqual(result, expected, places=5)

    def test_calculate_all_collected(self):
       
        self.performance.update(collected=20, steps=20)
        result = self.performance.calculate()
        self.assertEqual(result, 100.0)

    def test_multiple_updates(self):
     
        updates = [(2, 5), (3, 8), (5, 12)]
        for collected, steps in updates:
            self.performance.update(collected, steps)

        self.assertEqual(self.performance.objects_collected, 10)
        self.assertEqual(self.performance.steps_taken, 25)
        result = self.performance.calculate()
        expected = (10 / 25) * 100  # 40.0
        self.assertEqual(result, expected)


if __name__ == '__main__':
    unittest.main()