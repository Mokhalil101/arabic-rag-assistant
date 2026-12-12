import { Route, Routes } from "react-router-dom";
import Landing from "./pages/Landing.jsx";
import Chat from "./pages/Chat.jsx";
import About from "./pages/About.jsx";
import Evaluation from "./pages/Evaluation.jsx";

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/chat" element={<Chat />} />
      <Route path="/about" element={<About />} />
      <Route path="/evaluation" element={<Evaluation />} />
      <Route path="*" element={<Landing />} />
    </Routes>
  );
}
