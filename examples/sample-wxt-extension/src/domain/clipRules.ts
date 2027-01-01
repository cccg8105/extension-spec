export interface ClipItem {
  id: string;
  title: string;
  url: string;
  createdAt: string;
}

export function validateClipInput(title: string, url: string): boolean {
  return title.trim().length >= 2 && url.startsWith("https://");
}

export function appendClip(existing: ClipItem[], next: ClipItem, maxItems = 50): ClipItem[] {
  const deduped = existing.filter((item) => item.url !== next.url);
  return [next, ...deduped].slice(0, maxItems);
}
