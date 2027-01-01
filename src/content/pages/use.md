---
title: Using NodeFlight
description: How to run an existing NodeFlight project on your board. Flash the firmware, deploy, read the log, tune params, copy recordings. State of FPV drones.
lead: Take an existing project, write it to a board, and tune it while it runs.
illustration: quadcopter
order: 1
card:
  title: Using NodeFlight
  text: Deploying an existing system to your target, for example an FPV drone.
components: [nfdevice, quadcopter]
---

<div class="notice" role="note">

**NodeFlight is under development. There is no working deployment for end users yet.** The steps on this page are for development boards and for people who follow the project. There is no finished system to install on a drone or any other target.

</div>

## What you need

- **A project for your board.** The hardware file of a project assigns the pins of one board, so another board needs another hardware file. The [example projects](https://github.com/nodeflight/nodeflight-tools/blob/main/tests/fixtures/examples/README.md) are for development boards. To make a system of your own, see [Build a control system](/build/).
- **A development board.** The [firmware documentation](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/index.md) lists the chips and how far each one is supported. The steps below are for two boards, `nucleo-f722ze` and `nucleo-f746zg`. The firmware has a deployment for each, which is the configuration that starts a board. The deployment `nrf52840-dk` runs without an SD card, so these steps do not cover it.
- **An SD card**, connected to the pins that `boot.nfnet` of the deployment names. The device loads the project from the card.
- **Two USB connections.** ST-LINK flashes the firmware. The USB port of the chip carries the log, the params and the files.
- **The host programs `nfutil`, `nfbuild` and `nfdevice`.** There are no downloads. The [README of nodeflight-tools](https://github.com/nodeflight/nodeflight-tools/blob/main/README.md) describes how to build them from source.

The steps below use the command line, and follow the documentation of the repositories. They are an outline, not a tested tutorial. In the commands, replace the names in angle brackets, `bench.nfproj` with your project file, and `nucleo-f722ze` with your board.

## Flash the board

In a checkout of `nodeflight-fw`, fetch the submodules, then build the firmware and flash it:

```sh
git submodule update --init
./tools/deploy.sh deployments/nucleo-f722ze
```

[Compilation and installation](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/install.md) lists the programs that the build requires. The build runs on Linux on x86_64. The board needs this step once. Later versions of the firmware can go over the USB port of the chip, see [Update the firmware](/use/update/).

## Compile the project

The catalog describes the modules, pins and peripherals of one firmware build. `deploy.sh` has created it together with the firmware, in `out/nucleo-f722ze/catalog`. Without a board, create only the catalog in the checkout of `nodeflight-fw`:

```sh
./configure.sh
ninja out/nucleo-f722ze/catalog/catalog.nfcat
```

In the directory of the project, copy it to the path that the project names as its catalog, `catalog` in this example. Then compile the project:

```sh
nfutil catalog import <nodeflight-fw>/out/nucleo-f722ze/catalog catalog
rm -rf build && nfbuild bench.nfproj --out build
```

[`nfbuild`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfbuild.md) writes netlists, the files that the device loads, and a manifest with their checksums. It accepts only a missing or empty output directory.

## Deploy

`<port>` is the serial port of the device. On Linux, use its path in `/dev/serial/by-id/`, which stays the same after a restart.

```sh
nfdevice --port <port> deploy build
nfdevice --port <port> info build
```

[`deploy`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfdevice.md#deploy) checks that the build fits the firmware, writes the changed files to the SD card and restarts the device. It ends with `deployed:` and the name of the project when the device runs what you compiled. [`info`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfdevice.md#info) repeats the comparison at any time, and prints the timing of the schedules. Its line `reset:` tells why the device started last, such as `power-on` or `software`. See [Reset cause](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/identity.md#reset-cause) for what each chip can tell, and which causes have not been tested.

When the device rejects a line, `deploy` reports the line and the block in the project that it comes from. You can repeat the command after every failure.

## Use the editor with a board

The [graphical editor](/build/) shows the state of a device beside the diagram. Choose **Connect device** in the menu of the window, select the port and press **Connect**.

- The panel **Device** has the values of `nfdevice info`, such as the uptime and the timing of the schedules.
- The panel and the status bar tell whether the device runs the open project, the same configuration with other values, or another configuration.
- When the device has stopped loading at a line, the panel leads to the block that the line comes from. This needs the same project in the editor as on the device.
- The panel **Log** shows the log lines of the device from the connection on, and can search and copy them.
- **Files** in the panel **Device** shows the files of the device. You can open a file and save a copy of it on the computer.
- **Live values** shows the values at the wires while the device runs, when the configuration of the device has a [monitor module](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md#live-values).

The editor changes three things on a device, each one only after you ask for it: the value of a param, the files of the project with **Deploy**, and the firmware with **Update firmware**. A deployment first shows which files it writes and which changed values the restart loses, and can keep those values in the project. See [Deployment and restart](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md#deployment-and-restart).

While the editor is connected, `nfdevice` cannot use the port. Press **Disconnect** before you run a command. See [Device](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md#device) for all messages.

## Read the log

```sh
nfdevice --port <port> log
```

The command prints new log lines until you interrupt it. Only one program at a time can use the port, so stop the log before you start another command.

## Tune while it runs

A param is a number that the project declares for tuning. The first command lists the params with their names. The second one changes a param without a restart, here `lp_gain` of the example project `bench`:

```sh
nfdevice --port <port> vars
nfdevice --port <port> vars set lp_gain=20
```

The device checks the type and the range. It drops the value at the next restart, also at the restart of `deploy`. To keep the values, take them back into the project, compile it and deploy it:

```sh
nfdevice --port <port> pull bench.nfproj
rm -rf build && nfbuild bench.nfproj --out build
nfdevice --port <port> deploy build
```

[`pull`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfdevice.md#pull) writes the changed values into the variables files of the project. With `--dry-run`, it prints the changes and writes nothing.

## Copy recordings

A project with a [recorder](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/modules/recorder.md) writes signals to files on the SD card, numbered from `00001.nfrec`. When the disk of the recorder is `ext`, as in the deployments, the files are in `/ext/rec`. List them, copy one, and convert it to a CSV table:

```sh
nfdevice --port <port> ls /ext/rec
nfdevice --port <port> get /ext/rec/00001.nfrec
nfutil record to-csv 00001.nfrec 00001.csv
```

## FPV drones

**NodeFlight cannot fly a drone today.** The quadcopter is the main target of the project, and its flight control is planned.

The computation of a flight controller is usually fixed, and you tune its numbers. NodeFlight makes the computation itself a diagram: you can also add a filter, or change how the sticks act on the motors. The plan is a quadcopter project that you load, adapt to your drone and tune.

### What exists

These parts are in the firmware:

- **Gyro and accelerometer:** drivers for the sensors MPU-6500 and MPU-6000. The one for the MPU-6000 has been tested on the flight controller Holybro Kakute F7 HDV. See [the axes and the noise of the sensor on that board](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/kakute-f7-hdv.md)
- **Receiver:** modules that decode the protocols F.Port and CRSF. The one for CRSF has worked with an ExpressLRS receiver
- **Motor output:** DShot 300 and 600. At DShot 600, it has run motors without propellers at a low throttle, on the four outputs of the Kakute F7 HDV. These tests ran with earlier versions. With the present version, the pulses at the rates of DShot 300 and 600 were measured and right on one output of the NUCLEO-F746ZG and one of the NUCLEO-F722ZE, without an ESC. The ESC has to stop the motor by itself when the signal ends, see [Failsafe of the ESC](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/modules/receivers_outputs.md#failsafe-of-the-esc)
- **Arming:** modules that give the motor output a permit to run, which expires after a short time. They have passed unit tests, and the switch sequence a trial on one board without an ESC or a motor. In the tests with motors, they started with a permit and stopped when it ended. These tests ran before the gate got its inputs `arm_criteria` and `run_criteria`. See [Arming](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/system/arming.md)
- **Filters:** low-pass, high-pass, notch and band-pass, with a fixed frequency or one that moves. See [Filters](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/filters.md)
- **Servo output:** the pulse signal that servos use. It starts with the first value of the configuration, and a servo that has power moves to that position. See [Servos](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/modules/receivers_outputs.md#servos)
- **Recording and tuning:** the recorder and the params of the sections above

### What is missing

- A block for PID control
- A measurement of the motor pulses on four outputs at the same time
- A test of the motor output with propellers, at a higher throttle, and with a different throttle on each motor
- Attitude estimation, which works out the angle of the drone from its sensors
- Failsafe handling for a drone
- A quadcopter project to load
- A flight controller board that is tested as a whole. On the Holybro Kakute F7 HDV, earlier versions of the firmware have run with USB, the control protocol, the log, the SD card, a CRSF receiver, the motion sensor and the four motor outputs, without propellers. See [what is tested on the board](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/kakute-f7-hdv.md#tested-on-the-board)

Speed that suits a quadcopter is a design goal of the firmware. No flight has confirmed it.

### Follow the progress

Watch [nodeflight-fw](https://github.com/nodeflight/nodeflight-fw) on GitHub, which has the sensor, receiver and motor modules, or ask in its [issues](https://github.com/nodeflight/nodeflight-fw/issues). The table [State of the parts](/internals/#state-of-the-parts) shows what is available.
