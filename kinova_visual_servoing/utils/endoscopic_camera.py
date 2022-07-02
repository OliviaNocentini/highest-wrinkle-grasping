import threading
import rospy
from sensor_msgs.msg import Image
import numpy as np
import scipy.misc
import cv2
from cv_bridge import CvBridge

class EndoscopicCamera:


	def __init__(self):
		self._image = None
		self.br= CvBridge()
		self._image_rgb1 = None
		self._lock = threading.Lock()

		self.rgb_subscriber = rospy.Subscriber("/usb_cam/image_raw/",
		Image, self.__rgb_callback,  queue_size = 1)
		
	def __rgb_callback(self, ros_data):
		
		#resize_done = False

		left = 218
		top = 171
		top_left = (top, left)
		bottom_right = (min(640, top + 300), min(480, left + 300))

		br = CvBridge()
		self._image_rgb1 = np.frombuffer(ros_data.data, dtype=np.uint8).reshape(ros_data.height, ros_data.width, -1)  # -1 means read all things in the buffer
		
		self._image_rgb1 = self._image_rgb1[top_left[0]:bottom_right[0], top_left[1]:bottom_right[1]]
		
		self._image_rgb1 = cv2.resize(self._image_rgb1, (300, 300), interpolation = cv2.INTER_AREA) 

		with self._lock:


			self._image = self._image_rgb1.astype(np.float32)/255.0

			print("in call back")
			#self._image -= self._image.mean()
			
			#self._image = self._image.transpose((, 0, 1))

			#print("self._image",self._image)


	@property
	def image(self):
		with self._lock:

			return self._image
	


if __name__ == '__main__':
	

	rospy.init_node('image_feature', anonymous=True)

	camera=EndoscopicCamera()



	rospy.sleep(1)

	while True:

		image=camera.image

		print("image",image)

		image= cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

		
		cv2.imshow(" image",image)
		cv2.waitKey(110)

		#print("in main")

		rospy.sleep(1)



