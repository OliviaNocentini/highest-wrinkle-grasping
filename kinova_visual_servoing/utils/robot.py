"""Move the Kinova arm through the Kortex API.

check_for_end_or_abort and move_to_home_position are adapted from Kinova's Kortex API
examples (BSD 3-Clause, Copyright (c) 2018 Kinova inc., see licenses/KINOVA-LICENSE).
"""

import sys
import threading

import numpy as np
from kortex_api.autogen.client_stubs.BaseClientRpc import BaseClient
from kortex_api.autogen.client_stubs.BaseCyclicClientRpc import BaseCyclicClient
from kortex_api.autogen.messages import Base_pb2
from scipy.spatial.transform import Rotation

from kinova_visual_servoing.utils.device_connection import DeviceConnection


class Robot:
    def __init__(self, args):
        self.device_connection = DeviceConnection.createTcpConnection(args)
        self.router = self.device_connection.create_router()
        self.base = BaseClient(self.router)
        self.base_cyclic = BaseCyclicClient(self.router)

        self.V_max = 0.09  # m/s: higher velocity commands stop the robot
        self.TIMEOUT_DURATION = 20  # seconds to wait for an action to finish

    def check_for_end_or_abort(self, e):
        """Return a callback that sets the event e when an action ends or is aborted."""

        def check(notification, e=e):
            print("EVENT : " + Base_pb2.ActionEvent.Name(notification.action_event))
            if notification.action_event in (Base_pb2.ACTION_END, Base_pb2.ACTION_ABORT):
                e.set()

        return check

    def wait_for_action(self, execute):
        """Run an action and wait until it ends. Return True if it finished in time."""
        e = threading.Event()
        notification_handle = self.base.OnNotificationActionTopic(
            self.check_for_end_or_abort(e), Base_pb2.NotificationOptions()
        )
        execute()
        finished = e.wait(self.TIMEOUT_DURATION)
        self.base.Unsubscribe(notification_handle)
        if not finished:
            print("Timeout on action notification wait")
        return finished

    def move_to_home_position(self):
        servo_mode = Base_pb2.ServoingModeInformation()
        servo_mode.servoing_mode = Base_pb2.SINGLE_LEVEL_SERVOING
        self.base.SetServoingMode(servo_mode)

        print("Moving the arm to the home position")
        action_type = Base_pb2.RequestedActionType()
        action_type.action_type = Base_pb2.REACH_JOINT_ANGLES
        action_handle = None
        for action in self.base.ReadAllActions(action_type).action_list:
            if action.name == "Home":
                action_handle = action.handle
        if action_handle is None:
            print("Can't reach the home position. Exiting")
            sys.exit(0)

        return self.wait_for_action(lambda: self.base.ExecuteActionFromReference(action_handle))

    def stop(self):
        self.base.Stop()

    def get_tool_pose(self):
        """Tool pose in the base frame: x, y, z (m), theta_x, theta_y, theta_z (degrees)."""
        base = self.base_cyclic.RefreshFeedback().base
        return np.array([base.tool_pose_x, base.tool_pose_y, base.tool_pose_z,
                         base.tool_pose_theta_x, base.tool_pose_theta_y, base.tool_pose_theta_z])

    def position_command(self, position):
        """Move the tool by `position` (x, y, z in metres), given in the tool frame."""
        base = self.base_cyclic.RefreshFeedback().base
        rotation = Rotation.from_euler(
            "zyx", [base.tool_pose_theta_z, base.tool_pose_theta_y, base.tool_pose_theta_x], degrees=True
        )
        move = rotation.apply(position)  # from the tool frame to the base frame

        action = Base_pb2.Action()
        action.name = "Relative Cartesian move"
        action.application_data = ""
        target = action.reach_pose.target_pose
        target.x = base.tool_pose_x + move[0]
        target.y = base.tool_pose_y + move[1]
        target.z = base.tool_pose_z + move[2]
        target.theta_x = base.tool_pose_theta_x
        target.theta_y = base.tool_pose_theta_y
        target.theta_z = base.tool_pose_theta_z

        return self.wait_for_action(lambda: self.base.ExecuteAction(action))

    def send_twist_command(self, vx, vy):
        """Move the tool sideways at (vx, vy) m/s in the tool frame. Stop if the speed is too high."""
        if vx**2 + vy**2 > self.V_max**2:
            print("Velocity too high: stopping the robot")
            self.stop()
            return False

        command = Base_pb2.TwistCommand()
        command.reference_frame = Base_pb2.CARTESIAN_REFERENCE_FRAME_TOOL
        command.duration = 0
        command.twist.linear_x = vx
        command.twist.linear_y = vy
        command.twist.linear_z = 0
        command.twist.angular_x = 0
        command.twist.angular_y = 0
        command.twist.angular_z = 0
        self.base.SendTwistCommand(command)
        return True
