<div align="center">

# Highest Wrinkle Grasping

### Identification of the Highest Wrinkle Grasping Point of a Folded Hospital Gown

Olivia Nocentini · Jaeseok Kim · Julia Borras · Guillem Alenyà · Filippo Cavallo

*ALTRUIST workshop at the 14th International Conference on Social Robotics (ICSR 2022)*

<a href="https://ceur-ws.org/Vol-3323/paper7.pdf"><img src="https://img.shields.io/badge/Paper-CEUR--WS%20Vol.%203323-B31B1B" alt="Paper"></a>
<img src="https://img.shields.io/badge/ICSR%202022-ALTRUIST%20workshop-1F6FEB" alt="ICSR 2022, ALTRUIST workshop">
<img src="https://img.shields.io/badge/ROS-1-22314E?logo=ros&logoColor=white" alt="ROS 1">
<img src="https://img.shields.io/badge/PyTorch-GG--CNN2-EE4C2C?logo=pytorch&logoColor=white" alt="PyTorch, GG-CNN2">
<img src="https://img.shields.io/badge/Robot-Kinova%20Gen3-555555" alt="Kinova Gen3">
<a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow" alt="MIT License"></a>

<a href="https://ceur-ws.org/Vol-3323/paper7.pdf"><b>Paper</b></a> ·
<a href="#how-it-works"><b>How it works</b></a> ·
<a href="#results"><b>Results</b></a> ·
<a href="#getting-started"><b>Getting started</b></a> ·
<a href="#citation"><b>Citation</b></a>

<br>

<img src="docs/setup.jpg" width="85%" alt="Kinova Gen3 arm with a custom gripper and an endoscopic camera, above a folded hospital gown">

<sub><i>Experimental setup: Kinova Gen3 arm, custom gripper with an endoscopic camera, and the folded gown (Figure 2 of the paper).</i></sub>

</div>

<br>

This repository contains the code of the paper. A camera on the gripper looks at a folded hospital gown, a neural network finds the grasping point on its highest wrinkle, and a visual-servoing loop guides a Kinova Gen3 arm to it.

## The problem

Robots that help dress patients first need to pick up the garment at the right place. Earlier work focused on finding the edges and corners of cloth. This project finds the highest wrinkle of a folded hospital gown, a good place to grasp it before unfolding it.

## How it works

