#!/usr/bin/env python3
"""Performs the steps of the guide in nfgui and writes its images.

Follows src/content/pages/build.md, once per theme, on an X server of its own.
Fails when the saved project differs from the result that the guide promises.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# The steps use points of this window. The images have SCALE pixels per point.
WINDOW = (1200, 760)
# The picture of the whole window is smaller, so that its texts stay readable on the page.
OVERVIEW = (1000, 640)
SCALE = 2
THEMES = ("light", "dark")
PROGRAMS = ("Xvfb", "xdotool", "import", "convert")
START_TIMEOUT = 30.0
# A number of pictures and not a time, since one takes seconds on a computer with a heavy load.
SETTLE_PICTURES = 40

# A place without a block, a wire or a legend in every view below.
EMPTY = (650, 470)
FIT = (344, 18)
SEARCH = (110, 76)
FOUND = (35, 123)
LP_GAIN = (830, 362)
BUILD = (150, 18)
REPLACE = (410, 442)


class GuideError(Exception):
    """A step that cannot run, or a result that differs from the guide."""


def run(*command, env=None):
    result = subprocess.run([str(word) for word in command], env=env, capture_output=True)
    if result.returncode != 0:
        reason = result.stderr.decode(errors="replace").strip()
        raise GuideError(f"[command error]: Cannot run {command[0]}: {reason}")
    return result.stdout


class Editor:
    """nfgui with a project on a headless X server."""

    def __init__(self, program, project, directory, theme):
        self.directory = directory
        self.processes = []
        self.log = (directory / "nfgui.log").open("wb")
        self.env = {
            key: value
            for key, value in os.environ.items()
            # nfgui prefers Wayland, which would open the window on the desktop of the user.
            if key not in ("WAYLAND_DISPLAY", "WAYLAND_SOCKET", "DISPLAY")
        }
        home, state = directory / "home", directory / "state"
        home.mkdir()
        (state / "nfgui").mkdir(parents=True)
        settings = '{"egui": "(options:(theme_preference:%s))"}' % theme.capitalize()
        (state / "nfgui" / "window.ron").write_text(settings)
        self.env |= {
            "HOME": str(home),
            "XDG_STATE_HOME": str(state),
            "WINIT_X11_SCALE_FACTOR": str(SCALE),
        }
        self.program = program
        self.project = project

    def __enter__(self):
        try:
            self.open()
        except BaseException:
            self.stop()
            raise
        return self

    def __exit__(self, *_):
        self.stop()

    def open(self):
        self.env["DISPLAY"] = self.start_server()
        editor = self.start(self.program, self.project.name, cwd=self.project.parent)
        self.window = self.find_window(editor)
        # Without a window manager, no window has the keyboard.
        self.xdotool("windowfocus", "--sync", self.window)
        self.settle()

    def start(self, *command, **options):
        process = subprocess.Popen(
            [str(word) for word in command], env=self.env, stderr=self.log, **options
        )
        self.processes.append(process)
        return process

    def start_server(self):
        width, height = (SCALE * length for length in WINDOW)
        screen = f"{width}x{height}x24"
        server = self.start(
            "Xvfb", "-displayfd", 1, "-screen", 0, screen, "-nolisten", "tcp",
            # A server that resets after its last client drops an editor that connects meanwhile.
            "-noreset",
            stdout=subprocess.PIPE,
        )
        number = server.stdout.readline().decode().strip()
        if not number:
            raise GuideError("[server error]: Cannot start Xvfb")
        return f":{number}"

    def find_window(self, editor):
        end = time.monotonic() + START_TIMEOUT
        while time.monotonic() < end:
            if editor.poll() is not None:
                break
            found = subprocess.run(
                ["xdotool", "search", "--onlyvisible", "--pid", str(editor.pid)],
                env=self.env, capture_output=True,
            )
            if found.stdout.split():
                return found.stdout.split()[-1].decode()
            time.sleep(0.2)
        raise GuideError("[window error]: Missing window of nfgui")

    def stop(self):
        for process in reversed(self.processes):
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        self.log.close()

    def xdotool(self, *words):
        run("xdotool", *words, env=self.env)

    def screen(self):
        return run("import", "-silent", "-window", "root", "ppm:-", env=self.env)

    def settle(self):
        """Waits until the window has shown the same content twice, within SETTLE_PICTURES."""
        last = None
        for _ in range(SETTLE_PICTURES):
            time.sleep(0.25)
            present = self.screen()
            if present == last:
                return
            last = present
        raise GuideError("[window error]: Expected window at rest, found changes")

    def move(self, point):
        x, y = (round(SCALE * value) for value in point)
        self.xdotool("mousemove", x, y)
        time.sleep(0.1)

    def hover(self, point):
        """Moves the pointer and waits, since a press goes to what the last frame had there."""
        self.move(point)
        time.sleep(0.35)

    def click(self, point):
        self.hover(point)
        self.xdotool("click", 1)
        time.sleep(0.25)

    def press(self, start, end, button=1):
        """Drags from `start` to `end` and keeps the button down."""
        self.hover(start)
        self.xdotool("mousedown", button)
        time.sleep(0.2)
        steps = 6
        for step in range(1, steps + 1):
            self.move([a + (b - a) * step / steps for a, b in zip(start, end)])

    def drag(self, start, end, button=1):
        self.press(start, end, button)
        time.sleep(0.2)
        self.release(button)

    def release(self, button=1):
        self.xdotool("mouseup", button)
        time.sleep(0.25)

    def zoom_in(self, point, clicks):
        self.hover(point)
        self.xdotool("keydown", "ctrl")
        for _ in range(clicks):
            self.xdotool("click", 4)
            time.sleep(0.15)
        self.xdotool("keyup", "ctrl")
        time.sleep(0.25)

    def key(self, keys):
        self.xdotool("key", keys)
        time.sleep(0.25)

    def type(self, field, text):
        """Replaces the text of a field."""
        self.click(field)
        self.key("ctrl+a")
        self.xdotool("type", "--delay", 30, text)
        time.sleep(0.25)

    def fill(self, field, text):
        """Replaces the text of a field and applies it."""
        self.type(field, text)
        self.key("Return")

    def choose(self, field, item):
        self.click(field)
        self.click(item)

    def resize(self, size):
        self.xdotool("windowsize", self.window, *(SCALE * length for length in size))
        self.settle()

    def shoot(self, name, left, top, right, bottom):
        """Writes a part of the window as an image, without metadata."""
        self.settle()
        size = f"{SCALE * (right - left)}x{SCALE * (bottom - top)}"
        capture = self.directory / "capture.ppm"
        capture.write_bytes(self.screen())
        run(
            "convert", capture, "-crop", f"{size}+{SCALE * left}+{SCALE * top}", "+repage",
            "-strip", "-define", "png:exclude-chunks=date,time",
            "-define", "png:compression-level=9", self.directory / f"{name}.png",
        )


def perform(editor):
    """Performs the steps of the guide. The titles are those of the page."""
    # 2. Open the project
    editor.resize(OVERVIEW)
    # The left panel is too narrow for its four tabs at this size.
    editor.drag((242, 400), (294, 400))
    editor.click(FIT)
    editor.click((659, 234))
    editor.move((400, 440))
    editor.shoot("window", 0, 0, *OVERVIEW)
    # The later steps need the width for the diagram.
    editor.drag((294, 400), (201, 400))
    editor.resize(WINDOW)

    # 3. Read the diagram
    editor.click(EMPTY)
    editor.click(FIT)
    editor.zoom_in((830, 262), 1)
    editor.drag((600, 420), (593, 490), button=2)
    editor.move(EMPTY)
    editor.shoot("read", 242, 280, 910, 590)

    # 4. Change a value. The wider inspector has more room for its fields.
    editor.click((609, 333))
    editor.click(EMPTY)
    editor.drag((926, 400), (780, 400))
    editor.click(EMPTY)
    editor.click(LP_GAIN)
    editor.fill((1000, 558), "20.0")
    editor.move(EMPTY)
    editor.shoot("gain", 782, 256, 1200, 612)
    editor.key("ctrl+z")
    editor.key("ctrl+shift+z")
    editor.click(LP_GAIN)

    # 5. Add a block
    editor.click(FIT)
    editor.zoom_in((730, 300), 2)
    editor.drag((740, 420), (580, 420), button=2)
    editor.click((105, 48))
    editor.type(SEARCH, "mul")
    # Takes the blinking cursor out of the image.
    editor.click(EMPTY)
    editor.press(FOUND, (545, 380))
    editor.shoot("catalog", 0, 36, 640, 404)
    editor.release()
    editor.settle()
    editor.fill((1000, 114), "scale")
    editor.choose((1000, 247), (912, 298))
    editor.move(EMPTY)
    editor.shoot("block", 480, 36, 1200, 448)

    # 6. Draw a wire
    editor.press((403, 248), (529, 354))
    editor.shoot("wire", 242, 200, 780, 420)
    editor.release()

    # 7. Solve a problem
    editor.click(EMPTY)
    editor.drag((650, 400), (650, 510), button=2)
    editor.shoot("problem", 242, 320, 780, 700)
    editor.drag((650, 510), (650, 400), button=2)
    editor.click((827, 421))
    editor.fill((1000, 434), "scale_gain")
    editor.fill((1000, 506), "2.0")
    editor.move(EMPTY)
    editor.shoot("param", 782, 256, 1200, 660)
    editor.click((545, 355))
    editor.choose((1000, 383), (950, 554))
    editor.settle()

    # 8. Log the result
    editor.type(SEARCH, "print")
    editor.drag(FOUND, (700, 356))
    editor.settle()
    editor.fill((1000, 189), "result")
    editor.choose((1000, 322), (914, 397))
    editor.fill((1000, 361), "10")
    editor.drag((597, 354), (648, 354))
    editor.move(EMPTY)
    editor.shoot("result", 480, 36, 1200, 586)
    editor.click(EMPTY)
    editor.key("ctrl+s")
    editor.settle()

    # What you make
    editor.drag((780, 400), (990, 400))
    editor.click(FIT)
    editor.zoom_in((960, 280), 1)
    editor.move(EMPTY)
    editor.shoot("diagram", 242, 212, 988, 402)

    # Run it on a board
    editor.click(BUILD)
    editor.settle()
    editor.click(REPLACE)
    editor.settle()


def query(nfutil, project, subject):
    return json.loads(run(nfutil, "query", project, subject))


def describe(nfutil, project):
    """Returns the part of a project that the guide changes: blocks, params and errors."""
    blocks = {}
    for block in query(nfutil, project, "graph")["block"]:
        # The place in the drawing is free.
        del block["at"]
        blocks[block["name"]] = block
    params = {param["name"]: param["value"] for param in query(nfutil, project, "params")["param"]}
    errors = [
        diagnostic["headline"]
        for diagnostic in query(nfutil, project, "diagnostics")["diagnostic"]
        if diagnostic["severity"] == "error"
    ]
    return {"block": blocks, "param": params, "error": errors}


def promised(before):
    """Returns the description of the project after the steps of the guide."""
    added = [
        {
            "name": "scale",
            "module": "mul_f",
            "arg": {"schedule": "fast"},
            "input": {"a": {"from": "lp.out"}, "b": {"param": "scale_gain"}},
        },
        {
            "name": "result",
            "module": "print_f",
            "arg": {"every": 10, "schedule": "slow"},
            "input": {"in": {"from": "scale.out"}},
        },
    ]
    return {
        "block": before["block"] | {block["name"]: block for block in added},
        "param": before["param"] | {"lp_gain": 20.0, "scale_gain": 2.0},
        "error": [],
    }


def compare(expected, found):
    """Raises an error that names the first difference of two descriptions."""
    if expected["error"] != found["error"]:
        raise GuideError(f"[result error]: Expected no errors, found {found['error']}")
    for kind in ("block", "param"):
        for name in sorted(expected[kind].keys() | found[kind].keys()):
            want, have = (side[kind].get(name) for side in (expected, found))
            if want != have:
                raise GuideError(f"[result error]: Expected {kind} {name} {want}, found {have}")


def compare_build(nfbuild, project, directory):
    """Raises an error when the build of the editor differs from the one of nfbuild."""
    expected = directory / "expected"
    run(nfbuild, project, "--out", expected)
    want, have = (
        {path.name: path.read_bytes() for path in build.iterdir()}
        for build in (expected, project.parent / "build")
    )
    if want != have:
        raise GuideError("[result error]: Invalid build, differs from nfbuild")


def take(arguments, theme, directory):
    """Performs the guide in one theme, checks the result and returns the images."""
    # The copy hides the path of the examples, which the editor can show.
    project = directory / "bench" / "bench.nfproj"
    shutil.copytree(arguments.examples / "bench", project.parent)
    expected = promised(describe(arguments.nfutil, project))
    with Editor(arguments.nfgui, project, directory, theme) as editor:
        try:
            perform(editor)
        except GuideError:
            (directory / "failure.ppm").write_bytes(editor.screen())
            raise
    compare(expected, describe(arguments.nfutil, project))
    compare_build(arguments.nfutil.with_name("nfbuild"), project, directory)
    return sorted(directory.glob("*.png"))


def parse():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("nfgui", type=Path, help="program nfgui")
    parser.add_argument("nfutil", type=Path, help="program nfutil, checks the result")
    parser.add_argument("examples", type=Path, help="directory tests/fixtures/examples")
    parser.add_argument("out", type=Path, help="directory of the images")
    arguments = parser.parse_args()
    for name in ("nfgui", "nfutil", "examples", "out"):
        path = getattr(arguments, name).resolve()
        if not path.exists():
            parser.error(f"[argument error]: Missing {name} {path}")
        setattr(arguments, name, path)
    for program in PROGRAMS:
        if shutil.which(program) is None:
            parser.error(f"[program error]: Missing program {program}")
    return arguments


def main():
    arguments = parse()
    directory = Path(tempfile.mkdtemp(prefix="nodeflight-guide-"))
    try:
        # Both themes have to pass before an image is replaced.
        images = []
        for theme in THEMES:
            (directory / theme).mkdir()
            for image in take(arguments, theme, directory / theme):
                images.append((image, arguments.out / f"{image.stem}-{theme}.png"))
            print(f"{theme}: passed")
        for image, target in images:
            shutil.copyfile(image, target)
    except GuideError as error:
        print(f"{error}\nFiles of the run: {directory}", file=sys.stderr)
        return 1
    shutil.rmtree(directory)
    return 0


if __name__ == "__main__":
    sys.exit(main())
