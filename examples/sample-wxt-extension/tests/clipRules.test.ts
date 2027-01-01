import { describe, expect, it } from "vitest";
import { appendClip, validateClipInput, type ClipItem } from "../src/domain/clipRules";

describe("validateClipInput", () => {
  it("accepts a trimmed title of at least 2 characters and an https URL", () => {
    expect(validateClipInput("Example Page", "https://example.com/article")).toBe(true);
    expect(validateClipInput("  AB  ", "https://example.org")).toBe(true);
  });

  it("rejects titles shorter than 2 non-whitespace characters", () => {
    expect(validateClipInput("", "https://example.com")).toBe(false);
    expect(validateClipInput("A", "https://example.com")).toBe(false);
    expect(validateClipInput("   ", "https://example.com")).toBe(false);
  });

  it("rejects non-https URLs", () => {
    expect(validateClipInput("Valid Title", "http://example.com")).toBe(false);
    expect(validateClipInput("Valid Title", "javascript:alert(1)")).toBe(false);
    expect(validateClipInput("Valid Title", "")).toBe(false);
  });
});

describe("appendClip", () => {
  const makeClip = (id: string, url: string): ClipItem => ({
    id,
    title: `Clip ${id}`,
    url,
    createdAt: "2026-01-01T00:00:00.000Z",
  });

  it("prepends the new clip without mutating the original array", () => {
    const existing = [makeClip("1", "https://example.com/1")];
    const next = makeClip("2", "https://example.com/2");

    const result = appendClip(existing, next);

    expect(result.map((c) => c.id)).toEqual(["2", "1"]);
    expect(existing).toHaveLength(1);
  });

  it("deduplicates by URL and moves the new clip to the front", () => {
    const existing = [
      makeClip("1", "https://example.com/1"),
      makeClip("2", "https://example.com/2"),
    ];
    const updated = makeClip("2-new", "https://example.com/2");

    const result = appendClip(existing, updated);

    expect(result.map((c) => c.id)).toEqual(["2-new", "1"]);
  });

  it("caps the list at maxItems", () => {
    const existing = [
      makeClip("1", "https://example.com/1"),
      makeClip("2", "https://example.com/2"),
    ];
    const next = makeClip("3", "https://example.com/3");

    const result = appendClip(existing, next, 2);

    expect(result.map((c) => c.id)).toEqual(["3", "1"]);
  });
});
