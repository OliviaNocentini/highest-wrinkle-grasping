# From GG-CNN (https://github.com/dougsm/ggcnn), unchanged.
# BSD 3-Clause, Copyright (c) 2018 Douglas Morrison, ACRV, QUT, see licenses/GGCNN-LICENSE.

def get_network(network_name):
    network_name = network_name.lower()
    if network_name == 'ggcnn':
        from .ggcnn import GGCNN
        return GGCNN
    elif network_name == 'ggcnn2':
        from .ggcnn2 import GGCNN2
        return GGCNN2
    else:
        raise NotImplementedError('Network {} is not implemented'.format(network_name))
