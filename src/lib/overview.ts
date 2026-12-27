export type Point = [x: number, y: number];

interface Area {
  x: number;
  y: number;
  w: number;
  h: number;
}

type Box = Area &
  (
    | { kind: "component"; id: string }
    | { kind: "files" | "device"; title: string; lines: string[] }
  );

interface Wire {
  points: Point[];
  end: "arrow" | "junction";
  /** Ids of the components that the wire connects. The wire is dashed until all are available. */
  parts: string[];
}

interface Layout {
  name: "wide" | "narrow";
  width: number;
  height: number;
  boxes: Box[];
  wires: Wire[];
  labels: { x: number; y: number; text: string }[];
}

const component = (id: string, x: number, y: number, w: number, h: number): Box => ({
  kind: "component",
  id,
  x,
  y,
  w,
  h,
});

const wire = (parts: string[], ...points: Point[]): Wire => ({ points, end: "arrow", parts });
const branch = (parts: string[], ...points: Point[]): Wire => ({ points, end: "junction", parts });

const wide: Layout = {
  name: "wide",
  width: 1160,
  height: 632,
  boxes: [
    component("vscode", 0, 10, 180, 62),
    component("flowgraph", 440, 10, 180, 62),
    component("nflsp", 0, 118, 180, 62),
    component("nfutil", 220, 118, 180, 62),
    component("nfgui", 440, 118, 180, 62),
    component("nfmcp", 660, 118, 180, 62),
    {
      kind: "files",
      title: "Project",
      lines: [".nfproj .nfgraph", ".nfhw .nfvars", "libraries, catalog"],
      x: 0,
      y: 264,
      w: 180,
      h: 112,
    },
    component("nfbuild", 220, 289, 180, 62),
    {
      kind: "files",
      title: "Netlists, manifest",
      lines: [".nfnet main.nfman"],
      x: 440,
      y: 289,
      w: 180,
      h: 62,
    },
    component("nfdevice", 660, 289, 180, 62),
    {
      kind: "device",
      title: "Device",
      lines: ["microcontroller", "SD card"],
      x: 990,
      y: 264,
      w: 170,
      h: 112,
    },
    component("catalog", 0, 452, 180, 62),
    component("firmware", 220, 452, 400, 62),
    {
      kind: "files",
      title: "Firmware image",
      lines: ["with boot.nfnet"],
      x: 660,
      y: 452,
      w: 180,
      h: 62,
    },
    component("simulation", 220, 568, 180, 62),
    component("nfsim", 440, 568, 180, 62),
  ],
  wires: [
    wire(["vscode", "nflsp"], [90, 72], [90, 117]),
    wire(["flowgraph", "nfgui"], [530, 72], [530, 107]),
    branch(["nfutil"], [310, 180], [310, 220]),
    branch(["nfgui"], [530, 180], [530, 220]),
    branch(["nfutil", "nfmcp"], [750, 180], [750, 220], [90, 220]),
    wire(["nflsp"], [90, 180], [90, 263]),
    wire(["nfbuild"], [180, 320], [219, 320]),
    wire(["nfbuild"], [400, 320], [439, 320]),
    wire(["nfdevice"], [620, 320], [659, 320]),
    wire(["nfdevice"], [840, 306], [989, 306]),
    wire(["nfdevice"], [990, 336], [841, 336]),
    wire(["firmware", "catalog"], [220, 483], [181, 483]),
    wire(["catalog"], [90, 452], [90, 377]),
    wire(["firmware"], [620, 483], [659, 483]),
    wire(["firmware"], [840, 483], [1075, 483], [1075, 377]),
    wire(["firmware", "simulation"], [310, 514], [310, 567]),
    wire(["nfsim", "simulation"], [440, 599], [401, 599]),
  ],
  labels: [
    { x: 914, y: 297, text: "netlists, params" },
    { x: 916, y: 355, text: "log, recordings" },
    { x: 950, y: 474, text: "flash over debug probe" },
  ],
};

const narrow: Layout = {
  name: "narrow",
  width: 340,
  height: 1184,
  boxes: [
    component("vscode", 0, 10, 152, 58),
    component("flowgraph", 188, 10, 152, 58),
    component("nflsp", 0, 106, 152, 58),
    component("nfgui", 188, 106, 152, 58),
    component("nfutil", 0, 188, 152, 58),
    component("nfmcp", 188, 188, 152, 58),
    {
      kind: "files",
      title: "Project",
      lines: [".nfproj .nfgraph .nfhw .nfvars", "libraries, catalog"],
      x: 30,
      y: 288,
      w: 280,
      h: 84,
    },
    component("nfbuild", 30, 410, 280, 58),
    {
      kind: "files",
      title: "Netlists, manifest",
      lines: [".nfnet main.nfman"],
      x: 30,
      y: 506,
      w: 280,
      h: 58,
    },
    component("nfdevice", 30, 602, 280, 58),
    {
      kind: "device",
      title: "Device",
      lines: ["microcontroller", "SD card"],
      x: 30,
      y: 716,
      w: 280,
      h: 88,
    },
    {
      kind: "files",
      title: "Firmware image",
      lines: ["with boot.nfnet"],
      x: 30,
      y: 846,
      w: 280,
      h: 58,
    },
    component("firmware", 30, 942, 280, 58),
    component("simulation", 0, 1036, 152, 58),
    component("catalog", 172, 1036, 138, 58),
    component("nfsim", 0, 1124, 152, 58),
  ],
  wires: [
    wire(["vscode", "nflsp"], [76, 68], [76, 105]),
    wire(["flowgraph", "nfgui"], [264, 68], [264, 95]),
    branch(["nfgui"], [188, 135], [170, 135]),
    branch(["nfutil"], [152, 217], [170, 217]),
    branch(["nfmcp"], [188, 217], [170, 217]),
    wire(["nflsp"], [152, 135], [170, 135], [170, 287]),
    wire(["nfbuild"], [170, 372], [170, 409]),
    wire(["nfbuild"], [170, 468], [170, 505]),
    wire(["nfdevice"], [170, 564], [170, 601]),
    wire(["nfdevice"], [150, 660], [150, 715]),
    wire(["nfdevice"], [190, 716], [190, 661]),
    wire(["firmware"], [170, 846], [170, 805]),
    wire(["firmware"], [170, 942], [170, 905]),
    wire(["firmware", "simulation"], [91, 1000], [91, 1035]),
    wire(["firmware", "catalog"], [241, 1000], [241, 1035]),
    wire(["catalog"], [310, 1065], [332, 1065], [332, 330], [311, 330]),
    wire(["nfsim", "simulation"], [140, 1124], [140, 1095]),
  ],
  labels: [
    { x: 92, y: 692, text: "netlists, params" },
    { x: 246, y: 692, text: "log, recordings" },
    { x: 250, y: 830, text: "flash over debug probe" },
  ],
};

export const layouts = [wide, narrow];
