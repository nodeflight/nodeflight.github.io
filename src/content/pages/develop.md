---
title: Firmware and tools
description: Where the NodeFlight firmware and host tools live, how the firmware is structured, and which documents to read first.
lead: The firmware is C on FreeRTOS, for STM32 microcontrollers and as a native program. The host tools are Rust.
illustration: chip
order: 3
card:
  title: Read the firmware
  text: See how the firmware loads and runs blocks, and how the host tools are built.
components: [firmware, simulation]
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

[Module structure](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/module_structure.md) covers the declarations and how the parts interact. [Configuration](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/configuration.md) defines the netlist and the boot sequence.

## Descriptions beside the code

Each module has a description file next to its C file, with its arguments, outputs, quantities and documentation. The build generates the C declarations and the module reference from it. The same file goes into the catalog, where the compiler and the language server read it. This is the description of `sub_f`, from [arithmetic.nfmod](https://github.com/nodeflight/nodeflight-fw/blob/main/src/module/math/arithmetic.nfmod):

```kdl
module sub_f {
    doc "Subtracts one float link from another on each run of a schedule."
    arg schedule kind=scheduler dir=in {
        doc "Schedule that runs the subtraction."
    }
    arg in_1 kind=link type=float quantity="x" {
        doc "Minuend."
    }
    arg in_2 kind=link type=float quantity="x" {
        doc "Subtrahend."
    }
    output out type=float quantity="x" {
        doc "in_1 - in_2, from the last run; 0 before the first."
    }
}
```

Peripheral drivers and chip families have descriptions too. See the [module description format](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/module_description_format.md).

## Build and test the firmware

The build uses the Lead Build System and ninja. `configure.sh` downloads the Arm toolchain. [Compilation and installation](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/install.md) lists the required programs, the targets, the deployments and the unit tests.

The native target builds the firmware as a Linux program. It needs no board. The [simulation](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/simulation.md) runs on it, and the same inputs give identical output files.

## Host tools

`nodeflight-tools` is a Rust workspace. The programs share the crates that parse, compile and edit projects. Start with the [README](https://github.com/nodeflight/nodeflight-tools/blob/main/README.md), then:

- [File formats](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/README.md): projects, graphs, hardware files, variables and manifests
- [Terminology](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/terminology.md): the words used across the repositories
- [Edit commands](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/commands.md) and [queries](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/queries.md): the interface for scripts and AI clients

The host talks to a device over the NodeFlight Control Protocol. The [NFCP specification](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/nfcp-specification.md) defines its frames and commands.

## Problems and suggestions

Report problems and suggestions in the issue tracker of the repository. Changes are accepted at the maintainer's discretion.

Issue trackers: [nodeflight-fw](https://github.com/nodeflight/nodeflight-fw/issues), [nodeflight-tools](https://github.com/nodeflight/nodeflight-tools/issues), [nodeflight-vscode](https://github.com/nodeflight/nodeflight-vscode/issues).
