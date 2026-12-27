export const organization = "https://github.com/nodeflight";

export const repositoryUrl = (repository: string) => `${organization}/${repository}`;

export const fileUrl = (repository: string, path: string) =>
  `${repositoryUrl(repository)}/blob/main/${path}`;

/** Repositories whose issue trackers take reports. */
export const trackers = ["nodeflight-fw", "nodeflight-tools", "nodeflight-vscode"];

export const issuesUrl = (repository: string) => `${repositoryUrl(repository)}/issues`;
