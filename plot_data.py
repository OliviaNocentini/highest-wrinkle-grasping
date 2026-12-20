"""Plot the measured and desired grasp-point position from a log saved by run.py.

Usage: python plot_data.py dataset_2022_07_15_10_30_00.pickle
"""

import pickle
import sys

import matplotlib.pyplot as plt

with open(sys.argv[1], "rb") as file:
    data = pickle.load(file)

fig, axes = plt.subplots(2, sharex=True)
for axis, name in zip(axes, ["x", "y"]):
    axis.plot(data[f"center_measured_{name}"], label="measured")
    axis.plot(data[f"center_desired_{name}"], label="desired")
    axis.set_ylabel(f"{name} (pixels)")
    axis.legend()
axes[1].set_xlabel("step")
plt.show()
