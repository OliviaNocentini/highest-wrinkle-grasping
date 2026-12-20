"""Run the trained GG-CNN2 network on a camera image and keep the best grasp."""

import numpy as np
import torch

import kinova_visual_servoing.utils.grasp as grasp
from models.common import post_process_output


class Network:
    def __init__(self, path, device):
        self.device = torch.device(device)
        # The file stores the whole model, not only the weights, so weights_only=False is needed.
        self.net = torch.load(path, map_location=self.device, weights_only=False)
        self.center = (-1, -1)
        self.grasps = []

    def evaluate(self, image):
        """Find the best grasp in an RGB image (height x width x 3, values 0-1). Return False if there is none."""
        with torch.no_grad():
            net_input = np.expand_dims(np.moveaxis(image, -1, 0), axis=0)  # (batch, channels, height, width)
            pred_pos, pred_cos, pred_sin, pred_width = self.net(torch.from_numpy(net_input).to(self.device))
        q_img, ang_img, _ = post_process_output(pred_pos, pred_cos, pred_sin, pred_width)
        self.grasps = grasp.detect_grasps(q_img, ang_img, width_img=None, no_grasps=1)
        if not self.grasps:
            return False
        self.center = self.grasps[0].center  # (row, column) in the image
        return True
