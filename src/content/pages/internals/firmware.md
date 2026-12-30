---
title: Firmware
description: How the NodeFlight firmware loads and runs a netlist, how modules are described, how to build and test it, the simulation and the control protocol.
lead: The firmware is C on FreeRTOS, for STM32, nRF52840 and RP2350 microcontrollers and as a native program.
order: 2
summary: How the firmware loads and runs blocks, its module descriptions, the simulation and the control protocol.
---

## Firmware structure

The firmware contains no application. At start, it reads a netlist and creates everything that the netlist names.

| Part | Role |
| - | - |
| Peripheral | Access to I/O, such as a UART, an SPI bus or a timer |
| Resource | A pin or a DMA stream, claimed by one interface at a time |
| Interface | A peripheral with its pins, created from a `per` line |
| Module | A block type, instantiated by a `mod` line |
| Schedule | A FreeRTOS task that runs its modules in order, created by a `sch` line |
| Link | A pointer from a module input to a module output |

Loading stops at the first line that the firmware rejects, and the log names the line and the reason. The stages that have started before keep running. The same holds for a netlist that needs more memory than the chip has left: the log then gives the size that did not fit and the memory left. When an earlier stage has started the control protocol or USB, you can write a smaller netlist over them, which loads at the next start. See [Errors](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/configuration.md#errors).

[Module structure](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/module_structure.md) covers the declarations and how the parts interact. [Configuration](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/configuration.md) defines the netlist and the boot sequence.

## Descriptions beside the code

Each module has a description file next to its C file, with its arguments, outputs, quantities and documentation. The build generates the C declarations and the module reference from it. The same file goes into the catalog, where the compiler and the language server read it. This is the description of `sub_f`, from [arithmetic.nfmod](https://github.com/nodeflight/nodeflight-fw/blob/main/src/fundamentals/math/arithmetic.nfmod):

```kdl
module sub_f {
    doc "Subtracts one float link from another on each run of a schedule."
    symbol difference
    arg schedule kind=scheduler dir=in {
        doc "Schedule that runs the subtraction."
    }
    arg pos kind=link type=float quantity="x" {
        doc "Minuend."
    }
    arg neg kind=link type=float quantity="x" {
        doc "Subtrahend."
    }
    output out type=float quantity="x" {
        doc "pos - neg, from the last run; 0 before the first."
    }
}
```

The last argument of a module can be a [list](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/descriptions.md#lists-of-inputs) of inputs, as in `add_f`, which adds any number of signals.

`symbol` names the shape that a diagram shows for the module. The shapes are in a [symbol file](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/symbol_format.md) beside the description, and are not part of the firmware on the chip.

Peripheral drivers and chip families have descriptions too. See the [module description format](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/module_description_format.md).

## Chips

| Chip | Status |
| - | - |
| STM32F722 | Supported, the primary development platform |
| STM32F746 | Partial support |
| nRF52840 | Partial support |
| STM32F745 | Partial support. The motor outputs are tested without propellers only |
| STM32F765, F405, F411, F446 | Builds, not run on hardware |
| RP2350A, RP2354B | Builds, not run on hardware |

On the nRF52840, control loops, servo output, digital inputs and outputs, the log and the disk over USB work. One of its two serial ports can receive. The module for CRSF receivers runs on it, tested with generated frames and not with a receiver. An SD card has been read and written on the nRF52840-DK, but the deployment for that board does not use one. Motion sensors are not tested there. F.Port receivers and DShot do not work there yet.

The RP2350A is the chip of the Raspberry Pi Pico 2. The firmware has a deployment for that board, with a [board test](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/pico2.md#board-test) that has not been run yet.

The [firmware documentation](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/index.md) has the current list.

## Filters

A filter passes a part of the frequencies of a signal and removes the rest.

| Modules | Use |
| - | - |
| `lowpass`, `lowpass2` | Remove the noise of a sensor. The second one removes more, with more delay |
| `highpass` | Remove the offset or the drift of a sensor |
| `notch` | Remove a vibration at a known frequency, such as that of a motor |
| `bandpass` | Take one tone out of a signal |

Each filter has a module for a fixed frequency, such as `notch_f`. For a frequency that moves, two modules share the work: `notch_coef_f` computes the coefficients, and `notch_apply_f` filters a signal with them. One set of coefficients can serve several signals. It goes over one wire, as a vector of numbers.

[Filters](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/filters.md) has the limits of the frequencies, the execution times and the math.

## Arming

A module can hold back an output that can hurt, such as a motor, until it gets a permit. A permit expires 200 ms after its issue, so the output also stops when the module that issues it stops. The DShot modules need such a permit.

The module `arming_gate` makes a permit from two switches and two criteria. True is good for each input:

| Input | Meaning |
| - | - |
| `pre_arm` | Switch that prepares the arming. It has to be off, then on |
| `arm` | Switch that arms when it turns on after `pre_arm`, and disarms when it is off |
| `arm_criteria` | Arming is allowed, such as with a low throttle. It counts only at the moment when `arm` turns on |
| `run_criteria` | The system is healthy, such as a receiver without failsafe. When it is false, the gate disarms and stays disarmed |

After a disarm, a refused arming, or 200 ms without a run of its schedule, the gate needs the whole sequence again. A configuration with the earlier input `prohibit` does not load and has to be adapted.

A permit acts only while the schedule of the motor output runs. When that schedule stops, the firmware sends no more frames, and the motor runs on until the failsafe of the ESC stops it. The firmware cannot check whether an ESC has one, so a device needs [ESCs with this failsafe](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/modules/receivers_outputs.md#failsafe-of-the-esc).

A criterion from another schedule keeps its last value when that schedule stops. A [heartbeat](#heartbeats) lets the gate notice the stop.

Arming has passed unit tests and a trial on one board without an ESC or a motor. The trial covered the switch sequence of `arming_gate`, and the stop after a disarm and after the schedule of the gate stops. In tests with motors without propellers, on a [Kakute F7 HDV](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/kakute-f7-hdv.md#tested-on-the-board), the motors started with a permit and stopped when it ended. All these trials ran before the gate got the inputs `arm_criteria` and `run_criteria`. Arming is no guarantee of safety. The section [Arming](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/system/arming.md) describes the modules and the sequence of the switches.

The host tools know permits as a [type of their own](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/descriptions.md#type-arming). They reject a wire from another type to an arming input and name the module that belongs between them. They warn about modules that issue permits without the sequence, such as `arming_always`.

## Heartbeats

When a schedule stops, the outputs of its modules keep their last values, and the modules of other schedules keep reading them. A heartbeat shows that a schedule still runs:

- `heartbeat_source` issues a heartbeat on each run of the monitored schedule.
- `heartbeat_source_gated` does the same, but only on runs in which its input `healthy` is true.
- `heartbeat_monitor` runs in the schedule that reads the values. Its output `healthy` is true while the heartbeat is younger than `max_age`.

The output of the monitor can go to `run_criteria` of `arming_gate`, or select a fallback value. The two schedules can be in different stages.

A heartbeat shows that its source ran, and not that the values of the schedule are right. The monitor needs a schedule that does not depend on the monitored one. If both stop, its output keeps its last value too.

The compiler shows where a schedule reads another one without a monitor, and warns about a monitor that stops together with its source. Neither blocks the build: a project decides itself which values need a monitor. [Heartbeats](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nfgraph.md#heartbeats) describes these checks.

The heartbeat modules have passed unit tests and a trial on one board without an ESC or a motor. They replace the module `sch_monitor`: a configuration that uses it does not load and has to be adapted. [Heartbeat of a schedule](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/modules/arming.md#heartbeat-of-a-schedule) has an example and the limits.

## Build and test the firmware

The build runs on Linux on x86_64, and uses the Lead Build System and ninja. `configure.sh` downloads the Arm toolchain. [Compilation and installation](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/install.md) lists the required programs, the targets, the deployments and the unit tests.

The native target builds the firmware as a Linux program. It needs no board, and writes its log to the standard output.

## Simulation

A [simulation](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/simulation.md) runs a netlist on the native target, in simulated time. The modules, schedules and links are those of the firmware. In the netlist, simulated schedules, inputs and outputs take the place of the hardware. The inputs come from recorded or generated files, and the outputs go to files. The same inputs give identical output files.

[`nfutil record`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfutil.md#record) converts these files from and to CSV, and also the recordings of a device.

## Control protocol

The host talks to a device over the NodeFlight Control Protocol, NFCP. The protocol covers file transfer, params, the log and streams of values. The [NFCP specification](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/nfcp-specification.md) defines its frames and commands, and is enough to write a client.

## Reference

- [Configuration](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/configuration.md): netlist, stages, recorders, errors of the loader and boot sequence
- [Catalog](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/catalog.md): the descriptions that a firmware build gives to the host tools
- [Hardware descriptions](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/hardware_descriptions.md): chips with their pins, peripherals and memory
- [Device identity and load status](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/identity.md): how a device reports what it runs
- [Index of the firmware documentation](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/index.md)
