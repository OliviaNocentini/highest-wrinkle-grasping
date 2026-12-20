"""Grasp a piece of cloth with a Kinova arm guided by an endoscopic camera on the gripper.

In every camera image a GG-CNN2 network finds the best grasp point. A proportional
visual-servoing controller moves the arm sideways until that point is in the middle
of the image (CENTERING), then the arm moves towards the cloth (APPROACHING), and the
loop starts again. All measurements are saved to a pickle file; plot them with plot_data.py.
"""

import argparse
import pickle
from datetime import datetime
from pathlib import Path

import rospy

from kinova_visual_servoing.utils.controller import Controller
from kinova_visual_servoing.utils.endoscopic_camera import EndoscopicCamera
from kinova_visual_servoing.utils.network import Network
from kinova_visual_servoing.utils.robot import Robot
from kinova_visual_servoing.utils.state_machine import StateMachine

MAX_STEPS = 50
MAX_ATTEMPTS = 20  # images without a grasp plus approach moves
CENTERED_PIXELS = 10  # the grasp point is centred when it is closer than this to the middle
MIN_TOOL_HEIGHT = 0.05  # metres: stop moving sideways when the tool is this close to the table
SEARCH_MOVE = [0.01, 0, -0.01]  # metres, tool frame: small move when no grasp is found
APPROACH_MOVE = [0.03, 0, -0.07]  # metres, tool frame: move towards the cloth


def parse_arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    # Factory defaults of the Kinova arm, as in Kinova's examples.
    parser.add_argument("--ip", default="192.168.1.10", help="IP address of the robot")
    parser.add_argument("-u", "--username", default="admin", help="robot username")
    parser.add_argument("-p", "--password", default="admin", help="robot password")
    parser.add_argument("--weights", default="kinova_visual_servoing/epoch_151_iou_0.46", help="trained GG-CNN2 model")
    parser.add_argument("--device", default="cuda:0", help="torch device, for example cuda:0 or cpu")
    parser.add_argument("--output", default=".", help="folder for the log file")
    return parser.parse_args()


def save_log(log, folder):
    path = Path(folder) / f"dataset_{datetime.now():%Y_%m_%d_%H_%M_%S}.pickle"
    with open(path, "wb") as file:
        pickle.dump(log, file, protocol=pickle.HIGHEST_PROTOCOL)
    print(f"Saved {path}")


def main():
    args = parse_arguments()
    rospy.init_node("cloth_grasping", anonymous=True)

    camera = EndoscopicCamera()
    net = Network(path=args.weights, device=args.device)
    controller = Controller()
    robot = Robot(args)
    rospy.sleep(5)  # wait for the first camera images

    keys = ["center_measured_x", "center_measured_y", "center_desired_x", "center_desired_y",
            "image", "grasping_rectangles", "vel_x", "vel_y"]
    log = {key: [] for key in keys}

    state = StateMachine.CENTERING
    attempts = 0
    for _ in range(MAX_STEPS):
        if state == StateMachine.CENTERING:
            image = camera.image
            if not net.evaluate(image):
                print("No grasp found in the image")
                attempts += 1
                if attempts == MAX_ATTEMPTS:
                    break
                robot.position_command(SEARCH_MOVE)
            else:
                y, x = net.center
                log["center_measured_x"].append(x)
                log["center_measured_y"].append(y)
                log["center_desired_x"].append(controller.cx)
                log["center_desired_y"].append(controller.cy)
                log["image"].append(image)
                log["grasping_rectangles"].append(net.grasps)

                if robot.get_tool_pose()[2] < MIN_TOOL_HEIGHT:
                    robot.send_twist_command(0, 0)
                else:
                    vx, vy = controller.compute_velocity(x, y)
                    vx = -vx  # tool frame: +vx moves up in the image, +vy moves right
                    log["vel_x"].append(vx)
                    log["vel_y"].append(vy)
                    robot.send_twist_command(vx, vy)

                error = controller.compute_error(x, y)
                print(f"State {state.name}, error {error:.1f} pixels")
                if error < CENTERED_PIXELS:
                    state = StateMachine.APPROACHING

        elif state == StateMachine.APPROACHING:
            robot.position_command(APPROACH_MOVE)
            attempts += 1
            if attempts == MAX_ATTEMPTS:
                break
            state = StateMachine.CENTERING

        rospy.sleep(0.05)

    save_log(log, args.output)


if __name__ == "__main__":
    main()
