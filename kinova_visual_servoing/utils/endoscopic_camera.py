"""Read images from the endoscopic camera mounted on the gripper (ROS topic /usb_cam/image_raw)."""

import threading

import cv2
import numpy as np
import rospy
from sensor_msgs.msg import Image

# Part of the 640x480 camera image that shows the cloth. It is resized to the
# 300x300 input of the network. Same crop as in the experiments.
CROP_ROWS = slice(171, 471)
CROP_COLUMNS = slice(218, 480)
NETWORK_INPUT_SIZE = (300, 300)


class EndoscopicCamera:
    def __init__(self, topic="/usb_cam/image_raw/"):
        self._image = None
        self._lock = threading.Lock()
        self.subscriber = rospy.Subscriber(topic, Image, self._callback, queue_size=1)

    def _callback(self, message):
        image = np.frombuffer(message.data, dtype=np.uint8).reshape(message.height, message.width, -1)
        image = image[CROP_ROWS, CROP_COLUMNS]
        image = cv2.resize(image, NETWORK_INPUT_SIZE, interpolation=cv2.INTER_AREA)
        with self._lock:
            self._image = image.astype(np.float32) / 255.0

    @property
    def image(self):
        """Latest cropped image, values between 0 and 1."""
        with self._lock:
            return self._image


if __name__ == "__main__":
    # Show the cropped camera image, to check the camera before running the robot.
    rospy.init_node("camera_preview", anonymous=True)
    camera = EndoscopicCamera()
    rospy.sleep(1)
    while not rospy.is_shutdown():
        if camera.image is not None:
            cv2.imshow("camera", cv2.cvtColor(camera.image, cv2.COLOR_BGR2RGB))
            cv2.waitKey(1)
        rospy.sleep(0.1)
