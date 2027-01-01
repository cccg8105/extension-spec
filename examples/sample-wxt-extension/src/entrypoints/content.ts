export function mountShadowBanner(hostContainer: HTMLElement, label: string): ShadowRoot {
  const shadow = hostContainer.attachShadow({ mode: "open" });
  const style = document.createElement("style");
  style.textContent = ":host { all: initial; display: block; font-family: var(--ext-spec-font-ui); }";
  const badge = document.createElement("div");
  badge.textContent = label;
  shadow.append(style, badge);
  return shadow;
}
