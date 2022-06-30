class EndoscopicCamera:


	def __init__(self):
		self._Kpx = 0.05
		self._Kpy = 0.05
		self._u = ?
		self._v = ?
		
		
	def __computevelocity(self, ros_data):
		
		self._du = self._Kpx*(150-self._u)
		
		self._dv = self._Kpy*(150-self._v)




	