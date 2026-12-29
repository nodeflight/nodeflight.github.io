---
title: Files and netlists
description: The files of a NodeFlight project, from graph file to netlist, with an example, the text tools that work on them, and the format specifications.
lead: Every program works on the same text files. The compiler turns them into netlists, which the device loads.
order: 1
summary: What a project consists of, how a graph becomes a netlist, and the tools for text files.
---

## Files of a project

| File | Content |
| - | - |
| [`.nfproj`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nfproj.md) | The project: names the other files that a build reads, and the directory on the device |
| [`.nfgraph`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nfgraph.md) | One graph: blocks, wires, labels, params and the layout of the drawing |
| [`.nfhw`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nfhw.md) | Hardware: the peripherals with their pins and DMA streams |
| [`.nfvars`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nfvars.md) | Values of params, in place of their defaults |
| [`.nflib`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nflib.md) | A library: graphs that several projects share |
| [`catalog/`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nfcat.md) | Copy of the descriptions of one firmware build: modules with their symbols, peripherals, chip and board |
| [`.nfscen`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nfscen.md) | A scenario: a test of a graph in simulated time |

These files, apart from the netlists in the catalog, are written in a subset of the document language KDL. The compiler writes two more kinds: [netlists](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/configuration.md), `.nfnet`, and the [manifest](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nfman.md), `main.nfman`, with the checksums of the inputs and outputs.

The top graph of a project connects the hardware: timers, sensors and outputs. The graphs below it hold the control loops. They name no hardware, so another board can use them unchanged.

## From graph to netlist

A first-order low-pass filter is a small control loop. It compares the input with the output, multiplies the difference by a gain, and integrates the result.

<figure class="wide">
<div class="scroll" role="group" aria-label="Diagram of the low-pass filter" tabindex="0">

![Block diagram: the input goes through err, a circle with a plus and a minus sign, rate, a triangle with the param gain, and int, a box with an integral sign, to the output. A feedback wire leads from the output of int back to the minus sign of err.](../../../assets/lowpass1.svg)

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
    input a from="err.out"
    input b param=gain
}
```

The project [bench-lib](https://github.com/nodeflight/nodeflight-tools/blob/main/tests/fixtures/examples/bench-lib/system.nfgraph) uses the filter under the name `lp`, at 1000 Hz. `nfbuild` compiles the project to a [netlist](https://github.com/nodeflight/nodeflight-tools/blob/main/tests/fixtures/examples/bench-lib/build/bench_lib.nfnet). This part is the filter:

```text
#@ origin nf-wave/lowpass1.nfgraph block=err instance=lp
#@ feedback neg lp/int.out
#@ rate pos gen/add.out slow 100 fast 1000
mod lp/err sub_f fast gen/add.out lp/int.out
#@ origin nf-wave/lowpass1.nfgraph block=rate instance=lp
mod lp/rate mul_f fast lp/err.out @lp/gain
#@ origin nf-wave/lowpass1.nfgraph block=int instance=lp
mod lp/int int_f fast lp/rate.out
```

Each `mod` line creates one block on the device. The lines are in the order in which the blocks run. `@lp/gain` is the param, which you can change while the filter runs.

The lines that start with `#@` are notes of the compiler. They name the block in the graph that a line comes from, the wire that takes the delay of the feedback, and a wire between schedules of different rates. The [graph format](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nfgraph.md#compiled-lines) defines them.

## Quantities

A wire carries a physical quantity, such as an angle or an angle per time. The descriptions of the modules give the quantity of each input and output, and the compiler works out the quantities of the wires. It rejects a wire between two quantities that do not agree.

A module can take any quantity and state how the result follows from it. `int_f` integrates over time: from an input `x`, it gives `x*time`. In the filter above, the input has the quantity `x` and the gain `1/time`. The product is `x/time`, and its integral is `x` again, which `err` can compare with the input.

Angular velocities are in rad/s in every file and on the device. A module or a param can choose Hz or rpm as the [unit](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/descriptions.md#units-of-angular-velocities) in which the tools show and read its values. The cut-off frequency of a filter, for example, is in Hz in the editor.

Quantities exist in the host tools only. The [module description format](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/module_description_format.md#quantities) defines them.

## Edit as text

Any text editor works. The [extension for VS Code](https://github.com/nodeflight/nodeflight-vscode/blob/main/README.md) adds highlighting, build tasks, and the errors, hints and completion of the language server [`nflsp`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nflsp.md). Its command **Open in NodeFlight GUI** shows the block at the cursor in the graphical editor, from a graph or from a compiled netlist. Other editors with a client for the Language Server Protocol can use `nflsp` directly.

The graphical editor changes the same files. When another program changes a file, the [editor](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md) notices.

## Check and compile

[`nfutil check`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfutil.md#check) reports the errors, warnings and infos of a project, and writes nothing. [`nfbuild`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfbuild.md) applies the same checks and writes the netlists:

```sh
nfutil check bench.nfproj
nfbuild bench.nfproj --out build
```

The same input gives the same bytes, also from **Build** in the graphical editor. `nfutil` also formats files, prints the difference in meaning of two versions, and draws a graph as SVG.

## Scenarios

A [scenario](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nfscen.md) describes a test in simulated time: the inputs of a graph, the signals to record, and limits on them. `nfutil check` checks a scenario file. The scenario can test one graph by itself, without the rest of the project. It can also [pause a schedule](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nfscen.md#pauses), as when a receiver drops out. The example [loop-sim](https://github.com/nodeflight/nodeflight-tools/blob/main/tests/fixtures/examples/loop-sim/scenarios/loop.nfscen) tests a control loop.

[`nfsim`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfsim.md) runs scenarios. It builds the test bench around the graph, records the signals, checks them against the limits, and writes a report as text and JSON. For a number, the limits cover the range, the settling and the overshoot. For a bool, such as a switch, they cover the value and the times of its changes. The exit code tells a CI job whether every check passed.

`nfsim` needs Linux, the native firmware built from `nodeflight-fw`, and the catalog of that same build. There are no downloads of either program.

A netlist that is written for the simulation runs in simulated time without a scenario. See [Simulation](/internals/firmware/#simulation).

## Format specifications

- [File formats](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/README.md): index of every format, also of those that the firmware defines
- [Common rules](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/common.md): names, paths, numbers, and the canonical form that `nfutil fmt` writes
- [Netlist](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/configuration.md)
- [Record format](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/record_format.md): samples of signals, `.nfrec`
