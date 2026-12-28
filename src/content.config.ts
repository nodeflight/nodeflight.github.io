import { defineCollection, reference } from "astro:content";
import { file, glob } from "astro/loaders";
import { z } from "astro/zod";

const repositories = defineCollection({
  loader: file("src/data/repositories.yaml"),
  schema: z.strictObject({
    licence: z.enum(["GPL-3.0", "MIT OR Apache-2.0"]),
    summary: z.string(),
  }),
});

const component = {
  name: z.string(),
  summary: z.string(),
};

const source = z.strictObject({
  repository: reference("repositories"),
  path: z.string(),
});

const status = defineCollection({
  loader: file("src/data/status.yaml"),
  schema: z.discriminatedUnion("state", [
    z.strictObject({ ...component, state: z.literal("available"), source }),
    z.strictObject({ ...component, state: z.literal("in development"), source }),
    z.strictObject({ ...component, state: z.literal("planned"), source: source.optional() }),
  ]),
});

const page = {
  title: z.string(),
  description: z.string().max(160),
};

const article = { ...page, lead: z.string() };

const home = defineCollection({
  loader: glob({ base: "src/content/pages", pattern: "home.md" }),
  schema: ({ image }) =>
    z.strictObject({
      ...page,
      tagline: z.string(),
      notice: z.string(),
      hero: z.strictObject({ light: image(), dark: image(), alt: z.string(), caption: z.string() }),
      chain: z.strictObject({
        diagram: z.string(),
        netlist: z.string(),
        device: z.string(),
      }),
    }),
});

const useCases = defineCollection({
  loader: glob({ base: "src/content/pages", pattern: "{use,build,internals}.md" }),
  schema: z.strictObject({
    ...article,
    illustration: z.enum(["quadcopter", "control loop", "chip"]),
    // Position among the cards of the front page.
    order: z.int(),
    card: z.strictObject({ title: z.string(), text: z.string() }),
    // Components whose state the card of the front page shows.
    components: z.array(reference("status")).nonempty(),
  }),
});

const subpages = defineCollection({
  loader: glob({ base: "src/content/pages", pattern: "{use,internals}/*.md" }),
  schema: z.strictObject({
    ...article,
    // Position in the submenu, and in the list of /internals/.
    order: z.int(),
    // Line below the title in the list of /internals/.
    summary: z.string(),
  }),
});

export const collections = { repositories, status, home, useCases, subpages };
