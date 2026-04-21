import heapq
from sys_module.environment import HazzardObject, Move
from sys_module.robo_sys import Coordinate
import random

class Policy:
    def __init__(self):
        pass
    
    def shortest_path(self, environment, start_pos, target_value):
        open_set = []
        heapq.heappush(open_set, (0, start_pos, [start_pos]))
        visited = {}
        visited[(start_pos.x, start_pos.y)] = 0
        
        while open_set:
            current_dist, current_pos, path = heapq.heappop(open_set)
            if environment.get_cell_value(current_pos.x, current_pos.y) == target_value:
                return path
            for move in [Move.RIGHT, Move.LEFT, Move.UP, Move.DOWN]:
                dx, dy = move
                new_x, new_y = current_pos.x + dx, current_pos.y + dy
                
                if (0 <= new_x < environment.height_x and 
                    0 <= new_y < environment.width_y and
                    environment.get_cell_value(new_x, new_y) != HazzardObject.human_space and
                    environment.get_cell_value(new_x, new_y) != HazzardObject.obstacle):   
                    new_pos = Coordinate(new_x, new_y)
                    new_dist = current_dist + 1  
                    if ((new_x, new_y) not in visited or 
                        new_dist < visited[(new_x, new_y)]):
                        visited[(new_x, new_y)] = new_dist
                        new_path = path + [new_pos]
                        heapq.heappush(open_set, (new_dist, new_pos, new_path))
        return [] 

    @staticmethod
    def getRandomMove():
        return random.choice([Move.RIGHT, Move.LEFT, Move.UP, Move.DOWN])
    
    def obstacle_avoidance(self):
        pass