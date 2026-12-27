import { getCollection, type CollectionEntry } from "astro:content";

/** Lists the pages below /internals/ in the order of the submenu. */
export async function subpages(): Promise<CollectionEntry<"internals">[]> {
  return (await getCollection("internals")).sort((a, b) => a.data.order - b.data.order);
}

export const subpageUrl = (id: string) => `/internals/${id}/`;
