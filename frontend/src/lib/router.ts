import { useEffect, useState } from "react";

export const CONTRACT_TABS = ["dados", "equipe", "medicao", "historico"] as const;

export type ContractTab = (typeof CONTRACT_TABS)[number];

export type Route =
  | { name: "dashboard" }
  | { name: "login" }
  | {
      name: "contract";
      contractId: number;
      competence: string | null;
      tab: ContractTab;
    };

function isContractTab(value: string | null): value is ContractTab {
  return value !== null && CONTRACT_TABS.includes(value as ContractTab);
}

export function parseRoute(hash: string): Route {
  const [path, query = ""] = hash.replace(/^#\/?/, "").split("?");
  const params = new URLSearchParams(query);

  if (path === "login") {
    return { name: "login" };
  }

  const match = /^contracts\/(\d+)$/.exec(path ?? "");

  if (!match) {
    return { name: "dashboard" };
  }

  const tab = params.get("tab");
  return {
    name: "contract",
    contractId: Number(match[1]),
    competence: params.get("competence"),
    tab: isContractTab(tab) ? tab : "dados",
  };
}

export function contractPath(
  contractId: number,
  options: { competence?: string | null; tab?: ContractTab } = {},
): string {
  const params = new URLSearchParams();
  if (options.competence) {
    params.set("competence", options.competence);
  }
  if (options.tab && options.tab !== "dados") {
    params.set("tab", options.tab);
  }
  const query = params.toString();
  return `#/contracts/${contractId}${query ? `?${query}` : ""}`;
}

export function useRoute(): Route {
  const [route, setRoute] = useState<Route>(() => parseRoute(window.location.hash));

  useEffect(() => {
    const handleChange = () => setRoute(parseRoute(window.location.hash));
    window.addEventListener("hashchange", handleChange);
    return () => window.removeEventListener("hashchange", handleChange);
  }, []);

  return route;
}
