import numpy as np

class Environment:
    def __init__(self):
        self.height_x = 80
        self.width_y = 100
        self.ku_campus = np.zeros((self.height_x, self.width_y), dtype=int)
        self.human_spaces = []  # NEW: Store building coordinates for animation

    def create_human_space(self, start_x, end_x, start_y, end_y):
        self.ku_campus[start_x:end_x, start_y:end_y] = HazzardObject.human_space
        # NEW: Store building info for animation
        self.human_spaces.append((start_x, end_x, start_y, end_y))
        
    def setup_from_config(self, config):
        """UPDATED: Setup environment from MapConfig object"""
        # Reset campus and human spaces
        self.ku_campus = np.zeros((self.height_x, self.width_y), dtype=int)
        self.human_spaces = []
        
        # Create human spaces (buildings)
        for hs in config.human_spaces:
            self.create_human_space(hs[0], hs[1], hs[2], hs[3])
        
        # Place objects
        for obj_pos in config.object_positions:
            x, y = obj_pos
            if 0 <= x < self.height_x and 0 <= y < self.width_y:
                self.ku_campus[x, y] = HazzardObject.object
        
        # Place obstacles
        for obs_pos in config.obstacles:
            x, y = obs_pos
            if 0 <= x < self.height_x and 0 <= y < self.width_y:
                self.ku_campus[x, y] = HazzardObject.obstacle

    def initial_state(self):
        self.ku_campus[1:19, 21:60] = HazzardObject.object

    def assign_objects(self):
        row_indices = np.random.randint(0, 20, 15) 
        row_indices2 = np.random.randint(42, 60, 15)
        col_indices = np.random.randint(31, 50, 15)
        col_indices2 = np.random.randint(50, 60, 15)
        col_indices3 = np.random.randint(80, 100, 15)
        col_indices4 = np.random.randint(31, 50, 15)
        self.ku_campus[row_indices, col_indices] = HazzardObject.object
        self.ku_campus[row_indices, col_indices2] = HazzardObject.object
        self.ku_campus[row_indices, col_indices3] = HazzardObject.object
        self.ku_campus[row_indices2, col_indices] = HazzardObject.object
        self.ku_campus[row_indices2, col_indices2] = HazzardObject.object
        self.ku_campus[row_indices2, col_indices3] = HazzardObject.object
        self.ku_campus[row_indices2, col_indices4] = HazzardObject.object

    def place_obstacles(self, x_coordinate, y_coordinate):
        self.ku_campus[x_coordinate, y_coordinate] = HazzardObject.obstacle

    def place_random_obstacles(self, num_obstacles=10):
        obstacles_placed = 0
        while obstacles_placed < num_obstacles:
            x = np.random.randint(0, self.height_x)
            y = np.random.randint(0, self.width_y)
            
            if (self.ku_campus[x, y] == HazzardObject.non_human and 
                self.ku_campus[x, y] != HazzardObject.object):
                self.ku_campus[x, y] = HazzardObject.obstacle
                obstacles_placed += 1

    def count_objects(self):
        return np.sum(self.ku_campus == HazzardObject.object)

    def get_cell_value(self, x, y):
        if 0 <= x < self.height_x and 0 <= y < self.width_y:
            return self.ku_campus[x, y]
        return HazzardObject.human_space

    def set_cell_value(self, x, y, value):
        if 0 <= x < self.height_x and 0 <= y < self.width_y:
            self.ku_campus[x, y] = value

    def display_env(self):
        # UPDATED: Better display format
        print(f"\nEnvironment Overview:")
        print(f"Grid Size: {self.height_x} x {self.width_y}")
        print(f"Human spaces: {np.sum(self.ku_campus == HazzardObject.human_space):>6} cells")
        print(f"Objects:     {np.sum(self.ku_campus == HazzardObject.object):>6} cells")
        print(f"Obstacles:   {np.sum(self.ku_campus == HazzardObject.obstacle):>6} cells")
        print(f"Free space:  {np.sum(self.ku_campus == HazzardObject.non_human):>6} cells")

class Move:
    RIGHT = (0, 1)
    LEFT = (0, -1)
    UP = (-1, 0)
    DOWN = (1, 0)

class Transition:
    def __init__(self):
        self.history = []

    def get_percept_history(self):
        return self.history

    def save_sequence(self, coordinate):
        coord_tuple = (coordinate.x, coordinate.y)
        if not self.history or self.history[-1] != (coordinate.x, coordinate.y):
            self.history.append(coord_tuple)

class HazzardObject:
    human_space = 1
    non_human = 0
    object = 999
    obstacle = 555  
    clean = 0

    def __init__(self):
        pass
    def random_positions(self):
        pass
    def collected(self):
        pass