class Controller:

    def __init__(self):
        self.Kpx = 0.05
        self.Kpy = 0.05
        self.cx = 150
        self.cy = 150

    def compute_velocity(self, u, v):
        vx = self.Kpx * (self.cx - u)

        vy = self.Kpy * (self.cy - v)

        return vx, vy
