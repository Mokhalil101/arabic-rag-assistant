const BASE = import.meta.env.VITE_API_URL || "/api/v1";

const MESSAGES = {
  422: "السؤال غير صالح. تأكد من كتابة سؤال واضح.",
  429: "تجاوزت الحد المسموح من الطلبات. انتظر قليلاً ثم حاول مرة أخرى.",
  502: "تعذّر توليد الإجابة حالياً. حاول مرة أخرى لاحقاً.",
  503: "الخدمة غير جاهزة حالياً. حاول مرة أخرى لاحقاً.",
};

async function request(path, options) {
  let res;
  try {
    res = await fetch(`${BASE}${path}`, { headers: { "Content-Type": "application/json" }, ...options });
  } catch {
    throw new Error("تعذّر الاتصال بالخادم. تحقق من اتصالك بالإنترنت.");
  }
  if (!res.ok) throw new Error(MESSAGES[res.status] || "حدث خطأ غير متوقع.");
  return res.json();
}

export const askQuestion = (question, conversationId) =>
  request("/chat/ask", { method: "POST", body: JSON.stringify({ question, conversation_id: conversationId }) });

export const getEvaluation = () => request("/evaluation/results");
