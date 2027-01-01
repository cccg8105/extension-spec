import { isValidDurationMinutes } from "./domain/timerRules.js";

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message?.type === "START_TIMER") {
    const mins = Number(message.minutes ?? 25);
    if (!isValidDurationMinutes(mins)) {
      sendResponse({ ok: false, error: "INVALID_DURATION" });
      return false;
    }
    const endEpochMs = Date.now() + mins * 60 * 1000;
    chrome.storage.local.set({ focus_end_ms: endEpochMs }).then(() => {
      chrome.alarms.create("focus_done", { when: endEpochMs });
      sendResponse({ ok: true, endEpochMs });
    });
    return true;
  }
  return false;
});
