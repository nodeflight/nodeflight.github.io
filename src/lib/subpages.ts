import { getCollection, type CollectionEntry } from "astro:content";

/** Pages that have pages below them. */
export type Section = "use" | "internals";

/** Lists the pages below a section in the order of the submenu. */
export async function subpages(section: Section): Promise<CollectionEntry<"subpages">[]> {
  return (await getCollection("subpages", ({ id }) => id.startsWith(`${section}/`))).sort(
    (a, b) => a.data.order - b.data.order,
  );
}

export const subpageUrl = ({ id }: CollectionEntry<"subpages">) => `/${id}/`;
