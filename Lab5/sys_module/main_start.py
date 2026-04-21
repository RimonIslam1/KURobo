import sys
import os
import numpy as np
import pickle
from datetime import datetime
import matplotlib.pyplot as plt
import csv

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
from sys_module.robo_sys import KuRobo, Coordinate
from performance import Performance

class MapConfig:
    def __init__(self, human_spaces, object_positions, obstacles):
        self.human_spaces = human_spaces
        self.object_positions = object_positions
        self.obstacles = obstacles
    
    def to_string(self):
        config_str = f"Buildings: {len(self.human_spaces)}, "
        config_str += f"Objects: {len(self.object_positions)}, "
        config_str += f"Obstacles: {len(self.obstacles)}"
        return config_str

def generate_random_configurations(num_configs=100):
    configurations = []
    
    for config_idx in range(num_configs):
        human_spaces = []
        num_buildings = np.random.randint(5, 8)
        
        max_attempts = 50 
        
        for building_idx in range(num_buildings):
            attempts = 0
            building_placed = False
            
            while attempts < max_attempts and not building_placed:
                attempts += 1
                start_x = np.random.randint(0, 30)
                end_x = min(start_x + np.random.randint(10, 30), 80)
                start_y = np.random.randint(0, 40)
                end_y = min(start_y + np.random.randint(10, 40), 100)
                overlaps = False
                for existing_building in human_spaces:
                    existing_start_x, existing_end_x, existing_start_y, existing_end_y = existing_building
                    
                    x_overlap = (start_x < existing_end_x) and (end_x > existing_start_x)
                    y_overlap = (start_y < existing_end_y) and (end_y > existing_start_y)
                    
                    if x_overlap and y_overlap:
                        overlaps = True
                        break
                
                if not overlaps:
                    human_spaces.append((start_x, end_x, start_y, end_y))
                    building_placed = True
                    print(f"  Building {building_idx+1} placed at ({start_x}-{end_x}, {start_y}-{end_y})")
                elif attempts == max_attempts:
                    print(f"  Warning: Could not place building {building_idx+1} after {max_attempts} attempts")
        
        object_positions = []
        num_objects = np.random.randint(100, 150)
        
        for obj_idx in range(num_objects):
            attempts = 0
            object_placed = False
            
            while attempts < 100 and not object_placed: 
                x, y = np.random.randint(0, 80), np.random.randint(0, 100)
                in_human_space = False
                
                for hs in human_spaces:
                    if hs[0] <= x < hs[1] and hs[2] <= y < hs[3]:
                        in_human_space = True
                        break
                
                if not in_human_space and (x, y) not in object_positions:
                    object_positions.append((x, y))
                    object_placed = True
                
                attempts += 1
        
        obstacles = []
        num_obstacles = np.random.randint(8, 15)
        
        for obs_idx in range(num_obstacles):
            attempts = 0
            obstacle_placed = False
            
            while attempts < 100 and not obstacle_placed:
                x, y = np.random.randint(0, 80), np.random.randint(0, 100)
                valid_position = True
                for hs in human_spaces:
                    if hs[0] <= x < hs[1] and hs[2] <= y < hs[3]:
                        valid_position = False
                        break
                if valid_position and (x, y) not in object_positions and (x, y) not in obstacles:
                    obstacles.append((x, y))
                    obstacle_placed = True
                
                attempts += 1
        
        config = MapConfig(human_spaces, object_positions, obstacles)
        configurations.append(config)
        total_building_area = sum((end_x - start_x) * (end_y - start_y) for start_x, end_x, start_y, end_y in human_spaces)
        print(f"Configuration {config_idx+1}: {len(human_spaces)} buildings ({total_building_area} cells), "
              f"{len(object_positions)} objects, {len(obstacles)} obstacles")
    
    return configurations

def save_configurations(configurations):
    with open("map_configurations.pkl", 'wb') as f:
        pickle.dump(configurations, f)

def run_single_simulation(config, start_position, iteration_limit=100):
    performance = Performance()
    kurob = KuRobo(start_position)
    kurob.environment.setup_from_config(config)
    kurob.drive(iteration_limit, performance)
    return performance


