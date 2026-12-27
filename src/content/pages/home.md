---
title: "NodeFlight: control systems from node diagrams"
description: NodeFlight is an open source platform for embedded control systems, built from node diagrams. In early development.
tagline: Draw a control system as a diagram of nodes. Run it on a microcontroller.
notice: Early development. Parts of the platform run today, others are planned.
hero:
  light: ../../assets/editor-hero-light.png
  dark: ../../assets/editor-hero-dark.png
  alt: Editor window with a diagram in which a sine generator feeds a low-pass filter. The catalog of blocks is on the left, the fields of the selected filter are on the right, and a list of problems is below.
  caption: The graphical editor, in development, with an example project. The low-pass filter is selected.
chain:
  diagram: Blocks and wires describe the control system.
  netlist: The compiler writes the diagram as a list of blocks and connections.
  device: The firmware loads the list and runs the blocks at fixed rates.
---

The firmware runs on STM32F7 development boards and, with partial support, on the nRF52840. The command-line tools compile and deploy projects. A project is a set of text files. The graphical editor changes its diagrams and values, and cannot build, deploy or simulate yet.
