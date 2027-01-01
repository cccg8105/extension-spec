import type { ClipItem } from "../domain/clipRules";

const STORAGE_KEY = "clips_v1";

export async function loadClips(): Promise<ClipItem[]> {
  const res = await chrome.storage.local.get(STORAGE_KEY);
  return Array.isArray(res[STORAGE_KEY]) ? (res[STORAGE_KEY] as ClipItem[]) : [];
}

export async function saveClips(clips: ClipItem[]): Promise<void> {
  await chrome.storage.local.set({ [STORAGE_KEY]: clips });
}