def calculate_object_probability(configurations):
    probability_map = np.zeros((80, 100))
    for config in configurations:
        for x, y in config.object_positions:
            if 0 <= x < 80 and 0 <= y < 100:
                probability_map[x, y] += 1
    total_configs = len(configurations)
    probability_map = probability_map / total_configs
    return probability_map

def save_probability_map_csv(probability_map, filename, threshold=0.002, save_all=False):
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['x', 'y', 'probability'])
        
        for x in range(80):
            for y in range(100):
                prob = probability_map[x, y]
                if save_all or prob > threshold:
                    writer.writerow([x, y, round(prob, 6)])

class SimulationVisualizer:
    def __init__(self, config_num):
        self.fig, self.ax = plt.subplots(figsize=(15, 7))
        self.config_num = config_num
        self.setup_plot()
        
    def setup_plot(self):
        self.ax.set_title(f'KuRobo Simulation - Configuration {self.config_num}', fontsize=16, fontweight='bold')
        self.ax.set_xlabel('Y Coordinate')
        self.ax.set_ylabel('X Coordinate')
        self.ax.set_xlim(0, 100)
        self.ax.set_ylim(0, 80)
        self.ax.set_aspect('equal')
        self.ax.grid(True, alpha=0.4)
        
        plt.tight_layout()
    
    def update_visualization(self, kurob, robot_path, collected_objects, stats, steps, termination_reason="", final=False, probability_map=None, threshold=0.002, current_prob=None):
       
        self.ax.clear()
        
        self.setup_plot()
        
        for building in kurob.environment.human_spaces:
            start_x, end_x, start_y, end_y = building
            width = end_y - start_y
            height = end_x - start_x
            self.ax.add_patch(plt.Rectangle((start_y, start_x), width, height,
                                          facecolor='black', alpha=0.7, edgecolor='black', linewidth=1))
        
        # Display obstacles
        obstacle_x, obstacle_y = np.where(kurob.environment.ku_campus == 555)
        if len(obstacle_x) > 0:
            self.ax.scatter(obstacle_y, obstacle_x, c='black', marker='s', s=40, label='Obstacles', alpha=0.8)
        
        # Display uncollected objects
        object_x, object_y = np.where(kurob.environment.ku_campus == 999)
        if len(object_x) > 0:
            self.ax.scatter(object_y, object_x, c='red', marker='o', s=25, alpha=0.7, label='Objects')
        
        # Display collected objects (green circles - same shape and size as objects)
        if collected_objects:
            collected_y = [pos[1] for pos in collected_objects]
            collected_x = [pos[0] for pos in collected_objects]
            self.ax.scatter(collected_y, collected_x, c='green', marker='o', s=25, 
                           alpha=0.9, label='Collected')
        
        # Display robot and path
        if robot_path:
            path_x = [pos.y for pos in robot_path]
            path_y = [pos.x for pos in robot_path]
            self.ax.plot(path_x, path_y, 'g-', alpha=0.6, linewidth=2, label='Robot Path')
            
            # Current robot position
            current_pos = robot_path[-1]
            self.ax.scatter(current_pos.y, current_pos.x, c='blue', s=200, marker='o', 
                           edgecolors='darkblue', linewidth=2, label='Robot')
            
            # Display current cell probability if available
            if current_prob is not None:
                # Add annotation for current cell probability
                self.ax.annotate(f'p={current_prob:.3f}', 
                               xy=(current_pos.y, current_pos.x),
                               xytext=(10, 10), textcoords='offset points',
                               bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.8),
                               fontsize=9, fontweight='bold')
        
        # Add legend
        self.ax.legend(loc='upper right')
        
        # Display statistics as text outside the plot
        stats_text = (f'Configuration: {self.config_num}/20\n'
                     f'Steps: {steps}/100\n'
                     f'Objects Collected: {stats["objects_collected"]}/{stats["total_objects"]}\n'
                     f'Success Rate: {stats["success_rate"]:.1f}%\n'
                     f'Efficiency: {stats["movement_efficiency"]:.2f}%\n'
                     f'True Positives: {stats["true_positives"]}\n'
                     f'False Positives: {stats["false_positives"]}')
        
        # Add current probability if available
        if current_prob is not None:
            stats_text += f'\nCurrent Cell Prob: {current_prob:.4f}'
        
        # Add termination reason if provided
        if termination_reason:
            stats_text += f'\nTermination: {termination_reason}'
        
        # Position text in the top-left outside the main plot area
        self.fig.text(0.02, 0.5, stats_text, fontsize=11, fontfamily='monospace',
                     bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.9))
        
        plt.draw()
        plt.pause(0.01)

