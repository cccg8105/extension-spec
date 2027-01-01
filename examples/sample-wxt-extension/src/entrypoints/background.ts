import { appendClip, validateClipInput, type ClipItem } from "../domain/clipRules";
import { loadClips, saveClips } from "../adapters/storageAdapter";

export default function registerBackground(): void {
  chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
    if (message?.type === "SAVE_CLIP") {
      const { title, url } = message.payload ?? {};
      if (!validateClipInput(String(title ?? ""), String(url ?? ""))) {
        sendResponse({ ok: false, error: "INVALID_CLIP" });
        return false;
      }
      loadClips()
        .then((current) => {
          const item: ClipItem = {
            id: crypto.randomUUID(),
            title: String(title).trim(),
            url: String(url),
            createdAt: new Date().toISOString(),
          };
          return saveClips(appendClip(current, item));
        })
        .then(() => sendResponse({ ok: true }))
        .catch(() => sendResponse({ ok: false, error: "STORAGE_FAILURE" }));
      return true;
    }
    return false;
  });
}
