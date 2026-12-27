---
title: FPV drones
description: The state of NodeFlight for FPV quadcopters. Flight control is planned. What exists today, what is missing, and where to follow the progress.
lead: Change how a quadcopter flies by changing a diagram. That is the plan. NodeFlight cannot fly a drone today.
illustration: quadcopter
order: 1
card:
  title: Fly an FPV drone
  text: Set up and tune a quadcopter from a diagram of its flight control.
components: [quadcopter]
---

## The idea

A flight controller reads a gyro and a receiver, computes, and drives four motors. That computation is usually fixed, and you tune its numbers.

NodeFlight makes the computation itself a diagram. Each block does one small job, and the wires show where every signal goes. You can tune a number, and you can also add a filter or change how the sticks act on the motors.

You are not meant to start from an empty page. The plan is a quadcopter project that you load, adapt to your drone and tune.

## What exists today

These parts are in the firmware:

- **Gyro and accelerometer:** a driver for the MPU-6500 sensor.
- **Receiver:** a module that decodes the F.Port protocol.
- **Servo output:** the pulse signal that servos use.
- **Recording:** a recorder that writes signals to an SD card.
- **Tuning while running:** parameters that change over USB, without a restart.

## What is missing

- A block for PID control
- Motor output to ESCs, such as DShot
- Attitude estimation, which works out the angle of the drone from its sensors
- Arming and failsafe handling
- A quadcopter project to load
- Support for a flight controller board. Current work uses development boards

Speed that suits a quadcopter is a design goal of the firmware. No flight has confirmed it.

## Follow the progress

There is nothing to install on a drone yet. To follow the work:

- Watch [nodeflight-fw](https://github.com/nodeflight/nodeflight-fw) on GitHub. The sensor, receiver and servo modules are in this repository.
- Ask a question in the [issues of nodeflight-fw](https://github.com/nodeflight/nodeflight-fw/issues).
- See the [overview](/overview/#state-of-the-parts) for the state of every part.
