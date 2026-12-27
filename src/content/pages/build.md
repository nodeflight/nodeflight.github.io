---
title: Build a control system
description: How NodeFlight turns a node diagram into a running control system, with an example from graph to netlist and the tools that exist today.
lead: Describe a control system as blocks and wires. NodeFlight compiles the diagram and runs it on a microcontroller, without firmware code of your own.
illustration: control loop
order: 2
card:
  title: Build a control system
  text: Connect sensors, math and outputs as blocks, and run the diagram on a board.
components: [nfbuild, nfgui]
---

## Concepts

**Block.** One operation: an addition, an integration, a sensor, an output. The firmware provides the block types, called modules.

**Graph.** Blocks and the wires between them. A graph can contain other graphs, so a filter that you draw once serves many projects.

**Schedule.** A set of blocks that run together at one rate, such as 1000 Hz, with a priority. The compiler sorts the blocks of a schedule, so that a block runs after the ones it reads from.

**Feedback.** A loop needs one value from the run before. The compiler finds the loop and places that delay.

**Param.** A number that you tune, with a default and a range. It changes on the running device.

**Quantity.** A wire carries a physical quantity, such as an angle or an angle per time. The compiler rejects a wire between two quantities that do not agree.

## Example: a low-pass filter

A first-order low-pass filter is a small control loop. It compares the input with the output, multiplies the difference by a gain, and integrates the result.

<figure class="wide">
<div class="scroll" role="group" aria-label="Diagram of the low-pass filter" tabindex="0">

![Block diagram: the input goes through the blocks err, rate and int to the output. A feedback wire leads from the output of int back to err.](../../assets/lowpass1.svg)

</div>
<figcaption>

Drawn by `nfutil render` from [lowpass1.nfgraph](https://github.com/nodeflight/nodeflight-tools/blob/main/tests/fixtures/examples/nf-wave/lowpass1.nfgraph). The badge z<sup>-1</sup> marks the delay of the feedback.

</figcaption>
</figure>

A graph is a text file. This is the block `rate`, with its position in the drawing, its schedule and its two inputs:

```kdl
block rate module=mul_f {
    at 260 50
    arg schedule=loop
    input in_1 from="err.out"
    input in_2 param=gain
}
```

The project [bench-lib](https://github.com/nodeflight/nodeflight-tools/blob/main/tests/fixtures/examples/bench-lib/system.nfgraph) uses the filter under the name `lp`, at 1000 Hz. `nfbuild` compiles the project to a [netlist](https://github.com/nodeflight/nodeflight-tools/blob/main/tests/fixtures/examples/bench-lib/build/bench_lib.nfnet). This part is the filter:

```text
#@ origin nf-wave/lowpass1.nfgraph block=err instance=lp
#@ feedback in_2 lp/int.out
#@ rate in_1 gen/add.out slow 100 fast 1000
mod lp/err sub_f fast gen/add.out lp/int.out
#@ origin nf-wave/lowpass1.nfgraph block=rate instance=lp
mod lp/rate mul_f fast lp/err.out @lp/gain
#@ origin nf-wave/lowpass1.nfgraph block=int instance=lp
mod lp/int int_f fast lp/rate.out
```

Each `mod` line creates one block on the device. The lines are in the order in which the blocks run. `@lp/gain` is the param, which you can change while the filter runs.

## From project to device

Today, you edit a project as text files, or its graphs and values in the graphical editor, and build and deploy it with command-line programs. You build the programs and the firmware from source. These steps follow the documentation of the repositories. They are an outline, not a tested tutorial.

1. Build the firmware for a supported board and flash it. See [compilation and installation](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/install.md).
2. Build the [host programs](https://github.com/nodeflight/nodeflight-tools/blob/main/README.md).
3. Create a project. The [example projects](https://github.com/nodeflight/nodeflight-tools/blob/main/tests/fixtures/examples/README.md) show the files.
4. Import the catalog of the board with `nfutil catalog import`. The catalog lists the modules, pins and peripherals of the firmware.
5. Check the project with [`nfutil check`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfutil.md#check).
6. Compile it with [`nfbuild`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfbuild.md).
7. Write it to the SD card of the device with [`nfdevice deploy`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfdevice.md#deploy). The command restarts the device and compares what it runs with the build.
8. Read the log with `nfdevice log`, and tune with `nfdevice vars set`. `nfdevice pull` copies the tuned values back into the project.

The [firmware documentation](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/index.md) lists the boards and how far each one is supported.

## Editing

Any text editor works. The [extension for VS Code](https://github.com/nodeflight/nodeflight-vscode/blob/main/README.md) adds highlighting, build tasks, and the errors, hints and completion of the language server [`nflsp`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nflsp.md). Other editors with a client for the Language Server Protocol can use `nflsp` directly.

The graphical editor [`nfgui`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md) is in development. It opens a project, adds blocks from a catalog, connects them with wires, lists problems, and saves to the text files. Its inspector shows the fields of the selected block: name, arguments, inputs, and params with their unit and range. It also edits the schedules of a graph and the values of the project. Every change can be undone. The editor cannot build or deploy yet.

## Without a board

A [simulation](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/simulation.md) runs the modules of the firmware as a program on your computer, in simulated time. It takes a netlist and recorded or generated inputs, and writes the outputs to files. [`nfutil record`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfutil.md#record) converts these files from and to CSV, and also the recordings of a device.

A [scenario](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nfscen.md) describes a test in simulated time: the inputs of a graph, the signals to record, and limits on them. `nfutil check` checks a scenario file. The program that runs scenarios, `nfsim`, is not available yet.

## Questions

Ask in the [issues of nodeflight-tools](https://github.com/nodeflight/nodeflight-tools/issues).
