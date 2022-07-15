from kinova_visual_servoing.utils.endoscopic_camera import EndoscopicCamera
from kinova_visual_servoing.utils.controller import Controller
from kinova_visual_servoing.utils.network import Network
from kinova_visual_servoing.utils.robot import Robot
from kinova_visual_servoing.utils.grasp import GraspRectangle
from kinova_visual_servoing.utils import evaluation
from kinova_visual_servoing.utils.state_machine import StateMachine

from kortex_api.TCPTransport import TCPTransport
from kortex_api.RouterClient import RouterClient
from kortex_api.SessionManager import SessionManager

from kortex_api.autogen.client_stubs.BaseClientRpc import BaseClient
from kortex_api.autogen.client_stubs.BaseCyclicClientRpc import BaseCyclicClient
from kortex_api.autogen.messages import Session_pb2, Base_pb2

import argparse

import rospy

import matplotlib.pyplot as plt

import numpy as np

import time
import sys
import os
import utilities
import threading
import keyboard


def parseConnectionArguments(parser=argparse.ArgumentParser()):
    parser.add_argument("--ip", type=str, help="IP address of destination", default="192.168.1.10")
    parser.add_argument("-u", "--username", type=str, help="username to login", default="admin")
    parser.add_argument("-p", "--password", type=str, help="password to login", default="admin")
    return parser.parse_args()


def main():
    rospy.init_node('image_feature', anonymous=True)

    args = utilities.parseConnectionArguments()
    camera = EndoscopicCamera()
    net = Network(path="./kinova_visual_servoing/epoch_192_iou_0.35", device="cuda:0")
    controller = Controller()
    # grasp=GraspRectangle(net.center)

    robot = Robot(args)

    rospy.sleep(5)

    # define the dictionary
    log = dict([])

    # define the keys
    log["center_measured_x"] = []
    log["center_measured_y"] = []
    log["center_desired_x"] = []
    log["center_desired_y"] = []
    log["image"] = []
    log["grasping_rectangles"] = []
    log["vel_x"] = []
    log["vel_y"] = []
    

    state = StateMachine.CENTERING
    count=0
    conta=0
   

    for count in range(50):

        if state == StateMachine.CENTERING:

            image = camera.image  # prendo immagine

            ok = net.evaluate(image)
            if (not ok):
                print("Failure in the newtwork")
                conta += 1
                if conta==20:
                    break
                else: robot.position_command([0.01,0, -0.01])
                #else: robot.position_command([0.007,0, -0.007])

            else:
                points = net.center
                print("points", points)
                fig, ax = plt.subplots()
                im = ax.imshow(image)

                plt.scatter(points[1], points[0], s=10, color='r')
                #plt.show()

                log["center_measured_x"].append(points[1])
                log["center_measured_y"].append(points[0])
                log["center_desired_x"].append(150)
                log["center_desired_y"].append(150)
                log["image"].append(image)
                log["grasping_rectangles"].append(net.grasps)
                

                if robot.get_tool_pose()[2] < 0.05:
                    robot.send_twist_command(0, 0)

                else:
                    vx, vy = controller.compute_velocity(points[1], points[0])  # see points (x,y)
                     # vx + means up, - means down
                     # vy + means right , - means left
                    vx=-vx
                    vy=vy
                    print("vx",vx)
                    print("vy",vy)
                    log["vel_x"].append(vx)
                    log["vel_y"].append(vy)
                    robot.send_twist_command(vx, vy)
                    print("error",controller.compute_error(points[1], points[0]))
                    print("state",state)

                # IF ERROR MINOR TOT CHANGE STATE IN APPROACHING
                if (controller.compute_error(points[1], points[0]) < 10):
                    print("i'mcontroller",controller.compute_error(points[1], points[0]))
                    state = StateMachine.APPROACHING

        
        elif state == StateMachine.APPROACHING:
            print("i'm in the approach",controller.compute_error(points[1], points[0]))
           # robot.position_command([0.047,0, -0.076])
           # robot.position_command([0.015,0, -0.01])
            robot.position_command([0.03,0, -0.07])
            conta += 1
            print("conta",conta)
            if conta ==20:
                break
            else: state = StateMachine.CENTERING
            

    
        
        rospy.sleep(0.05)
        count += 1

    import pickle
    from datetime import datetime

    # datetime object containing current date and time
    now = datetime.now()
    # dd/mm/YY H:M:S  # yy_MM_dd_H_M_S
    dt_string = now.strftime("%Y_%m_%d_%H_%M_%S")
    filename='dataset_'+ dt_string + '.pickle'
    # Store data (serialize)
    with open('/home/onocentini/Desktop/' +filename, 'wb') as handle:
        pickle.dump(log, handle, protocol=pickle.HIGHEST_PROTOCOL)


if __name__ == '__main__':
    main()

    # # Its important to use binary mode
    # dbfile = open('/home/onocentini/Desktop/examplePickle', 'ab')

    # # source, destination
    # pickle.dump(log, dbfile)                     
    # dbfile.close()
