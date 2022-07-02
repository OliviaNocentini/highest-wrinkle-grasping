class Controller:


	def __init__(self):
		self.Kpx = 0.05
		self.Kpy = 0.05
		self.u = None
		self.v = None
		self.cx=150
		self.cy=150
		
		
	def __ComputeVelocity(self,u,v):
		
		vx = self.Kpx*(cx-u)
		
		vy = self.Kpy*(cy-v)

		return vx, vy





	