1. **Camera.** An endoscopic camera on the gripper publishes images on the ROS topic `/usb_cam/image_raw`. Each image is cropped and resized to 300 × 300 pixels.
2. **Grasp detection.** A [GG-CNN2](https://github.com/dougsm/ggcnn) network, trained on images of the gown, predicts the grasp quality and angle for every pixel. The best grasp rectangle gives the grasping point.
3. **Visual servoing.** A proportional controller moves the arm sideways until the grasping point is within 10 pixels of the middle of the image (state `CENTERING`).
4. **Approach.** The arm moves towards the gown (state `APPROACHING`), then centres the grasping point again. The loop repeats for at most 50 steps.

```mermaid
flowchart LR
    camera["Endoscopic camera<br/>300 × 300 image"]
    network["GG-CNN2<br/>best grasp point"]
    found{"Grasp<br/>found?"}
    centred{"Within 10 px<br/>of the centre?"}
    search["Small<br/>search move"]
    servo["CENTERING<br/>P-controller moves<br/>the arm sideways"]
    approach["APPROACHING<br/>move towards<br/>the gown"]

    camera --> network --> found
    found -- no --> search --> camera
    found -- yes --> centred
    centred -- no --> servo --> camera
    centred -- yes --> approach --> camera
```

Every step is logged (grasp point, desired point, image, velocity) to a pickle file that `plot_data.py` can plot.

<div align="center">

<img src="docs/approach_steps.jpg" width="85%" alt="Four photos of the arm approaching the folded gown">

<sub><i>The arm approaches the folded gown until it reaches the highest wrinkle (Figure 3 of the paper).</i></sub>

</div>

## Results

<div align="center">
<table>
  <tr>
    <td align="center" width="33%"><h3>90%</h3>accuracy in 20 trials<br>on the real robot</td>
    <td align="center" width="33%"><h3>98%</h3>training<br>accuracy</td>
    <td align="center" width="33%"><h3>121 → 3,000</h3>labelled images, before<br>and after augmentation</td>
  </tr>
</table>
</div>

- **Dataset:** 121 RGB images of the gown, labelled by hand with grasp rectangles. Augmentation (jitter, white noise, salt-and-pepper noise, median blur) brings them to about 3,000, split 80/20 for training and testing.
- **Failure cases:** mechanical problems of the robot, grasp rectangles predicted away from the highest wrinkle, and wrong visual-servoing output.

## Getting started

### Requirements

- A Kinova Gen3 arm with a camera mounted on the gripper.
- ROS 1 with Python 3, and the [`usb_cam`](http://wiki.ros.org/usb_cam) package for the camera.
- Kinova's [Kortex Python API](https://github.com/Kinovarobotics/kortex) (`kortex_api`), installed from the wheel file Kinova provides.
- The Python packages in [`requirements.txt`](requirements.txt): `pip install -r requirements.txt`.

### Run

```bash
roslaunch usb_cam usb_cam.launch                               # terminal 1: start the camera
python3 kinova_visual_servoing/utils/endoscopic_camera.py      # optional: check the cropped image
python3 run.py --ip 192.168.1.10                               # terminal 2: run the grasping loop
python3 plot_data.py dataset_<date>.pickle                     # plot the logged grasp point
```

`run.py` uses the robot's factory login by default. Change it with `--username` and `--password`. Use `--device cpu` on a computer without a GPU.

> [!NOTE]
> The code was cleaned up in 2026 for publication: English names and comments, license notices, the missing state-machine module, and two small bug fixes. It has not been tested on the robot again since then.
>
> The repository contains one trained model, `epoch_151_iou_0.46`. It may not be the exact checkpoint used for the trials in the paper.

<details>
<summary><b>Repository structure</b></summary>

```
run.py                        main loop: camera → network → controller → robot
plot_data.py                  plot a log saved by run.py
kinova_visual_servoing/
  epoch_151_iou_0.46          trained GG-CNN2 model
  utils/
    endoscopic_camera.py      ROS camera subscriber: crop and resize
    network.py                run GG-CNN2 and keep the best grasp
    controller.py             proportional visual-servoing controller
    robot.py                  move the Kinova arm through the Kortex API
    state_machine.py          CENTERING and APPROACHING states
    grasp.py                  grasp rectangles (from GG-CNN)
    device_connection.py      robot connection (from Kinova's examples)
models/                       GG-CNN and GG-CNN2 networks (from GG-CNN)
licenses/                     licenses of the third-party code
docs/                         figures
```

</details>

## Citation

If you use this code, please cite the paper:

```bibtex
@inproceedings{nocentini2022wrinkle,
  author    = {Nocentini, Olivia and Kim, Jaeseok and Borras, Julia and Aleny{\`a}, Guillem and Cavallo, Filippo},
  title     = {Identification of the Highest Wrinkle Grasping Point of a Folded Hospital Gown},
  booktitle = {Proceedings of the 2nd Workshop on Social Robots for Personalized, Continuous and Adaptive Assistance (ALTRUIST 2022), co-located with the 14th International Conference on Social Robotics (ICSR 2022)},
  series    = {CEUR Workshop Proceedings},
  volume    = {3323},
  pages     = {66--75},
  year      = {2022},
  url       = {https://ceur-ws.org/Vol-3323/paper7.pdf}
}
```

## License and credits

The code in this repository is released under the [MIT License](LICENSE). The third-party files below keep their own licenses.

- `models/` and `kinova_visual_servoing/utils/grasp.py` come from [GG-CNN](https://github.com/dougsm/ggcnn) by Douglas Morrison (BSD 3-Clause, see [`licenses/GGCNN-LICENSE`](licenses/GGCNN-LICENSE)).
- `kinova_visual_servoing/utils/device_connection.py` and parts of `robot.py` come from Kinova's [Kortex API examples](https://github.com/Kinovarobotics/kortex) (BSD 3-Clause, see [`licenses/KINOVA-LICENSE`](licenses/KINOVA-LICENSE)).
- The figures are from the paper, published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
