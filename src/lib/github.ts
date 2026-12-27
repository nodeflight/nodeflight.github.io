export const organization = "https://github.com/nodeflight";

export const repositoryUrl = (repository: string) => `${organization}/${repository}`;

export const fileUrl = (repository: string, path: string) =>
  `${repositoryUrl(repository)}/blob/main/${path}`;
