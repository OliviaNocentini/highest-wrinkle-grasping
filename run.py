from kinova_visual_servoing.utils.endoscopic_camera import EndoscopicCamera
from kinova_visual_servoing.utils.controller import Controller
from kinova_visual_servoing.utils.network import Network
from kinova_visual_servoing.utils.robot import Robot
from kinova_visual_servoing.utils.grasp import GraspRectangle
from kinova_visual_servoing.utils import evaluation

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
    net = Network(path="./kinova_visual_servoing/epoch_151_iou_0.46", device="cuda:0")
    controller = Controller()
    #grasp=GraspRectangle(net.center)

    robot = Robot(args)
    #print("robot base",robot.base)
    #print("robot V_max",robot.V_max)
    with utilities.DeviceConnection.createTcpConnection(args) as router:
        base = BaseClient(router)
        base_cyclic = BaseCyclicClient(router)
        success = True
        #success &= robot.move_to_home_position(base)



    rospy.sleep(5)

    #define the dictionary

    log=dict([])

    #define the keys


    n=100  # time to see the x and y


    
    
    log["center_measured_x"]=[]
    log["center_measured_y"]=[]
    log["center_desired_x"]=[]
    log["center_desired_y"]=[]



    print(log["center_measured_x"],type(log["center_measured_x"]),type(log))
    

    while (True):


        image = camera.image  # prendo immagine
        #plt.imshow(image)
        #plt.show()
        ok = net.evaluate(image)
        if (not ok):
            print("Failure in the newtwork")

            with utilities.DeviceConnection.createTcpConnection(args) as router:
                        base = BaseClient(router)
                        base_cyclic = BaseCyclicClient(router)
                        robot.example_cartesian_action_movement(args)

        else:
            points = net.center
            print("points", points)
            fig, ax = plt.subplots()
            im = ax.imshow(image)

            plt.scatter(points[1], points[0], s=10, color='r')
            #plt.show()
            
            log["center_measured_x"].append(points[0])
            log["center_measured_y"].append(points[1])
            log["center_desired_x"].append(150)
            log["center_desired_y"].append(150)

            print("log", log)


            with utilities.DeviceConnection.createTcpConnection(args) as router:
                base_cyclic = BaseCyclicClient(router)
                base = BaseClient(router)



                if robot.get_tool_pose(base_cyclic)[2] < 0.05:
                    robot.send_twist_command(0, 0)

                else:
                    vx, vy = controller.compute_velocity(points[1], points[0])  # see points (x,y)
                    # vedere le velocità
                    print("vx", vx)
                    print("vy", vy)
                    robot.send_twist_command(vx, vy, args)
                    # with utilities.DeviceConnection.createTcpConnection(args) as router:
                    #     base = BaseClient(router)
                    #     base_cyclic = BaseCyclicClient(router)
                    robot.example_cartesian_action_movement(args)


            rospy.sleep(0.05)


            import pickle



            # Store data (serialize)
            with open('/home/onocentini/Desktop/prova7.pickle', 'wb') as handle:
                pickle.dump(log, handle, protocol=pickle.HIGHEST_PROTOCOL)

    
            


            
            

if __name__ == '__main__':
    main()




   
    # # Its important to use binary mode
    # dbfile = open('/home/onocentini/Desktop/examplePickle', 'ab')
      
    # # source, destination
    # pickle.dump(log, dbfile)                     
    # dbfile.close()



    
