import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { askQuestion } from "../services/api.js";

const KEY = "arag.conversations.v1";
const uid = () => (crypto.randomUUID ? crypto.randomUUID() : String(Date.now() + Math.random()));
const blank = () => ({ id: uid(), title: "محادثة جديدة", createdAt: Date.now(), messages: [] });

function load() {
  try {
    const s = JSON.parse(localStorage.getItem(KEY));
    if (s?.conversations?.length) {
      // never restore a half-finished request after refresh
      s.conversations.forEach((c) => (c.messages = c.messages.filter((m) => m.status !== "loading")));
      return s;
    }
  } catch { /* storage disabled or corrupted */ }
  const c = blank();
  return { conversations: [c], activeId: c.id };
}

const Ctx = createContext(null);
export const useChat = () => useContext(Ctx);

export function ChatProvider({ children }) {
  const [state, setState] = useState(load);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* ignore */ }
  }, [state]);

  const active = useMemo(
    () => state.conversations.find((c) => c.id === state.activeId) || state.conversations[0],
    [state]
  );

  const patchConv = useCallback((id, fn) =>
    setState((s) => ({ ...s, conversations: s.conversations.map((c) => (c.id === id ? fn(c) : c)) })), []);

  const newChat = () => {
    const cur = state.conversations.find((c) => c.id === state.activeId);
    if (cur && cur.messages.length === 0) return; // reuse the empty one
    const c = blank();
    setState((s) => ({ conversations: [c, ...s.conversations], activeId: c.id }));
  };
  const select = (id) => setState((s) => ({ ...s, activeId: id }));
  const rename = (id, title) => patchConv(id, (c) => ({ ...c, title: title.trim() || c.title }));
  const remove = (id) =>
    setState((s) => {
      const rest = s.conversations.filter((c) => c.id !== id);
      if (!rest.length) { const c = blank(); return { conversations: [c], activeId: c.id }; }
      return { conversations: rest, activeId: s.activeId === id ? rest[0].id : s.activeId };
    });
  const clearAll = () => { const c = blank(); setState({ conversations: [c], activeId: c.id }); };

  const send = async (text) => {
    const q = text.trim();
    if (!q || loading) return;
    const convId = active.id;
    const userMsg = { id: uid(), role: "user", content: q };
    const pendingId = uid();
    patchConv(convId, (c) => ({
      ...c,
      title: c.messages.length === 0 ? q.slice(0, 40) : c.title,
      messages: [...c.messages, userMsg, { id: pendingId, role: "assistant", status: "loading", content: "" }],
    }));
    setLoading(true);
    try {
      const r = await askQuestion(q, convId);
      patchConv(convId, (c) => ({
        ...c,
        messages: c.messages.map((m) =>
          m.id === pendingId
            ? { id: pendingId, role: "assistant", status: r.status, content: r.answer, sources: r.sources, pipeline: r.pipeline }
            : m),
      }));
    } catch (e) {
      patchConv(convId, (c) => ({
        ...c,
        messages: c.messages.map((m) => (m.id === pendingId ? { id: pendingId, role: "assistant", status: "error", content: e.message } : m)),
      }));
    } finally {
      setLoading(false);
    }
  };

  return (
    <Ctx.Provider value={{ conversations: state.conversations, active, loading, newChat, select, rename, remove, clearAll, send }}>
      {children}
    </Ctx.Provider>
  );
}
