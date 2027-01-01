export function computeRemainingSeconds(endEpochMs, nowEpochMs) {
  const diff = Math.floor((endEpochMs - nowEpochMs) / 1000);
  return diff > 0 ? diff : 0;
}

export function isValidDurationMinutes(minutes) {
  return Number.isInteger(minutes) && minutes >= 1 && minutes <= 120;
}
