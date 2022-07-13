import matplotlib.pyplot as plt
import pickle as pl
import numpy as np



with open("/home/oli/robot-code-ggcnn/spain_clothes_manipulation/prova7.pickle", 'rb') as fl:
    data = pl.load(fl)
    print("data",data)
    fig, ax = plt.subplots(2)
    ax[0].plot(data["center_measured_x"], label="misurati")
    ax[0].plot(data["center_desired_x"], label="desiderati")
    ax[0].set_title('x')
    ax[1].plot(data["center_measured_y"], label="misurati")
    ax[1].plot(data["center_desired_y"], label="desiderati")
    ax[1].set_title('y')
#fig1["center_measured_x"][0].show()
    plt.show()

print("fatto")

