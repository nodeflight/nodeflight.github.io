---
title: Update the firmware
description: Update the NodeFlight firmware of an STM32 board over USB with nfdevice update, go back to a backup, and recover from an interrupted update.
lead: Replace the firmware of a board with an STM32 chip over its USB port, without a debug probe.
order: 1
summary: Update over USB, go back to a backup, and recover from an interrupted update.
---

[`nfdevice update`](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfdevice.md#update) starts the boot loader that is built into the chip, saves the old firmware to a file, writes the new one and compares it. The project on the SD card stays.

## What has been tested

- **Tested on three boards:** NUCLEO-F746ZG, NUCLEO-F722ZE and [Holybro Kakute F7 HDV](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/kakute-f7-hdv.md#tested-on-the-board), from a computer with Linux.
- **Interrupted updates tested on the two NUCLEO boards:** a USB cable pulled during the write, and a loss of power while the new firmware was incomplete. Both boards completed the update afterwards.
- **Not tried on any other board or chip.** This includes the STM32F405, F411, F446 and F765, for which the firmware builds.
- **Not tested:** a loss of power in the middle of the erase of a flash sector, and the first installation over USB on a board that has another firmware.
- **Only for STM32.** The command does not update the nRF52840 or the RP2350.

Do not update a board over USB if you cannot reach its boot pin or boot button, or connect a debug probe. After an interrupted update, you can need one of them.

## Update the firmware and the host tools together

The control protocol changed on 1 January 2027. Firmware and host tools from before and after this change do not understand each other. If your board has an older firmware:

1. Keep your present `nfdevice`, and use it for the [update](#update). Wait for the line `flash: verified`: the new firmware is then on the board, and compared.
2. The command then ends with an error, `No answer over NFCP within 20 s after start`, because it does not understand the new firmware. Ignore the error and its advice about the cable and the boot button. Do not restore the old firmware.
3. Build the newest host tools, and check the board with `nfdevice --port <port> info`.
4. [Compile the project again](#compile-the-project-again) and deploy it. Until then, the device can stop at a line of the old project.

This way has been tried on the NUCLEO-F746ZG and the Holybro Kakute F7 HDV. If you have only the newest `nfdevice`, start the boot loader [by hand](#after-an-interrupted-update) and use the option `--dfu` in place of `--port <port>`. For an older firmware, this has not been tried.

## Before the first update

- **NodeFlight runs on the board.** Install it once over ST-LINK, see [Flash the board](/use/#flash-the-board). Firmware from before the update command does not know the request for the boot loader, and `nfdevice` says `Not supported by device` or `Unknown request`. Install a newer one over ST-LINK too.
- **The USB port of the chip is connected** to the computer. On the two NUCLEO boards, it is the second USB connector, not the one of the ST-LINK.
- **You have access to the boot loader.** It is a USB device of its own. On Linux, create the file `/etc/udev/rules.d/70-stm32-dfu.rules` with this line:

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="0483", ATTR{idProduct}=="df11", TAG+="uaccess"
```

Then load the rule:

```sh
sudo udevadm control --reload
```

## Update

Disconnect every other device that is in an STM32 boot loader. In a checkout of `nodeflight-fw`, get the new version and build it for your board:

```sh
git pull
git submodule update --init
./configure.sh
ninja out/nucleo-f722ze/flash.hex out/nucleo-f722ze/catalog/catalog.nfcat
```

Stop every program that uses the port, such as `nfdevice log`, and start the update. `<port>` is the serial port of the device:

```sh
nfdevice --port <port> update out/nucleo-f722ze
```

Keep the USB cable connected and the power on until the command ends. It ends with `updated:` and the build ID of the new firmware.

The command compares the board and the chip with the firmware before it writes anything, and refuses a wrong one. It also refuses a firmware that could not start with the configuration in the flash of the board. That configuration, the disk `/int`, stays as it is. The option `--int` replaces it with the one of the new firmware.

## Compile the project again

The project on the card was compiled for the old firmware. The update warns when it does not load with the new one. To deploy again, import the new catalog and compile the project, as in [Compile the project](/use/#compile-the-project). Build the host tools of the same date first: older ones can reject the catalog of a newer firmware.

The firmware has no release yet, and a module can change its meaning. One such change is in `der_f`, on 28 December 2026: its value `cutoff` is now in rad/s and not in Hz. A project from before that date still compiles, with a cut-off frequency that is 6.28 times too low. Multiply the value in the file by 6.2832. See [Derivative](https://github.com/nodeflight/nodeflight-fw/blob/main/docs/modules/calculation.md#derivatives).

## Go back to the old firmware

Every update first writes the whole flash of the board to a file, unless you give the option `--no-backup`. Its name ends with `.nfbackup`, and the command prints its path. To write it back:

```sh
nfdevice --port <port> update --restore <backup>
```

With `--no-backup`, there is no way back to the old firmware, unless you have a build of it or an older backup. See [Backup](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfdevice.md#backup).

## After an interrupted update

The start of the firmware is erased first and written last. After an interrupted write, no firmware starts, so the board never runs half of one. The boot loader cannot be erased, and the backup is on your computer, unless you left it out.

When the command ends with an error, its lines `device:` say what the board has, and give the commands to go on.

| What happened | What to do |
| - | - |
| The USB cable was pulled, and the board kept its power | Connect the cable. Run the command that `nfdevice` printed |
| The board lost its power | Start the boot loader with the boot pin or button, as below. Then run the command that `nfdevice` printed |
| `nfdevice` was stopped, and printed nothing | Repeat the update with the option `--dfu` in place of `--port <port>`. After an update with `--int`, add `--int --target <target>`, such as `stm32f722xe` |

To start the boot loader by hand, hold the boot button while the board gets its power. The two NUCLEO boards have no such button: connect the pins 5 and 7 of CN11 with a jumper and press the reset button. The boards come without the pin header CN11. Remove the jumper after the update, otherwise the boot loader starts again at the next reset.

[After a failure](https://github.com/nodeflight/nodeflight-tools/blob/main/docs/nfdevice.md#after-a-failure) lists every state of the board with its way back. If nothing helps, install the firmware over ST-LINK.
