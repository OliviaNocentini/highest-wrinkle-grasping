import numpy as np
import grasp
import torch.utils.data

class Network:

    def __init__(self,path,device):
        self.net = torch.load(path)
        self.device = torch.device(device)
        self.center= (-1,-1)

    def evaluate(self,image):
        net_imput=np.moveaxis(image, -1, 0)
        net_imput=np.expand_dims(net_imput,axis=0)  # add new dimension to (batch, channels, size)
        net_imput_torch=torch.from_numpy(net_imput)
        net_imput_torch=net_imput_torch.to(self.device)
        q_img, ang_img, width_img=self.net(net_imput_torch)
        grasps=grasp.detect_grasps(q_img, ang_img, width_img=None, no_grasps=1)
        if len(grasps) == 0:
            return False
        self.center=grasps[0].center
        return True

