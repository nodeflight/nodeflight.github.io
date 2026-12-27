---
title: "NodeFlight: control systems from node diagrams"
description: NodeFlight is an open source platform for embedded control systems, built from node diagrams. In early development.
tagline: Draw a control system as a diagram of nodes. Run it on a microcontroller.
notice: Early development. Parts of the platform run today, others are planned.
hero:
  image: ../../assets/editor-hero.png
  alt: Editor window with a low-pass filter drawn as a block diagram, a project tree on the left and the properties of the selected block on the right.
  caption: Design mockup of the graphical editor, which is in development.
chain:
  diagram: Blocks and wires describe the control system.
  netlist: The compiler writes the diagram as a list of blocks and connections.
  device: The firmware loads the list and runs the blocks at fixed rates.
---

The firmware runs on STM32F7 development boards, and the command-line tools compile and deploy projects. A project is a set of text files until the graphical editor is ready.
