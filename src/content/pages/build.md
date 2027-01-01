---
title: Build a control system
description: Learn the graphical editor of NodeFlight step by step. Change a low-pass filter, add blocks, draw wires, solve a problem and save the diagram.
lead: Draw a control system as blocks and wires. These steps take you from the first start of the editor to a changed diagram that is ready for a board.
illustration: control loop
order: 2
card:
  title: Build a control system
  text: Connect sensors, math and outputs as blocks, and run the diagram on a board.
components: [nfbuild, nfgui]
---

## Concepts

**Block.** One operation: an addition, an integration, a sensor, an output.

**Wire.** Carries the output of one block to the input of another.

**Graph.** A diagram of blocks and wires. A graph can also be a block in another graph.

**Schedule.** A set of blocks that run together at one rate, such as 1000 times per second.

**Feedback.** A wire that leads back to an earlier block. It carries the value of the previous run.

**Param.** A number that you tune, such as a gain. You can change it while the system runs.

## What you make

The starting point is an example with a 1 Hz sine wave and a low-pass filter. You make the filter faster, multiply its output by a gain, and write the result to the log. The blocks `scale` and `result` are new.

<figure class="shot">
<div role="group" aria-label="Screenshot of the finished diagram" tabindex="0">

![Finished diagram. The block gen feeds the filter blocks lp_err, lp_rate and lp. The output of lp goes to filt, back to lp_err, and through the new block scale to the new block result.](../../assets/guide/diagram-light.png)
![Finished diagram. The block gen feeds the filter blocks lp_err, lp_rate and lp. The output of lp goes to filt, back to lp_err, and through the new block scale to the new block result.](../../assets/guide/diagram-dark.png)

</div>
</figure>

You need a computer, but no board until the last section. The editor, `nfgui`, is in development. It edits diagrams and compiles them. Another program writes the result to a board.

## 1. Get the editor