class AdvancedRoboStrategy:
    def __init__(self, probability_map, threshold=0.002):
        self.probability_map = probability_map
        self.threshold = threshold
        self.visited_cells = set()
        self.success_history = {} 
        self.exploration_factor = 0.3
        self.learning_rate = 0.4
        self.discount_rate = 0.1 
        
    def is_valid_cell(self, environment, x, y):
        if (x, y) in self.visited_cells:
            return False
        cell_value = environment.get_cell_value(x, y)
        return (0 <= x < environment.height_x and 
                0 <= y < environment.width_y and 
                cell_value != 1 and  
                cell_value != 555)   
    
    def calculate_cell_value(self, x, y, current_pos, objects_collected, total_moves):
        if (x, y) in self.visited_cells:
            return -1
        
        prob_value = self.probability_map[x, y]
        
        distance = abs(x - current_pos.x) + abs(y - current_pos.y)
        distance_cost = distance / 50.0  
        exploration_bonus = 0.0
        if prob_value <= self.threshold * 2: 
            exploration_bonus = 0.1
        
        area_key = (x // 10, y // 10) 
        area_success = self.success_history.get(area_key, 0.5)  
        history_bonus = area_success * 0.2
        
        cell_value = (prob_value * 0.6 + 
                     exploration_bonus * 0.2 + 
                     history_bonus * 0.2 - 
                     distance_cost * 0.3)
        
        return max(cell_value, 0.01)
    
    def update_success_history(self, x, y, success):
        area_key = (x // 10, y // 10)
        if area_key not in self.success_history:
            self.success_history[area_key] = 0.5
        
        if success:
            self.success_history[area_key] = min(self.success_history[area_key] + 0.1, 1.0)
        else:
            self.success_history[area_key] = max(self.success_history[area_key] - 0.05, 0.1)
    
    def get_next_targets(self, environment, current_pos, num_targets=5):
        candidates = []
        
        for x in range(environment.height_x):
            for y in range(environment.width_y):
                if not self.is_valid_cell(environment, x, y):
                    continue
                
                cell_value = self.calculate_cell_value(x, y, current_pos, 0, 0)
                if cell_value > 0:
                    path_length = abs(x - current_pos.x) + abs(y - current_pos.y)
                    score = cell_value / (path_length + 1) 
                    
                    candidates.append((x, y, score, cell_value))
        
        candidates.sort(key=lambda x: x[2], reverse=True)
        return candidates[:num_targets]

def run_advanced_simulation(config, start_position, probability_map, threshold=0.002, 
                          iteration_limit=100, config_num=1, animation_enabled=True):
    performance = Performance()
    kurob = KuRobo(start_position)
    kurob.environment.setup_from_config(config)
    
    strategy = AdvancedRoboStrategy(probability_map, threshold)
    
    visualizer = None
    if animation_enabled:
        visualizer = SimulationVisualizer(config_num)
        print(f"Starting advanced simulation for configuration {config_num}...")
    
    stats = {
        'true_positives': 0,
        'false_positives': 0,
        'total_movements': 0,
        'visited_high_prob': 0,
        'total_objects': len(config.object_positions),
        'objects_collected': 0,
        'start_position': (start_position.x, start_position.y),
        'success_rate': 0,
        'movement_efficiency': 0,
    }
    
    steps = 0
    current_pos = start_position
    robot_path = [current_pos]
    collected_objects = set()
    termination_reason = ""
    
    print(f"Total objects in environment: {stats['total_objects']}")
    
    EXPLORATION_PHASE = 0
    EXPLOITATION_PHASE = 1
    current_phase = EXPLORATION_PHASE
    
    while steps < iteration_limit:
        objects_found_ratio = stats['objects_collected'] / max(stats['total_objects'], 1)
        if steps > 100 and objects_found_ratio < 0.1:
            current_phase = EXPLORATION_PHASE
            print(" Switching to EXPLORATION phase")
        elif objects_found_ratio > 0.3:
            current_phase = EXPLOITATION_PHASE
            print(" Switching to EXPLOITATION phase")
        
        candidates = strategy.get_next_targets(kurob.environment, current_pos, 
                                             num_targets=10 if current_phase == EXPLORATION_PHASE else 5)
        
        if not candidates:
            termination_reason = "No valid targets found"
            break
        
        target_found = False
        best_path = None
        best_target = None
        
        for target_x, target_y, score, cell_value in candidates:
            original_value = kurob.environment.ku_campus[target_x, target_y]
            kurob.environment.ku_campus[target_x, target_y] = 999
            
            path = kurob.policy.shortest_path(kurob.environment, current_pos, 999)
            kurob.environment.ku_campus[target_x, target_y] = original_value
            
            if path and len(path) > 1:
                best_path = path
                best_target = (target_x, target_y, cell_value)
                target_found = True
                break
        
        if not target_found:
            termination_reason = "No reachable targets found"
            break
        
        target_x, target_y, target_prob = best_target
        
        path_completed = False
        for i in range(1, len(best_path)):
            if steps >= iteration_limit:
                termination_reason = f"Reached maximum step limit ({iteration_limit})"
                break
                
            next_pos = best_path[i]
            
            if kurob.is_valid_move(next_pos.x, next_pos.y):
                dx, dy = next_pos.x - current_pos.x, next_pos.y - current_pos.y
                kurob.update_position(dx, dy)
                kurob.transition.save_sequence(kurob.position)
                performance.steps_taken += 1
                stats['total_movements'] += 1
                steps += 1
                
                current_pos = Coordinate(kurob.position.x, kurob.position.y)
                robot_path.append(current_pos)
                current_cell = (current_pos.x, current_pos.y)
                
                strategy.visited_cells.add(current_cell)
                
                current_prob = probability_map[current_pos.x, current_pos.y]
                if animation_enabled and visualizer:
                    visualizer.update_visualization(kurob, robot_path, collected_objects, stats, steps, 
                                                  termination_reason, current_prob=current_prob, 
                                                  probability_map=probability_map, threshold=threshold)
                
                if i == len(best_path) - 1:
                    path_completed = True
                    stats['visited_high_prob'] += 1
                    
                    if kurob.perception(current_pos) == 999:
                        # Object found
                        stats['objects_collected'] += 1
                        stats['true_positives'] += 1
                        collected_objects.add(current_cell)
                        kurob.collect_action(performance)
                        
                        # Positive RL update ONLY if it was a high probability position
                        old_prob = probability_map[current_pos.x, current_pos.y]
                        if old_prob > threshold:  # Only update if it was above threshold
                            probability_map[current_pos.x, current_pos.y] = min(old_prob + strategy.learning_rate, 1.0)
                            strategy.update_success_history(current_pos.x, current_pos.y, True)
                            print(f"   OBJECT FOUND at ({current_pos.x}, {current_pos.y})!")
                            print(f"   Probability increased: {old_prob:.4f} → {probability_map[current_pos.x, current_pos.y]:.4f}")
                        else:
                            # Object found but in low probability cell - no update
                            probability_map[current_pos.x, current_pos.y] = old_prob
                            strategy.update_success_history(current_pos.x, current_pos.y, True)
                            print(f"   OBJECT FOUND at ({current_pos.x}, {current_pos.y})! (Low prob cell - no update)")
                        
                        print(f"   Total collected: {stats['objects_collected']}/{stats['total_objects']}")
                    else:
                        # No object
                        is_high_prob = probability_map[current_pos.x, current_pos.y] > threshold
                        stats['false_positives'] += is_high_prob
                        
                        # Negative RL update ONLY if it was a high probability position
                        old_prob = probability_map[current_pos.x, current_pos.y]
                        if is_high_prob:  # Only update if it was above threshold
                            probability_map[current_pos.x, current_pos.y] = max(old_prob - strategy.discount_rate, 0.01)
                            strategy.update_success_history(current_pos.x, current_pos.y, False)
                            print(f"   Probability decreased: {old_prob:.4f} → {probability_map[current_pos.x, current_pos.y]:.4f}")
                        else:
                            # No object in low probability cell - no update
                            probability_map[current_pos.x, current_pos.y] = old_prob
                            # Don't print anything for low probability cells with no objects
                    
                    break
        
        if not path_completed:
            continue
        
        if steps % 100 == 0:
            print(f" Progress: {steps} steps, {stats['objects_collected']} objects found")
    
    if not termination_reason:
        if steps >= iteration_limit:
            termination_reason = f"Reached maximum step limit ({iteration_limit})"
        elif stats['objects_collected'] >= stats['total_objects']:
            termination_reason = "All objects collected"
        else:
            termination_reason = "Simulation completed normally"
    
    total_predictions = stats['true_positives'] + stats['false_positives']
    if total_predictions > 0:
        stats['success_rate'] = (stats['true_positives'] / total_predictions) * 100
    else:
        stats['success_rate'] = 0
    
    if stats['total_movements'] > 0:
        stats['movement_efficiency'] = (stats['objects_collected'] / stats['total_movements']) * 100
    else:
        stats['movement_efficiency'] = 0
    
    if animation_enabled and visualizer:
        visualizer.update_visualization(kurob, robot_path, collected_objects, stats, steps, 
                                      termination_reason, final=True, probability_map=probability_map, 
                                      threshold=threshold)
        plt.close(visualizer.fig)
    
    print(f"\n Simulation completed!")
    print(f"   Objects found: {stats['objects_collected']}/{stats['total_objects']}")
    print(f"   Steps taken: {steps}")
    print(f"   Success rate: {stats['success_rate']:.1f}%")
    print(f"   Efficiency: {stats['movement_efficiency']:.2f}%")
    print(f"   Reason: {termination_reason}")
    
    return performance, stats, probability_map

def print_probability_results_table(config_results):
    print("\n" + "="*140)
    print("ADVANCED ROBOT STRATEGY RESULTS - 20 CONFIGURATIONS")
    print("="*140)
    print(f"{'Map':<4} {'Start Pos':<12} {'Objects':<12} {'Success':<10} {'Movement':<12} {'Total':<8} {'Termination':<20}")
    print(f"{'#':<4} {'(x,y)':<12} {'Found/Total':<12} {'Rate %':<10} {'Efficiency %':<12} {'Moves':<8} {'Reason':<20}")
    print("-"*140)
    
    for i, (performance, stats, _) in enumerate(config_results, 1):
        term_reason = stats.get('termination_reason', 'Unknown')
        if len(term_reason) > 18:
            term_reason = term_reason[:15] + "..."
        
        print(f"{i:<4} {str(stats['start_position']):<12} "
              f"{stats['objects_collected']:>2}/{stats['total_objects']:<9} "
              f"{stats['success_rate']:<9.1f} "
              f"{stats['movement_efficiency']:<11.2f} "
              f"{stats['total_movements']:<8} "
              f"{term_reason:<20}")

def print_summary_statistics(config_results):
    print("\n" + "="*80)
    print("OVERALL SUMMARY STATISTICS - ADVANCED STRATEGY")
    print("="*80)
    
    total_objects_collected = sum(stats['objects_collected'] for _, stats, _ in config_results)
    total_true_positives = sum(stats['true_positives'] for _, stats, _ in config_results)
    total_false_positives = sum(stats['false_positives'] for _, stats, _ in config_results)
    total_movements = sum(stats['total_movements'] for _, stats, _ in config_results)
    total_objects_available = sum(stats['total_objects'] for _, stats, _ in config_results)
    
    termination_reasons = {}
    for _, stats, _ in config_results:
        reason = stats.get('termination_reason', 'Unknown')
        termination_reasons[reason] = termination_reasons.get(reason, 0) + 1
    
    total_predictions = total_true_positives + total_false_positives
    
    if total_predictions > 0:
        overall_success_rate = (total_true_positives / total_predictions) * 100
        overall_error_rate = (total_false_positives / total_predictions) * 100
    else:
        overall_success_rate = 0
        overall_error_rate = 0
    
    if total_movements > 0:
        overall_movement_efficiency = (total_objects_collected / total_movements) * 100
    else:
        overall_movement_efficiency = 0
    
    print(f"Total Configurations:        {len(config_results)}")
    print(f"Total Objects Available:     {total_objects_available}")
    print(f"Total Objects Found:         {total_objects_collected}")
    print(f"  - True Positives:          {total_true_positives}")
    print(f"Total False Positives:       {total_false_positives}")
    print(f"Total Movements:             {total_movements}")
    print(f"Overall Success Rate:        {overall_success_rate:.1f}%")
    print(f"Overall Error Rate:          {overall_error_rate:.1f}%")
    print(f"Movement Efficiency:         {overall_movement_efficiency:.2f}%")
    print(f"Finding Rate:                {(total_objects_collected / total_movements * 100):.2f}% per movement")
    
    print(f"\nTermination Reasons:")
    for reason, count in termination_reasons.items():
        print(f"  - {reason}: {count} configurations")

def save_rl_summary(config_results, probability_map):
    """Save RL summary to text file"""
    with open("advanced_rl_summary.txt", "w") as f:
        f.write("ADVANCED ROBOT STRATEGY SUMMARY\n")
        f.write("=" * 50 + "\n\n")
        
        f.write("PER CONFIGURATION RESULTS:\n")
        f.write("-" * 120 + "\n")
        f.write(f"{'Map':<4} {'Start Pos':<12} {'Objects':<12} {'Success':<10} {'Movement':<12} {'Total':<8} {'Termination':<30}\n")
        f.write(f"{'#':<4} {'(x,y)':<12} {'Found/Total':<12} {'Rate %':<10} {'Efficiency %':<12} {'Moves':<8} {'Reason':<30}\n")
        f.write("-" * 120 + "\n")
        
        for i, (performance, stats, _) in enumerate(config_results, 1):
            term_reason = stats.get('termination_reason', 'Unknown')
            f.write(f"{i:<4} {str(stats['start_position']):<12} "
                   f"{stats['objects_collected']:>2}/{stats['total_objects']:<9} "
                   f"{stats['success_rate']:<9.1f} "
                   f"{stats['movement_efficiency']:<11.2f} "
                   f"{stats['total_movements']:<8} "
                   f"{term_reason:<30}\n")
        
        f.write("\n" + "=" * 80 + "\n")
        f.write("OVERALL SUMMARY STATISTICS\n")
        f.write("=" * 80 + "\n")
        
        total_objects_collected = sum(stats['objects_collected'] for _, stats, _ in config_results)
        total_true_positives = sum(stats['true_positives'] for _, stats, _ in config_results)
        total_false_positives = sum(stats['false_positives'] for _, stats, _ in config_results)
        total_movements = sum(stats['total_movements'] for _, stats, _ in config_results)
        total_objects_available = sum(stats['total_objects'] for _, stats, _ in config_results)
        
        termination_reasons = {}
        for _, stats, _ in config_results:
            reason = stats.get('termination_reason', 'Unknown')
            termination_reasons[reason] = termination_reasons.get(reason, 0) + 1
        
        total_predictions = total_true_positives + total_false_positives
        
        if total_predictions > 0:
            overall_success_rate = (total_true_positives / total_predictions) * 100
            overall_error_rate = (total_false_positives / total_predictions) * 100
        else:
            overall_success_rate = 0
            overall_error_rate = 0
        
        if total_movements > 0:
            overall_movement_efficiency = (total_objects_collected / total_movements) * 100
        else:
            overall_movement_efficiency = 0
        
        f.write(f"Total Configurations:        {len(config_results)}\n")
        f.write(f"Total Objects Available:     {total_objects_available}\n")
        f.write(f"Total Objects Found:         {total_objects_collected}\n")
        f.write(f"  - True Positives:          {total_true_positives}\n")
        f.write(f"Total False Positives:       {total_false_positives}\n")
        f.write(f"Total Movements:             {total_movements}\n")
        f.write(f"Overall Success Rate:        {overall_success_rate:.1f}%\n")
        f.write(f"Overall Error Rate:          {overall_error_rate:.1f}%\n")
        f.write(f"Movement Efficiency:         {overall_movement_efficiency:.2f}%\n")
        f.write(f"Finding Rate:                {(total_objects_collected / total_movements * 100):.2f}% per movement\n")
        
        f.write(f"\nTermination Reasons:\n")
        for reason, count in termination_reasons.items():
            f.write(f"  - {reason}: {count} configurations\n")
        
        f.write("\n" + "=" * 80 + "\n")
        f.write("PROBABILITY MAP STATISTICS\n")
        f.write("=" * 80 + "\n")
        f.write(f"Cells with prob > 0:         {np.sum(probability_map > 0)}\n")
        f.write(f"Cells with prob > 0.1:       {np.sum(probability_map > 0.1)}\n")
        f.write(f"Cells with prob > 0.5:       {np.sum(probability_map > 0.5)}\n")
        f.write(f"Maximum probability:         {np.max(probability_map):.4f}\n")
        f.write(f"Average probability:         {np.mean(probability_map):.4f}\n")

def robo_run():
    print("KU ROBOT SIMULATION WITH ADVANCED STRATEGY AND REAL-TIME VISUALIZATION")
    print("=====================================================================")

    config_filename = "map_configurations.pkl"
    threshold = 0.002
    
    if not os.path.exists(config_filename):
        print("Creating 100 random training maps...")
        training_configurations = generate_random_configurations(100)
        save_configurations(training_configurations)
        print("Training maps created and saved successfully")
    else:
        print("Loading existing training maps...")
        with open(config_filename, 'rb') as f:
            training_configurations = pickle.load(f)
        print("Training maps loaded successfully")
    
    print("Calculating initial probability map from training data...")
    probability_map = calculate_object_probability(training_configurations)
    print(f"Initial probability map created. Cells with prob > 0: {np.sum(probability_map > 0)}")
    print(f"Cells with prob > {threshold}: {np.sum(probability_map > threshold)}")
    
    # Save initial probability map
    save_probability_map_csv(probability_map, "prob_map_initial.csv", threshold=0, save_all=True)
    print("Initial probability map saved to 'prob_map_initial.csv'")
    
    print("\nGenerating 20 new test configurations...")
    test_configurations = generate_random_configurations(20)
    
    print("Running advanced simulations with adaptive strategy on 20 test maps...")
    print("Real-time visualization will be displayed for each configuration.")
    print("Close each visualization window to proceed to the next configuration.\n")
    
    all_results = []
    animation_enabled = True
    
    for i, config in enumerate(test_configurations, 1):
        print(f"\n{'='*60}")
        print(f"CONFIGURATION {i}/20")
        print(f"{'='*60}")
        while True:
            start_x, start_y = np.random.randint(0, 80), np.random.randint(0, 100)
            valid_start = True
            for hs in config.human_spaces:
                if hs[0] <= start_x < hs[1] and hs[2] <= start_y < hs[3]:
                    valid_start = False
                    break
            if valid_start:
                break
        
        start_pos = Coordinate(start_x, start_y)
        print(f"Start position: ({start_x}, {start_y})")
        print(f"Total objects in map: {len(config.object_positions)}")
        print(f"Total high-probability targets: {np.sum(probability_map > threshold)}")
        
        performance, stats, updated_prob_map = run_advanced_simulation(
            config, start_pos, probability_map, threshold, 100, i, animation_enabled
        )
        
        all_results.append((performance, stats, updated_prob_map.copy()))
        
        # Save updated probability map for this configuration
        prob_filename = f"prob_map_config_{i:02d}.csv"
        save_probability_map_csv(updated_prob_map, prob_filename, threshold=0, save_all=True)
        print(f"Updated probability map saved to '{prob_filename}'")
        
        # Update probability map for next configuration
        probability_map = updated_prob_map.copy()
    
    # Save final probability map
    save_probability_map_csv(probability_map, "prob_map_final.csv", threshold=0, save_all=True)
    print("Final probability map saved to 'prob_map_final.csv'")
    
    print_probability_results_table(all_results)
    print_summary_statistics(all_results)
    save_rl_summary(all_results, probability_map)

if __name__ == "__main__":
    robo_run()