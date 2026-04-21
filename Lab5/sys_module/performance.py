class Performance:
    def __init__(self):
        self.objects_collected = 0
        self.steps_taken = 0

    def update(self, collected: int, steps: int):
        self.objects_collected += collected
        self.steps_taken += steps
        
    def calculate(self):
        if self.steps_taken == 0:
            return 0
        return (self.objects_collected / self.steps_taken) * 100