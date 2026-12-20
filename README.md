# Highest wrinkle grasping

Find the grasping point on the highest wrinkle of a folded hospital gown, and guide a Kinova Gen3 arm to it with a camera mounted on the gripper.

This is the code of the paper [*Identification of the Highest Wrinkle Grasping Point of a Folded Hospital Gown*](https://ceur-ws.org/Vol-3323/paper7.pdf) (ALTRUIST workshop at ICSR 2022). It was developed during a research visit at the Institut de Robòtica i Informàtica Industrial (IRI, CSIC-UPC) in Barcelona in 2022.

![Kinova Gen3 arm with a custom gripper and an endoscopic camera](docs/setup.jpg)
*Experimental setup: Kinova Gen3 arm, custom gripper with an endoscopic camera, and the cloth. Figure 2 of the paper.*

## The problem

Robots that help dress patients first need to pick up the garment at the right place. Earlier work focused on finding the edges and corners of cloth. This project finds the highest wrinkle of a folded hospital gown, a good place to grasp it before unfolding it.

## How it works

1. **Camera.** An endoscopic camera on the gripper publishes images on the ROS topic `/usb_cam/image_raw`. Each image is cropped and resized to 300 × 300 pixels.
2. **Grasp detection.** A [GG-CNN2](https://github.com/dougsm/ggcnn) network, trained on images of the gown, predicts the grasp quality and angle for every pixel. The best grasp rectangle gives the grasping point.
3. **Visual servoing.** A proportional controller sends velocity commands to the arm until the grasping point is in the middle of the image (state `CENTERING`).
4. **Approach.** The arm moves towards the gown (state `APPROACHING`), then centres the grasping point again. The loop repeats until the arm is close to the table.

Every step is logged (grasp point, desired point, image, velocity) to a pickle file that `plot_data.py` can plot.

![The arm approaches the folded gown in four steps](docs/approach_steps.jpg)
*The arm approaches the folded gown until it reaches the highest wrinkle. Figure 3 of the paper.*

## Results (from the paper)

- **Dataset:** 121 RGB images of the gown, labelled by hand with grasp rectangles. About 3,000 images after augmentation (jitter, white noise, salt-and-pepper noise, median blur), split 80/20 for training and testing.
- **Robot trials:** in 20 trials on the Kinova Gen3 arm, the method reached 90% accuracy. Training accuracy was 98%.
- **Failure cases:** mechanical problems of the robot, grasp rectangles predicted away from the highest wrinkle, and wrong visual-servoing output.

## Repository structure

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

## Requirements

- A Kinova Gen3 arm with a camera mounted on the gripper.
- ROS 1 with Python 3, and the [`usb_cam`](http://wiki.ros.org/usb_cam) package for the camera.
- Kinova's [Kortex Python API](https://github.com/Kinovarobotics/kortex) (`kortex_api`), installed from the wheel file Kinova provides.
- The Python packages in [`requirements.txt`](requirements.txt): `pip install -r requirements.txt`.

## Run

```bash
roslaunch usb_cam usb_cam.launch                               # terminal 1: start the camera
python3 kinova_visual_servoing/utils/endoscopic_camera.py      # optional: check the cropped image
python3 run.py --ip 192.168.1.10                               # terminal 2: run the grasping loop
python3 plot_data.py dataset_<date>.pickle                     # plot the logged grasp point
```

`run.py` uses the robot's factory login by default. Change it with `--username` and `--password`. Use `--device cpu` on a computer without a GPU.

The code was cleaned up in 2026 for publication: English names and comments, license notices, the missing state-machine module, and two small bug fixes. It has not been tested on the robot again since then.

The repository contains one trained model, `epoch_151_iou_0.46`. It may not be the exact checkpoint used for the trials in the paper.

## Citation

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
