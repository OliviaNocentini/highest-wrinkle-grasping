import math

class Controller:

    def __init__(self):
        self.Kpx = 0.0005
        self.Kpy = 0.0005
        self.cx = 150-90
        self.cy = 150-90

    def compute_velocity(self, u, v):
        vx = self.Kpx * (self.cx - u)

        vy = self.Kpy * (self.cy - v)
        return vx, vy


    def compute_error(self, u, v):
        ex=math.sqrt((self.cx-u)**2 + (self.cy-v)**2)

        return ex
