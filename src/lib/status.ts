import { getCollection, type CollectionEntry } from "astro:content";
import { fileUrl } from "./github";

export type Component = CollectionEntry<"status">;
export type State = Component["data"]["state"];

export const stateLabel: Record<State, string> = {
  available: "Available",
  "in development": "In development",
  planned: "Planned",
};

export const states = Object.keys(stateLabel) as State[];

/** Lists the components of one state by name; a collection has no stable order. */
export async function componentsIn(state: State): Promise<Component[]> {
  const components = await getCollection("status", ({ data }) => data.state === state);
  return components.sort((a, b) => a.data.name.localeCompare(b.data.name, "en"));
}

export function documentation({ data }: Component): string | undefined {
  return data.source && fileUrl(data.source.repository.id, data.source.path);
}
