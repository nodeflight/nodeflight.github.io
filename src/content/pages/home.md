---
title: "NodeFlight: control systems from node diagrams"
description: NodeFlight is an open source platform for embedded control systems, built from node diagrams. In early development.
tagline: Draw a control system as a diagram of nodes. Run it on a microcontroller.
notice: Early development. Parts of the platform run today, others are planned.
hero:
  light: ../../assets/editor-hero-light.png
  dark: ../../assets/editor-hero-dark.png
  alt: Editor window with a low-pass filter drawn as a block diagram with a feedback wire, the files of the project on the left and a list of problems below.
  caption: The graphical editor, in development, with a low-pass filter from an example project.
chain:
  diagram: Blocks and wires describe the control system.
  netlist: The compiler writes the diagram as a list of blocks and connections.
  device: The firmware loads the list and runs the blocks at fixed rates.
---

The firmware runs on STM32F7 development boards, and the command-line tools compile and deploy projects. You write a project as text files. The graphical editor shows its diagrams and moves blocks, and cannot add blocks or wires yet.
