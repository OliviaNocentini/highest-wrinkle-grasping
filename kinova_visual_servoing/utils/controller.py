"""Proportional visual-servoing controller: move the camera until the grasp point is in the middle of the image."""

import math


class Controller:
    def __init__(self, gain=0.0005, center=(150, 150)):
        self.Kpx = gain
        self.Kpy = gain
        self.cx, self.cy = center  # middle of the 300x300 network input, in pixels

    def compute_velocity(self, u, v):
        """Velocity command (m/s), proportional to how far the grasp point (u, v) is from the middle."""
        vx = self.Kpx * (self.cx - u)
        vy = self.Kpy * (self.cy - v)
        return vx, vy

    def compute_error(self, u, v):
        """Distance in pixels between the grasp point and the middle of the image."""
        return math.hypot(self.cx - u, self.cy - v)
