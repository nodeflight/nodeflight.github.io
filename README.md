# nodeflight.github.io

Website of [NodeFlight](https://github.com/nodeflight), a static site built with [Astro](https://astro.build). `.github/workflows/pages.yml` builds every pushed branch, and publishes `main`.

## Preview and build

Requires Node.js 22.23.4 or later.

```sh
npm ci
npm run dev       # preview with live reload, at http://localhost:4321
npm run build     # checks types and content, writes dist/
npm run preview   # serves dist/
```

## Edit

| Change | File |
| - | - |
| Text of a page | See [Pages](#pages) |
| Card of a page on the front page | `card`, `components` and `illustration` in the file of the page |
| State, purpose and documentation link of a component | `src/data/status.yaml` |
| Repositories and licences | `src/data/repositories.yaml` |
| Boxes and wires of the overview diagram | `src/lib/overview.ts` |
| Main menu | `src/components/Header.astro` |
| Redirects of old addresses | `astro.config.mjs` |
| Colours of both themes | `src/styles/global.css` |

The cards, the status table and the overview diagram read `status.yaml`. Only components on `main` of their repository count as available. `src/content.config.ts` defines the fields, and the build fails on an unknown state or field.

## Pages

| Address | Text |
| - | - |
| `/` | `src/content/pages/home.md` |
| `/use/` | `src/content/pages/use.md` |
| `/use/<page>/` | `src/content/pages/use/<page>.md` |
| `/build/` | `src/content/pages/build.md` |
| `/internals/` | `src/content/pages/internals.md`, and the sections after it in `src/pages/internals/index.astro` |
| `/internals/<page>/` | `src/content/pages/internals/<page>.md` |

A new file in `src/content/pages/use/` or `src/content/pages/internals/` becomes a page of its own. Its `order` sets the place in the submenu, and its `summary` is the text in the list of `/internals/`.

## Replace the hero image

1. Replace `src/assets/editor-hero-light.png` and `src/assets/editor-hero-dark.png`, one for each theme, with the same view. The build creates the smaller sizes. Images of 2880 × 1800 pixels match the current frame.
2. Update `alt` and `caption` under `hero` in `src/content/pages/home.md`.

On a phone, the front page shows a crop of the image. `.window img` in `src/pages/index.astro` sets it.

## Refresh the images of the editor guide

`tools/guide-images.py` performs the steps of `src/content/pages/build.md` in `nfgui`, on a headless X server of its own, and writes the images of both themes. It compares the saved project with the result that the guide promises, and its build with the one of `nfbuild`, and replaces no image when they differ. A run takes about two and a half minutes.

Requires Python 3.9 or later, Xvfb, xdotool, ImageMagick, and `nfgui`, `nfutil` and `nfbuild` built from a checkout of [nodeflight-tools](https://github.com/nodeflight/nodeflight-tools), here in `$tools`:

```sh
tools/guide-images.py $tools/target/release/nfgui $tools/target/release/nfutil \
    $tools/tests/fixtures/examples src/assets/guide
```

When the editor changes, adapt the positions in `perform` of the script, and the text of the guide with them.
