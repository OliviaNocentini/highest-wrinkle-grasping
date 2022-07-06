from kinova_visual_servoing.utils.endoscopic_camera import EndoscopicCamera
from kinova_visual_servoing.utils.controller import Controller
from kinova_visual_servoing.utils.network import Network
from kinova_visual_servoing.utils.robot import Robot
from kinova_visual_servoing.utils.grasp import GraspRectangle
from kinova_visual_servoing.utils import evaluation


import argparse

import rospy

import matplotlib.pyplot as plt

import numpy as np

import time


def parseConnectionArguments(parser=argparse.ArgumentParser()):
    parser.add_argument("--ip", type=str, help="IP address of destination", default="192.168.1.10")
    parser.add_argument("-u", "--username", type=str, help="username to login", default="admin")
    parser.add_argument("-p", "--password", type=str, help="password to login", default="admin")
    return parser.parse_args()


def main():
    rospy.init_node('image_feature', anonymous=True)
    args = parseConnectionArguments()
    camera = EndoscopicCamera()
    net = Network(path="./kinova_visual_servoing/epoch_151_iou_0.46", device="cuda:0")
    controller = Controller()
    #grasp=GraspRectangle(net.center)
    #robot = Robot(args)
    #robot.move_to_home_position()

    rospy.sleep(5)

    while (True):

        image = camera.image  # prendo immagine
        #plt.imshow(image)
        #plt.show()
        ok = net.evaluate(image)
        if (not ok):
            print("Failure in the newtwork")
            # robot.send_twist_command(0, 0)
        else:
            points = net.center
            print("points", points)
            fig, ax = plt.subplots()
            im = ax.imshow(image)
            plt.ax.scatter(points[1], points[0], s=10)
            plt.show()
            
            if robot.get_tool_pose()[2] < 0.05
                robot.send_twist_command(0, 0)
            else:
                vx, vy = controller.compute_velocity(points[1], points[0])  # see points (x,y)
                # vedere le velocità
                print("vx", vx)
                print("vy", vy)
                #robot.send_twist_command(vx, vy)

            rospy.sleep(0.05)


if __name__ == '__main__':
    main()
    
