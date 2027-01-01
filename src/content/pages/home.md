---
title: "NodeFlight: control systems from node diagrams"
description: NodeFlight is an open source platform for embedded control systems, built from node diagrams. In early development.
tagline: Draw a control system as a diagram of nodes. Run it on a microcontroller.
notice: Early development. Parts of the platform run today, others are planned.
hero:
  light: ../../assets/editor-hero-light.png
  dark: ../../assets/editor-hero-dark.png
  alt: Editor window with the diagram of a low-pass filter as a control loop. A circle subtracts the output from the input, a triangle multiplies by a gain, and a block with an integral sign gives the output, which goes back to the circle. The catalog of blocks is on the left, the fields of the selected gain are on the right, and a list of problems is below.
  caption: The graphical editor, in development, with an example project. The diagram is a low-pass filter, and its gain is selected.
chain:
  diagram: Blocks and wires describe the control system.
  netlist: The compiler writes the diagram as a list of blocks and connections.
  device: The firmware loads the list and runs the blocks at fixed rates.
---

The firmware runs on STM32F7 development boards and, with partial support, on the nRF52840. The command-line tools compile and deploy projects. A project is a set of text files. The graphical editor changes its diagrams and values, compiles it, simulates it on a computer with Linux, and deploys it to a device.
