---
title: Host tools
description: The Rust workspace of the NodeFlight host tools, with its programs and crates, the edit commands and queries for scripts, and the server for AI clients.
lead: The programs on the computer are one Rust workspace. They share the crates that parse, compile and edit projects.
order: 3
summary: The programs and crates, the interface for scripts, and access for AI clients.
---

## The workspace

The repository `nodeflight-tools` holds every host program. The [README](https://github.com/nodeflight/nodeflight-tools/blob/main/README.md) has the build steps, the checks and the state of each crate. The block diagram widget of the graphical editor is a repository of its own, [egui_flowgraph](https://github.com/nodeflight/egui_flowgraph).

## Programs

| Program | Use |
| - | - |
| [`nfbuild`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfbuild.md) | Compile a project |
| [`nfutil`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfutil.md) | Create projects, check, format, compare, edit and draw project files, and convert recordings |
| [`nfdevice`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfdevice.md) | Deploy to a device, read its log and files, tune params |
| [`nfgui`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md) | Edit graphs in a window, compile and simulate the project, deploy it, and show what a device does |
| [`nfsim`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfsim.md) | Run scenarios in simulated time and check the results |
| [`nflsp`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nflsp.md) | Serve text editors |
| [`nfmcp`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfmcp.md) | Serve AI clients |

[State of the parts](/internals/#state-of-the-parts) shows which programs are available.

## Crates

| Crate | Content |
| - | - |
| `nf-kdl` | Parser and printer for the KDL subset of the project files |
| `nf-core` | Netlists, catalogs, project models and the compiler |
| `nf-app` | An open project: edit commands, undo history, queries, access of AI clients |
| `nf-layout` | Geometry and drawings of the diagrams |
| `nf-diagram` | Diagrams in the window of the graphical editor |
| `nf-watch` | Notice of files that change on disk |
| `nf-mcp` | Tools that `nfmcp` offers |
| `nf-record` | Reader and writer of recordings |
| `nf-sim` | Runs a compiled project with the native firmware |
| `nf-trace` | Samples of signals for a plot |
| `nf-dfu` | Client of the USB boot loader in STM32 chips |
| [`nf-device`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nf-device.md) | Work with a device for `nfdevice` and `nfgui`: state, deployment, firmware update, comparison with a project |
| [`nfcp`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfcp.md) | Client of the NodeFlight Control Protocol |

## Edit commands and queries

Scripts, the graphical editor and AI clients change a project through the same commands. A batch of [edit commands](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/commands.md) is JSON, and applies as a whole or not at all. [Queries](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/queries.md) describe a project as JSON, with the same names.

```sh
nfutil query bench.nfproj graph
nfutil edit --dry-run bench.nfproj commands.json
```

`query` prints the top graph with what the compiler computes for it. `edit` applies the commands of a file, and with `--dry-run` prints the changes and writes nothing.

## AI clients

[`nfmcp`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfmcp.md) is a server for the Model Context Protocol. A client can read one project, edit it, undo its edits and check the build. It cannot deploy to a device.

The graphical editor has the same tools for the project that is open in it, see [AI client](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md#ai-client). The client then works on the diagram that you see, with its unsaved changes. Each edit of the client is a step that you can undo, and only you can save. With [tools for the window](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfmcp.md#tools-for-the-window), the client also sees which graphs and panels are open and what you have selected, and can open a graph, select items and open or close a panel. It can also take a [picture of the window](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md#picture-for-a-client), with everything that the window shows at that moment, such as an open dialog or a text that you have not entered yet. What the window shows of a connected device is covered.

A client reads the connected device only after you turn on a [switch of its own](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md#device-for-a-client): its state, the values of its params, its log and live values. It cannot deploy, restart or change the device.

Some modules have a warning, such as one that lets motors start without an arming sequence. An edit of a client that adds such a block changes nothing until you agree. The editor [asks you](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfgui.md#question-of-a-client) and shows the warning and each command of the edit. `nfmcp` refuses such an edit.

The access is off until you turn it on in the editor, and ends when the project closes. The server of the editor does not start on Windows. No real AI client has been connected to it yet.

**A client reads every input file of the project**, and what it reads goes to the service behind the client, also a picture of the window. No setting hides a single file. To keep a file from the service, give no client access to the project.

Two settings limit what a client changes, and the lower one applies: the access that you choose, with the option `--access` of `nfmcp` or in the editor, and the [`ai` node](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/formats/nfproj.md#ai-access) of the project file, with the level `read` or `edit` for each file. Without the `ai` node, a client can change nothing.

The `ai` node can also lock a file to the content that you accepted. `nfbuild` fails when the file differs from it. After a change that you have looked at, [`nfutil lock`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfutil.md#lock) updates the lock. `nfmcp` has no such command.

## Terminology

The [terminology](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/terminology.md) defines the words of the host tools, such as project, graph, stage and param, and names their counterparts in a netlist.
