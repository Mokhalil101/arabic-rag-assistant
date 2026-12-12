import { useState } from "react";
import { SendHorizontal } from "lucide-react";

const MAX = 1000;

export default function ChatInput({ onSend, disabled }) {
  const [text, setText] = useState("");
  const [err, setErr] = useState("");

  const submit = () => {
    if (!text.trim()) return setErr("الرجاء كتابة سؤال أولاً.");
    if (disabled) return;
    setErr("");
    onSend(text);
    setText("");
  };

  return (
    <div className="border-t border-line bg-white p-3 sm:px-6">
      <div className="mx-auto max-w-3xl">
        <div className="flex items-end gap-2 rounded-2xl border border-line bg-white p-2 focus-within:border-forest">
          <label htmlFor="q" className="sr-only">اكتب سؤالك</label>
          <textarea
            id="q"
            rows={2}
            value={text}
            maxLength={MAX}
            disabled={disabled}
            onChange={(e) => { setText(e.target.value); setErr(""); }}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); submit(); }
            }}
            placeholder="اكتب سؤالك هنا… (Enter للإرسال، Shift+Enter لسطر جديد)"
            className="max-h-40 min-h-[3rem] flex-1 resize-none bg-transparent px-2 py-1 outline-none disabled:opacity-60"
          />
          <button
            type="button"
            onClick={submit}
            disabled={disabled}
            aria-label="إرسال السؤال"
            className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-forest text-white hover:opacity-90 disabled:opacity-50"
          >
            <SendHorizontal className="h-5 w-5 rotate-180" aria-hidden />
          </button>
        </div>
        <div className="mt-1 flex justify-between text-xs text-muted">
          <span role="alert" className="text-forest">{err}</span>
          <span>{text.length}/{MAX}</span>
        </div>
      </div>
    </div>
  );
}