There are no downloads yet, so you build the editor from source. Install Git and [Rust](https://rust-lang.org/tools/install/) 1.95 or later, then run:

```sh
git clone --recurse-submodules https://github.com/nodeflight/nodeflight-tools
cd nodeflight-tools
cargo build --release -p nfgui
```

The first build takes several minutes. It creates the program `nfgui` in `target/release`.

## 2. Open the project

A new project is empty, so start from a copy of the example `bench`:

```sh
cp -r tests/fixtures/examples/bench ../bench
target/release/nfgui ../bench/bench.nfproj
```

Click the block `lp`. The window has these parts:

<figure class="shot">
<div role="group" aria-label="Screenshot of the window" tabindex="0">

![Window of the editor. Panel Project on the left, the diagram in the middle with the block lp selected, panel Problems below it, and panel Inspector on the right with the fields of lp.](../../assets/guide/window-light.png)
![Window of the editor. Panel Project on the left, the diagram in the middle with the block lp selected, panel Problems below it, and panel Inspector on the right with the fields of lp.](../../assets/guide/window-dark.png)

</div>
</figure>

- **Project**, on the left, lists the graphs of the project.
- **Catalog**, a tab behind Project, has the blocks that you can add.
- **Stages**, the third tab, divides a larger system into parts that the board loads one after the other. This example has one stage, so you can leave the tab and the field **Stage** of a block as they are.
- **Pins**, the fourth tab, lists the pins of the chip that the hardware blocks use. The steps below change no pins.
- **The graph**, in the middle, is the diagram.
- **Inspector**, on the right, shows the fields of the selected block. With nothing selected, it shows those of the graph.
- **Problems**, at the bottom, lists what the compiler finds. It checks the project after each change.
- **Variables** and **Changes**, two tabs behind Problems, list the values of all params and the changes that you have not saved.

To choose a light or a dark window, open the menu in the top left corner and select **Settings**.

## 3. Read the diagram

Move around in the graph:

- To zoom, turn the mouse wheel. The view zooms at the pointer.
- To move the view, drag with the middle mouse button, or hold `Space` and drag.
- To see everything again, click the graph and press `Home`.

A blue frame around the graph shows that the keyboard acts on it. `F6` goes to the next panel, and `F1` lists all keyboard shortcuts.

Zoom in on the filter, on the right of the graph:

<figure class="shot">
<div role="group" aria-label="Screenshot of the filter" tabindex="0">

![The filter in the graph. Solid blue bars and dots mark blocks of the schedule fast at 1000 Hz, dashed orange bars and rings those of slow at 100 Hz. A wire leads from the output of lp back to lp_err, with a badge for the value of the previous run at its end.](../../assets/guide/read-light.png)
![The filter in the graph. Solid blue bars and dots mark blocks of the schedule fast at 1000 Hz, dashed orange bars and rings those of slow at 100 Hz. A wire leads from the output of lp back to lp_err, with a badge for the value of the previous run at its end.](../../assets/guide/read-dark.png)

</div>
</figure>

- Signals go from left to right. `gen` gives the sine wave. The blocks `filt` and `sine` write values to the log.
- `lp_err`, `lp_rate` and `lp` are the filter. They subtract the output from the input, multiply the difference by a gain, and integrate the result.
- Many blocks have a symbol. The circle of `lp_err` has a plus and a minus sign at its inputs, the triangle of `lp_rate` has the gain in it, and `lp` has an integral sign. Other blocks are rectangles with their name.
- `gen` has an open port at its left. An adder takes any number of inputs, so it always shows one that is free. This is no error.
- The color shows the schedule of a block, as a bar at its top or a dot beside its symbol. The filter runs on `fast`, 1000 times per second. The sine and the log run on `slow`, 100 times per second.
- The badge z<sup>-1</sup> marks the feedback. `lp_err` reads the value that `lp` had in the previous run.
- A diamond marks a wire between two schedules.
- A text on a wire, such as `1/time`, is its physical quantity. In this example, a wire without a text carries a plain number. To see the quantity of any wire, hold the pointer over it.

## 4. Change a value

The gain of the filter is a param. A higher gain makes the filter follow its input faster.

1. Click the block `lp_rate`. The inspector shows that its input `b` takes the param `lp_gain`.
2. Click an empty place in the graph. The inspector now shows the graph, with its params.
3. Drag the left edge of the inspector to the left, so that its fields have more room.
4. Click `lp_gain` to open it.
5. In the field **Value**, replace `10.0` with `20.0` and press `Enter`.

<figure class="shot narrow">
<div>

![Params in the inspector. The param lp_gain is open, with the default 10.0, the range 0.0 to 500.0 and the value 20.0.](../../assets/guide/gain-light.png)
![Params in the inspector. The param lp_gain is open, with the default 10.0, the range 0.0 to 500.0 and the value 20.0.](../../assets/guide/gain-dark.png)

</div>
</figure>

The cut-off frequency of the filter goes from 1.6 Hz to 3.2 Hz, so more of the 1 Hz sine wave passes.

Press `Ctrl+Z` to undo the change, and `Ctrl+Shift+Z` to redo it. Every edit can be undone, so you can experiment. Keep the value `20.0`, and click `lp_gain` again to close it.

## 5. Add a block

1. Move the view so that there is an empty place below the block `filt`, and to the right of it.
2. Open the tab **Catalog** and type `mul` in the search field.
3. Drag `mul_f` to the empty place.

The two buttons beside the search field show the catalog as a list or as blocks with their symbols.

<figure class="shot">
<div role="group" aria-label="Screenshot of the drag from the catalog" tabindex="0">

![The catalog with the search text mul and one result, mul_f. A blue frame below the block filt shows where the new block goes.](../../assets/guide/catalog-light.png)
![The catalog with the search text mul and one result, mul_f. A blue frame below the block filt shows where the new block goes.](../../assets/guide/catalog-dark.png)

</div>
</figure>

The new block multiplies its two inputs. Its symbol is a circle with a multiplication sign. The block is selected, so the inspector shows its fields:

1. In the field **Name**, enter `scale`.
2. For **schedule**, choose `fast`. The block then runs at the same rate as the filter that it reads from.

<figure class="shot">
<div role="group" aria-label="Screenshot of the new block" tabindex="0">

![The block scale is selected in the graph, with a red disc as the mark of an error. In the inspector, its schedule is fast, and the inputs a and b are marked as missing.](../../assets/guide/block-light.png)
![The block scale is selected in the graph, with a red disc as the mark of an error. In the inspector, its schedule is fast, and the inputs a and b are marked as missing.](../../assets/guide/block-dark.png)

</div>
</figure>

An orange frame marks a field that still needs a value. Here, these are the two inputs. The red disc with a cross marks a block with an error.

## 6. Draw a wire

Drag from the port `out`, on the right of `lp`, to the port `a`, on the left of `scale`. A symbol does not show the names of its ports. To see a name, hold the pointer over the port.

While you drag, blue circles mark the ports that fit. A red circle marks a port where the wire causes an error, such as a wrong type or quantity. Move the wire to the port to see the reason. You can draw such a wire and solve the error later, but the project does not build until then.

<figure class="shot">
<div role="group" aria-label="Screenshot of the new wire" tabindex="0">

![A blue wire goes from the output of lp to the input a of scale. Blue circles mark a, b and the input of filt. A red circle marks the input of lp.](../../assets/guide/wire-light.png)
![A blue wire goes from the output of lp to the input a of scale. Blue circles mark a, b and the input of filt. A red circle marks the input of lp.](../../assets/guide/wire-dark.png)

</div>
</figure>

An output can feed many inputs, but an input takes one wire. The blocks `add_f`, `and_b` and `or_b` take any number of inputs: when you connect the free one, the next one appears. To remove a wire or a block, click it and press `Delete`. An input that loses its wire stays in its place. You can also connect an input without drawing: choose its source in the inspector.

## 7. Solve a problem

The status bar says `Does not build`, and the panel **Problems** has one error left: `Missing input b of scale`. The input has a red arrow with a dotted line, as the mark of a missing wire. A click on the error selects the block, also when the block is in another graph or out of view.

<figure class="shot">
<div role="group" aria-label="Screenshot of the problem" tabindex="0">

![The input b, at the bottom of the block scale, has no wire, but a red arrow with a dotted line. A red disc marks the block. The panel Problems shows the error: Missing input b of scale.](../../assets/guide/problem-light.png)
![The input b, at the bottom of the block scale, has no wire, but a red arrow with a dotted line. A red disc marks the block. The panel Problems shows the error: Missing input b of scale.](../../assets/guide/problem-dark.png)

</div>
</figure>

An input takes a wire or a param. With a param, you can tune the gain later:

1. Click an empty place in the graph, then **Add param** in the inspector.
2. In the field **Name** of the new param, enter `scale_gain`.
3. In the field **Default**, enter `2.0`.
4. Click the block `scale`. For **b**, choose `param scale_gain`.

After the second step, the editor shows the message `Scenarios not checked`. A scenario is a test of a project, and the editor cannot check the one of this example while the project has an error. Close the message, this guide does not use the scenario.

<figure class="shot narrow">
<div>

![Params in the inspector. The new param scale_gain is open, with the default 2.0 and the value 2.0.](../../assets/guide/param-light.png)
![Params in the inspector. The new param scale_gain is open, with the default 2.0 and the value 2.0.](../../assets/guide/param-dark.png)

</div>
</figure>

The error goes away. The block is now a triangle, the symbol of a gain, with the name of the param in it.

## 8. Log the result

The block `print_f` writes a value to the log of the board.

1. In the catalog, search for `print` and drag `print_f` to the right of `scale`.
2. In the field **Name**, enter `result`.
3. For **schedule**, choose `slow`.
4. In the field **every**, enter `10`. The block then logs every tenth run, which is 10 lines per second.
5. Drag a wire from the port `out`, at the tip of `scale`, to the port `in` of `result`.

<figure class="shot">
<div role="group" aria-label="Screenshot of the block result" tabindex="0">

![The block result is connected to scale. In the inspector, its schedule is slow, every is 10, and the rate transition goes from fast at 1000 Hz to slow at 100 Hz.](../../assets/guide/result-light.png)
![The block result is connected to scale. In the inspector, its schedule is slow, every is 10, and the rate transition goes from fast at 1000 Hz to slow at 100 Hz.](../../assets/guide/result-dark.png)

</div>
</figure>

The status bar shows `No problems`. The panel **Problems** still lists infos, which need no change. Two of them are about the log blocks `filt` and `result`, which read only 100 of the 1000 values per second. In such a log, a fast signal can look like a slow one. The sine wave of 1 Hz is slow enough.

Press `Ctrl+S` to save. The diagram is complete.

## Blocks for hardware and motors

The example has no motor. In a project with one, the editor shows more:

- **A question before you add a block.** Some modules have a warning, such as one that lets motors start without an arming sequence. The editor shows the warning, and adds the block only when you select **Add**. When an AI client wants to add such a block, the editor asks you as well.
- **A triangle with an exclamation mark.** It marks dangerous modules in the catalog, in the graph and in the inspector.
- **A dashed magenta wire.** It carries a permit for motors. The module `arming_gate` makes a permit from two switches and two criteria, such as a low throttle and a receiver without failsafe.
- **An error for a peripheral that is used twice.** A peripheral of the chip, such as a timer, can have one user.

These signs do not make a system safe. Arming has passed unit tests and a trial on one board without an ESC or a motor, and tests with motors without propellers. See [Arming](/internals/firmware/#arming) for how it works, and [Blocks with a warning](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md#blocks-with-a-warning) for the details in the editor.

## Run it on a board

Compile the project:

1. Click **Build**, the hammer in the button bar.
2. The editor proposes the directory `build` of the project. The example comes with the output of an earlier build in it, so choose **Replace**.

The files are the same as those of the program `nfbuild` on the command line. The example is made for the development board NUCLEO-F746ZG. To flash the board, deploy the project, read the log and tune `scale_gain` while it runs, continue with [Using NodeFlight](/use/). Those steps use the command line. The editor can deploy the project too, see [Use the editor with a board](/use/#use-the-editor-with-a-board).

Without a board, the editor can run the blocks in a [simulation](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md#simulation), on a computer with Linux. It needs the native firmware, and a project with the catalog of that same build.

## Next steps

- Start a project of your own: **New project** in the menu of the window. It needs the catalog of a firmware build for your board, which lists the blocks and the pins that the board has. [Compile the project](/use/#compile-the-project) shows how to make one. For the entries of the dialog, see [New projects](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md#new-projects).
- Draw a filter of your own: **New graph** in the panel Project adds an empty graph, which you can then use as a block from the catalog.
- Show a value in its block, such as the gain of `scale`: select the box between the name and the field in the inspector.
- Give a signal a name with **Replace by label** in the context menu of its wire. The tags of the [label](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md#labels) bring the signal to distant blocks, without long wires across the diagram.
- Select everything in a graph with `Ctrl+A`. Copy blocks with `Ctrl+C` and `Ctrl+V`, or move them with `Ctrl+X` and `Ctrl+V`, and turn a selection into a graph of its own with **Create subsystem** in the context menu.
- Share graphs between projects. A [library](https://github.com/nodeflight/nodeflight-tools/tree/main/tests/fixtures/examples/nf-wave) holds graphs, such as a filter, and a project that uses it has them in its catalog.
- Let an AI client on your computer read or edit the open project, and show you blocks in it: **AI client** in the menu of the window. This is off until you turn it on, and has not been tried with a real client yet. See [AI clients](/internals/tools/#ai-clients) for what a client gets to see.
- Work without a mouse. Most of the editor can be used by keyboard, see [Use by keyboard](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md#use-by-keyboard) for the keys and the exceptions.
- Look up every key and action in the [reference of the editor](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md).
- Read [Under the hood](/internals/) for the files of a project, the firmware and the other tools.
- Ask questions in the [issues of nodeflight-tools](https://github.com/nodeflight/nodeflight-tools/issues).
