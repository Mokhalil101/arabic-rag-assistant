import { useEffect, useRef } from "react";
import { MessageCircleQuestion } from "lucide-react";
import AssistantMessage from "./AssistantMessage.jsx";

export default function MessageList({ messages }) {
  const end = useRef(null);
  useEffect(() => { end.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  if (messages.length === 0)
    return (
      <div className="flex flex-1 flex-col items-center justify-center px-4 text-center">
        <MessageCircleQuestion className="mb-3 h-12 w-12 text-sand" aria-hidden />
        <h2 className="text-xl font-bold text-forest">مرحباً بك</h2>
        <p className="mt-1 max-w-md text-muted">اكتب سؤالك بالعربية وسأجيب اعتماداً على المستندات المتاحة، مع عرض المصادر.</p>
      </div>
    );

  return (
    <div className="flex-1 overflow-y-auto px-3 py-4 sm:px-6" aria-live="polite">
      <div className="mx-auto max-w-3xl space-y-4">
        {messages.map((m) =>
          m.role === "user" ? (
            <div key={m.id} className="flex justify-start">
              <p className="answer-text max-w-[85%] rounded-2xl rounded-ss-sm bg-forest px-4 py-2 text-white">{m.content}</p>
            </div>
          ) : (
            <AssistantMessage key={m.id} msg={m} />
          )
        )}
        <div ref={end} />
      </div>
    </div>
  );
}
