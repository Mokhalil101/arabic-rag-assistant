import { Link, NavLink } from "react-router-dom";
import { BookOpenText } from "lucide-react";

const links = [
  { to: "/about", label: "عن المشروع" },
  { to: "/evaluation", label: "التقييم" },
];

export default function Navbar() {
  return (
    <header className="bg-forest text-white on-forest">
      <nav aria-label="التنقل الرئيسي" className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3">
        <Link to="/" className="flex items-center gap-2 text-lg font-bold">
          <BookOpenText className="h-6 w-6 text-sand" aria-hidden /> اسأل مستنداتك
        </Link>
        <div className="flex items-center gap-4 text-sm">
          {links.map((l) => (
            <NavLink key={l.to} to={l.to} className={({ isActive }) => `hover:text-sand ${isActive ? "text-sand" : ""}`}>
              {l.label}
            </NavLink>
          ))}
          <Link to="/chat" className="rounded-lg bg-sand px-4 py-1.5 font-semibold text-forest hover:opacity-90">
            ابدأ السؤال
          </Link>
        </div>
      </nav>
    </header>
  );
}
