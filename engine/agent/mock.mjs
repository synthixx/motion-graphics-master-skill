// Scripted "model" for the Demo entry and for tests. It is NOT an AI: it follows a fixed path (template -> check -> draft -> inspect -> finish) so the Live Studio and the agent loop can be exercised without an API key.
const pick = (g) => /myth|fact|true or false/i.test(g) ? "mythfact" : /quote/i.test(g) ? "quote-card" : /how|step|work/i.test(g) ? "howitworks" : /top|best|list|five|5/i.test(g) ? "listicle5" : /launch|product|new/i.test(g) ? "product-launch" : "tips3";
export async function mockChat({ messages, onText }) {
  const goal = String(messages.find(m => m.role === "user")?.content || ""), tools = messages.filter(m => m.role === "tool"), n = tools.length, last = tools[n - 1], lastTxt = last?.content || "";
  const call = (name, args) => ({ text: "", toolCalls: [{ id: "m" + n + "_" + name, name, args }], usage: null, stop: "end" }); const say = (t, c) => { onText?.(t); return { ...c, text: t }; };
  const flaky = /\[flaky\]/.test(goal); const names = tools.map(t => t.name);
  if (n === 0) return say("Plan: start from a template, validate, preview, inspect.", call("update_plan", { tasks: [{ text: "Pick a template", status: "active" }, { text: "Validate", status: "pending" }, { text: "Draft preview", status: "pending" }, { text: "Inspect output", status: "pending" }] }));
  if (n === 1) return call("list_templates", {});
  if (n === 2) { const g = goal.replace(/\[flaky\]/g, "").replace(/^Goal:\s*/i, "").trim(); return say("Using template " + pick(g) + ".", call("apply_template", { template: pick(g), vars: g.length > 8 && g.length < 70 ? { hook: g.replace(/[.!?]+$/, ""), ...(pick(g) === "quote-card" ? { quote: g.replace(/[.!?]+$/, "") } : {}) } : {} })); }
  if (flaky && !names.includes("edit_video")) return say("Trying a tweak.", call("edit_video", { ops: [{ op: "add_scene", scene: { piece: "doesnotexist" } }] }));
  if (flaky && names.filter(x => x === "edit_video").length === 1 && /unknown recipe/.test(lastTxt)) return say("That recipe does not exist; fixing the edit.", call("edit_video", { ops: [{ op: "set_global", patch: { musicGain: 0.07 } }] }));
  if (!names.includes("check")) return call("check", {});
  if (!names.includes("render")) return call("render", { draft: true });
  if (!names.includes("inspect")) return call("inspect", {});
  if (!names.includes("update_plan") || names.filter(x => x === "update_plan").length < 2) return call("update_plan", { tasks: [{ text: "Pick a template", status: "done" }, { text: "Validate", status: "done" }, { text: "Draft preview", status: "done" }, { text: "Inspect output", status: "done" }] });
  return say("Done.", call("finish", { status: "complete", summary: "Draft built from template, check clean, inspect clean (scripted demo run)." }));
}
