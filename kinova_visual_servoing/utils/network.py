import numpy as np
import kinova_visual_servoing.utils.grasp as grasp
import torch.utils.data
from models.common import post_process_output

class Network:

    def __init__(self, path, device):
        self.net = torch.load(path)
        self.device = torch.device(device)
        self.center = (-1, -1)


    def evaluate(self, image):
        with torch.no_grad():
            net_input = np.moveaxis(image, -1, 0)
            net_input = np.expand_dims(net_input, axis=0)  # add new dimension to (batch, channels, size)
            net_input_torch = torch.from_numpy(net_input)
            net_input_torch = net_input_torch.to(self.device)
            pred_pos, pred_cos, pred_sin, pred_width = self.net(net_input_torch)
            q_img, ang_img, _ = post_process_output(pred_pos,pred_cos,pred_sin,pred_width)
            #print(self.net(net_input_torch))
            #input()
            self.grasps = grasp.detect_grasps(q_img, ang_img, width_img=None, no_grasps=1)
            if len(self.grasps) == 0:
                return False
            self.center = self.grasps[0].center
            return True
