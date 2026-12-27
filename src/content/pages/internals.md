---
title: Under the hood
description: How the NodeFlight repositories, programs, files and the device connect, with the file formats, the firmware, the host tools and the state of every part.
lead: A project is a set of text files. The compiler turns it into netlists, and the firmware on the device loads them. Select a program in the diagram to open its documentation.
illustration: chip
order: 3
card:
  title: Under the hood
  text: See how the toolchain fits together, with its file formats and the firmware.
components: [firmware, nfutil]
---

## How the parts connect

**The firmware build gives two results.** One is the firmware image, with a small netlist that starts the board. The other is the catalog, which describes the modules, pins and peripherals of that firmware. The catalog goes into the project.

**A project names everything that a build needs.** It has graphs, a hardware file that assigns peripherals and pins, values for the params, and the catalog. Graphs can come from libraries, which several projects share.

**`nfbuild` compiles the project.** The result is several netlists and a manifest with checksums. The same input gives the same bytes.

**`nfdevice` deploys the build.** It writes the files to the SD card of the device, restarts it, and compares what the device runs with the manifest. The same program reads the log, changes params and copies recordings to the computer.

**The text files are the source.** Every editor and every program works on the same files. `nflsp` serves editors, and `nfmcp` serves AI clients.

**The simulation runs the firmware modules on a computer.** Time is simulated, so the results do not depend on the speed of the computer.
