import { useState } from "react";
import { Link } from "react-router-dom";
import { BookOpenText, Info, Pencil, Plus, Search, Trash2, X } from "lucide-react";
import { useChat } from "../../context/ChatContext.jsx";

export default function Sidebar({ open, onClose }) {
  const { conversations, active, newChat, select, remove, rename, clearAll } = useChat();
  const [q, setQ] = useState("");
  const list = conversations.filter((c) => c.title.includes(q));

  const onRename = (c) => {
    const t = window.prompt("اسم المحادثة الجديد:", c.title);
    if (t) rename(c.id, t);
  };
  const onClear = () => { if (window.confirm("حذف كل المحادثات من هذا المتصفح؟")) clearAll(); };

  return (
    <>
      {open && <div className="fixed inset-0 z-30 bg-black/40 md:hidden" onClick={onClose} aria-hidden />}
      <aside
        aria-label="المحادثات"
        className={`on-forest fixed inset-y-0 start-0 z-40 flex w-72 flex-col bg-forest text-white transition-transform md:static md:translate-x-0 ${open ? "translate-x-0" : "translate-x-full"}`}
      >
        <div className="flex items-center justify-between p-4">
          <Link to="/" className="flex items-center gap-2 font-bold"><BookOpenText className="h-6 w-6 text-sand" aria-hidden /> اسأل مستنداتك</Link>
          <button type="button" onClick={onClose} className="md:hidden" aria-label="إغلاق القائمة"><X className="h-5 w-5" /></button>
        </div>
        <div className="px-4">
          <button type="button" onClick={() => { newChat(); onClose(); }} className="flex w-full items-center justify-center gap-2 rounded-lg bg-sand py-2 font-semibold text-forest hover:opacity-90">
            <Plus className="h-4 w-4" aria-hidden /> محادثة جديدة
          </button>
          <div className="relative mt-3">
            <Search className="pointer-events-none absolute start-2 top-2.5 h-4 w-4 text-white/60" aria-hidden />
            <label htmlFor="sq" className="sr-only">بحث في المحادثات</label>
            <input id="sq" value={q} onChange={(e) => setQ(e.target.value)} placeholder="بحث…" className="w-full rounded-lg bg-white/10 py-2 pe-2 ps-8 text-sm placeholder:text-white/60" />
          </div>
        </div>
        <ul className="mt-3 flex-1 space-y-1 overflow-y-auto px-2">
          {list.map((c) => (
            <li key={c.id} className={`group flex items-center rounded-lg ${c.id === active.id ? "bg-white/15" : "hover:bg-white/10"}`}>
              <button type="button" onClick={() => { select(c.id); onClose(); }} className="flex-1 truncate px-3 py-2 text-start text-sm" aria-current={c.id === active.id}>
                {c.title}
              </button>
              <button type="button" onClick={() => onRename(c)} aria-label={`إعادة تسمية ${c.title}`} className="p-1.5 opacity-70 hover:opacity-100"><Pencil className="h-4 w-4" /></button>
              <button type="button" onClick={() => remove(c.id)} aria-label={`حذف ${c.title}`} className="p-1.5 opacity-70 hover:opacity-100"><Trash2 className="h-4 w-4" /></button>
            </li>
          ))}
        </ul>
        <div className="space-y-1 border-t border-white/15 p-3 text-sm">
          <button type="button" onClick={onClear} className="flex w-full items-center gap-2 rounded-lg px-2 py-1.5 hover:bg-white/10"><Trash2 className="h-4 w-4" aria-hidden /> مسح السجل</button>
          <Link to="/about" className="flex items-center gap-2 rounded-lg px-2 py-1.5 hover:bg-white/10"><Info className="h-4 w-4" aria-hidden /> معلومات المشروع</Link>
        </div>
      </aside>
    </>
  );
}
