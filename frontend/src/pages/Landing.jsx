import { Link } from "react-router-dom";
import { Layers, Quote, ShieldCheck, Search, ArrowLeft } from "lucide-react";
import PageShell from "../components/layout/PageShell.jsx";
import Pipeline from "../components/common/Pipeline.jsx";

const features = [
  { icon: Search, t: "استرجاع هجين", d: "دمج البحث الدلالي وBM25 عبر RRF لنتائج أدق." },
  { icon: Layers, t: "إعادة ترتيب ذكية", d: "Cross-Encoder يختار أنسب المقاطع قبل التوليد." },
  { icon: Quote, t: "مصادر ظاهرة", d: "كل إجابة مرفقة بالمقاطع الأصلية ومعرّفاتها." },
  { icon: ShieldCheck, t: "إجابات مؤسَّسة", d: "لا معلومات من خارج المصادر، ويُقال صراحةً عند نقصها." },
];
const stack = ["React + Vite + Tailwind", "FastAPI", "Qdrant", "BM25 + RRF", "BAAI/bge-reranker-v2-m3", "Hugging Face Transformers"];

export default function Landing() {
  return (
    <PageShell>
      <section className="mx-auto max-w-6xl px-4 py-16 text-center sm:py-24">
        <h1 className="mx-auto max-w-3xl text-3xl font-bold leading-relaxed text-forest sm:text-5xl sm:leading-relaxed">
          اسأل مستنداتك باللغة العربية واحصل على إجابات مدعومة بالمصادر.
        </h1>
        <p className="mx-auto mt-4 max-w-2xl text-muted">
          تطبيق يعتمد على تقنية RAG: يسترجع المقاطع المناسبة من مجموعة مستندات عربية ثم يولّد إجابة موثّقة. بدون تسجيل أو حساب.
        </p>
        <Link to="/chat" className="mt-8 inline-flex items-center gap-2 rounded-xl bg-forest px-8 py-3 text-lg font-semibold text-white hover:opacity-90">
          ابدأ السؤال <ArrowLeft className="h-5 w-5" aria-hidden />
        </Link>
      </section>

      <section className="bg-sand/20 py-14">
        <div className="mx-auto max-w-6xl px-4">
          <h2 className="mb-8 text-center text-2xl font-bold text-forest">المزايا الرئيسية</h2>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {features.map(({ icon: I, t, d }) => (
              <div key={t} className="rounded-xl border border-sand bg-white p-5">
                <I className="mb-3 h-7 w-7 text-forest" aria-hidden />
                <h3 className="font-semibold text-forest">{t}</h3>
                <p className="text-sm text-muted">{d}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-4 py-14">
        <h2 className="mb-8 text-center text-2xl font-bold text-forest">كيف يعمل RAG؟</h2>
        <Pipeline />
      </section>

      <section className="bg-white pb-14">
        <div className="mx-auto max-w-6xl px-4 text-center">
          <h2 className="mb-5 text-2xl font-bold text-forest">التقنيات</h2>
          <div className="flex flex-wrap justify-center gap-2">
            {stack.map((s) => (
              <span key={s} className="ltr rounded-full bg-sand/30 px-4 py-1 text-sm text-forest">{s}</span>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto mb-16 max-w-4xl rounded-2xl bg-forest px-6 py-10 text-center text-white">
        <h2 className="text-2xl font-bold">جرّب الآن</h2>
        <p className="mt-2 text-white/80">اكتب سؤالك وشاهد المصادر التي بُنيت عليها الإجابة.</p>
        <Link to="/chat" className="mt-5 inline-block rounded-xl bg-sand px-8 py-2.5 font-semibold text-forest hover:opacity-90">
          ابدأ السؤال
        </Link>
      </section>
    </PageShell>
  );
}
