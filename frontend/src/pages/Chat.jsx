import { useState } from "react";
import { Menu } from "lucide-react";
import Sidebar from "../components/layout/Sidebar.jsx";
import MessageList from "../components/chat/MessageList.jsx";
import ChatInput from "../components/chat/ChatInput.jsx";
import { useChat } from "../context/ChatContext.jsx";

export default function Chat() {
  const { active, send, loading } = useChat();
  const [open, setOpen] = useState(false);

  return (
    <div className="flex h-dvh bg-white">
      <Sidebar open={open} onClose={() => setOpen(false)} />
      <section className="flex min-w-0 flex-1 flex-col" aria-label="نافذة المحادثة">
        <header className="flex items-center gap-2 border-b border-line px-3 py-2 md:hidden">
          <button type="button" onClick={() => setOpen(true)} aria-label="فتح القائمة" className="rounded p-1 text-forest"><Menu className="h-6 w-6" /></button>
          <h1 className="truncate font-semibold text-forest">{active.title}</h1>
        </header>
        <MessageList messages={active.messages} />
        <ChatInput onSend={send} disabled={loading} />
      </section>
    </div>
  );
}
