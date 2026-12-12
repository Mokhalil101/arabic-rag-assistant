import { describe, expect, it } from "vitest";
import { plainAnswer, splitAnswer } from "./answer.js";

describe("answer utils", () => {
  it("splits citations", () => {
    const p = splitAnswer("نص أول [S1] ونص ثانٍ [S2]");
    expect(p.filter((x) => x.type === "cite").map((x) => x.value)).toEqual(["S1", "S2"]);
  });
  it("strips citations for copy", () => {
    expect(plainAnswer("نص [S1]")).toBe("نص");
  });
});
