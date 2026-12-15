import { afterEach, describe, expect, it, vi } from "vitest";
import { checkApiHealth } from "./health";

describe("checkApiHealth", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("accepts the API health response", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ status: "ok" }), {
          status: 200,
          headers: { "content-type": "application/json" },
        }),
      ),
    );

    await expect(checkApiHealth("http://localhost:8000")).resolves.toBe(true);
  });

  it("rejects an unhealthy response", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ status: "starting" }), {
          status: 200,
          headers: { "content-type": "application/json" },
        }),
      ),
    );

    await expect(checkApiHealth("http://localhost:8000")).resolves.toBe(false);
  });

  it("handles a dropped connection", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("network failure")));

    await expect(checkApiHealth("http://localhost:8000")).resolves.toBe(false);
  });
});