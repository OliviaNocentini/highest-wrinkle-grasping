import time
import sys
import os
import threading
import numpy as np
from kinova_visual_servoing.utils.device_connection import DeviceConnection
from kortex_api.TCPTransport import TCPTransport
from kortex_api.RouterClient import RouterClient
from kortex_api.SessionManager import SessionManager
from kortex_api.autogen.client_stubs.BaseClientRpc import BaseClient
from kortex_api.autogen.client_stubs.BaseCyclicClientRpc import BaseCyclicClient
from kortex_api.autogen.messages import Session_pb2, Base_pb2
import utilities
from scipy.spatial.transform import Rotation as R


class Robot:

    def __init__(self, args):

        sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

        self.device_connection = utilities.DeviceConnection.createTcpConnection(args)
        self.router = self.device_connection.create_router()
        self.base = BaseClient(self.router)
        self.base_cyclic = BaseCyclicClient(self.router)

        self.V_max = 0.15
        # Maximum allowed waiting time during actions (in seconds)
        self.TIMEOUT_DURATION = 20

    # Create closure to set an event after an END or an ABORT
    def check_for_end_or_abort(self, e):
        """Return a closure checking for END or ABORT notifications
	    Arguments:
	    e -- event to signal when the action is completed
	        (will be set when an END or ABORT occurs)
	    """

        def check(notification, e=e):
            print("EVENT : " + \
                  Base_pb2.ActionEvent.Name(notification.action_event))
            if notification.action_event == Base_pb2.ACTION_END \
                    or notification.action_event == Base_pb2.ACTION_ABORT:
                e.set()

        return check

    def move_to_home_position(self):
        # Make sure the arm is in Single Level Servoing mode
        base_servo_mode = Base_pb2.ServoingModeInformation()
        print("base_servo_mode", base_servo_mode)
        base_servo_mode.servoing_mode = Base_pb2.SINGLE_LEVEL_SERVOING
        print("base_servo_mode.servoing_mode", base_servo_mode.servoing_mode)
        self.base.SetServoingMode(base_servo_mode)
        print("robot")

        # Move arm to ready position
        print("Moving the arm to a safe position")
        action_type = Base_pb2.RequestedActionType()
        action_type.action_type = Base_pb2.REACH_JOINT_ANGLES
        action_list = self.base.ReadAllActions(action_type)
        action_handle = None
        for action in action_list.action_list:
            if action.name == "Home":
                action_handle = action.handle

        if action_handle is None:
            print("Can't reach safe position. Exiting")
            sys.exit(0)

        e = threading.Event()
        notification_handle = self.base.OnNotificationActionTopic(
            self.check_for_end_or_abort(e),
            Base_pb2.NotificationOptions()
        )

        self.base.ExecuteActionFromReference(action_handle)

        # Leave time to action to complete
        finished = e.wait(self.TIMEOUT_DURATION)
        self.base.Unsubscribe(notification_handle)

        if finished:
            print("Safe position reached")
        else:
            print("Timeout on action notification wait")
        return finished

    def stop(self):
        self.base.stop()

    def get_tool_pose(self):
        feedback = self.base_cyclic.RefreshFeedback()

        return np.array([feedback.base.tool_pose_x, feedback.base.tool_pose_y, feedback.base.tool_pose_z,
                         feedback.base.tool_pose_theta_x, feedback.base.tool_pose_theta_y,
                         feedback.base.tool_pose_theta_z])

    def example_cartesian_action_movement(self):

        print("Starting Cartesian action movement ...")
        action = Base_pb2.Action()
        action.name = "Example Cartesian action movement"
        action.application_data = ""

        feedback = self.base_cyclic.RefreshFeedback()

        cartesian_pose = action.reach_pose.target_pose
        cartesian_pose.x = feedback.base.tool_pose_x + 0.04  # (meters)
        cartesian_pose.y = feedback.base.tool_pose_y  # (meters)
        cartesian_pose.z = feedback.base.tool_pose_z - 0.003  # (meters)
        cartesian_pose.theta_x = feedback.base.tool_pose_theta_x  # (degrees)
        cartesian_pose.theta_y = feedback.base.tool_pose_theta_y  # (degrees)
        cartesian_pose.theta_z = feedback.base.tool_pose_theta_z  # (degrees)

        e = threading.Event()
        notification_handle = self.base.OnNotificationActionTopic(
            self.check_for_end_or_abort(e),
            Base_pb2.NotificationOptions()
        )

        print("Executing action")
        self.base.ExecuteAction(action)

        print("Waiting for movement to finish ...")
        finished = e.wait(self.TIMEOUT_DURATION)
        self.base.Unsubscribe(notification_handle)

        if finished:
            print("Cartesian movement completed")
        else:
            print("Timeout on action notification wait")
            return finished

    def position_command(self, position):


        action = Base_pb2.Action()
        action.name = "Example Cartesian action movement"
        action.application_data = ""

        feedback = self.base_cyclic.RefreshFeedback()
        r=R.from_euler('zyx', [feedback.base.tool_pose_theta_z,feedback.base.tool_pose_theta_y, feedback.base.tool_pose_theta_x],degrees=True)
        p_base=r.apply(position)
        cartesian_pose = action.reach_pose.target_pose
        cartesian_pose.x = feedback.base.tool_pose_x + p_base[0]  # (meters)
        cartesian_pose.y = feedback.base.tool_pose_y  +p_base[1] # (meters)
        cartesian_pose.z = feedback.base.tool_pose_z +p_base[2] # (meters)
        cartesian_pose.theta_x = feedback.base.tool_pose_theta_x  # (degrees)
        cartesian_pose.theta_y = feedback.base.tool_pose_theta_y  # (degrees)
        cartesian_pose.theta_z = feedback.base.tool_pose_theta_z  # (degrees)

        e = threading.Event()
        notification_handle = self.base.OnNotificationActionTopic(
            self.check_for_end_or_abort(e),
            Base_pb2.NotificationOptions()
        )

        print("Executing action")
        self.base.ExecuteAction(action)

        print("Waiting for movement to finish ...")
        finished = e.wait(self.TIMEOUT_DURATION)
        self.base.Unsubscribe(notification_handle)

        if finished:
            print("Cartesian movement completed")
        else:
            print("Timeout on action notification wait")
            return finished

    def send_twist_command(self, vx, vy):

        if vx ** 2 + vy ** 2 > self.V_max ** 2:
            print("too high velocity")
            self.stop()
            return False
        command = Base_pb2.TwistCommand()

        command.reference_frame = Base_pb2.CARTESIAN_REFERENCE_FRAME_TOOL
        command.duration = 0

        twist = command.twist
        twist.linear_x = vx
        twist.linear_y = vy
        twist.linear_z = 0
        twist.angular_x = 0
        twist.angular_y = 0
        twist.angular_z = 0

        self.base.SendTwistCommand(command)

        return True
