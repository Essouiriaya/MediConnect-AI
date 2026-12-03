import { useEffect, useRef, useState } from "react";
import { Bot, Send, Plus } from "lucide-react";
import api from "../services/api.js";
import Spinner from "../components/common/Spinner.jsx";

const formatSources = (sources) => {
  if (Array.isArray(sources)) {
    return sources.map((s) =>
      typeof s === "string" ? s :
      s && typeof s === "object" ? (s.title || s.source || s.name || "") : ""
    ).filter(Boolean).join(", ");
  }

  if (typeof sources === "string") return sources;

  if (sources && typeof sources === "object") {
    return Object.values(sources).map((s) =>
      typeof s === "string" ? s :
      s && typeof s === "object" ? (s.title || s.source || s.name || "") : ""
    ).filter(Boolean).join(", ");
  }

  return "";
};
export default function Chatbot() {
  const [sessions, setSessions] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  const loadSessions = () => api.get("/chatbot/sessions").then((res) => setSessions(res.data));

  useEffect(() => { loadSessions(); }, []);

  useEffect(() => {
    if (activeId) {
      api.get(`/chatbot/sessions/${activeId}/messages`).then((res) => setMessages(res.data));
    } else {
      setMessages([]);
    }
  }, [activeId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const send = async () => {
    if (!input.trim() || loading) return;
    const question = input;
    setInput("");
    setMessages((m) => [...m, { id: Date.now(), role: "user", content: question }]);
    setLoading(true);
    try {
      const res = await api.post("/chatbot/ask", { message: question, session_id: activeId });
      setActiveId(res.data.session_id);
      setMessages((m) => [...m, {
        id: res.data.session_id, role: "assistant",
        content: res.data.answer, sources: res.data.sources,
      }]);
      loadSessions();
    } catch {
      setMessages((m) => [...m, { id: Date.now(), role: "assistant",
        content: "Une erreur est survenue. Veuillez réessayer." }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 flex gap-4" style={{ height: "calc(100vh - 140px)" }}>
      <aside className="card w-64 p-3 hidden md:flex flex-col gap-2 overflow-y-auto">
        <button onClick={() => setActiveId(null)}
          className="flex items-center gap-2 text-sm font-medium text-primary px-3 py-2 rounded-lg hover:bg-blue-50">
          <Plus className="h-4 w-4" /> Nouvelle conversation
        </button>
        {sessions.map((s) => (
          <button key={s.id} onClick={() => setActiveId(s.id)}
            className={`text-left text-sm px-3 py-2 rounded-lg truncate ${
              activeId === s.id ? "bg-primary text-white" : "hover:bg-slate-100"
            }`}>
            {s.title}
          </button>
        ))}
      </aside>

      <div className="card flex-1 flex flex-col overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-100 flex items-center gap-2">
          <Bot className="h-6 w-6 text-secondary" />
          <div>
            <p className="font-bold">MediBot</p>
            <p className="text-xs text-slate-400">
              Information santé générale — ne remplace pas un médecin. Urgence : 15 / 18 / 112.
            </p>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-5 space-y-4">
          {messages.length === 0 && (
            <p className="text-center text-slate-400 text-sm mt-10">
              Posez votre question santé à MediBot, par exemple :<br />
              « Quels sont les signes d'alerte cardiovasculaires ? »
            </p>
          )}
          {messages.map((m) => (
            <div key={m.id} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
              <div className={`max-w-[75%] rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap ${
                m.role === "user"
                  ? "bg-primary text-white rounded-tr-sm"
                  : "bg-slate-100 text-slate-800 rounded-tl-sm"
              }`}>
                {m.content}
                {m.role === "assistant" && formatSources(m.sources) && (
                  <p className="text-xs text-slate-500 mt-2">
                    Sources : {formatSources(m.sources)}
                  </p>
                )}
              </div>
            </div>
          ))}
          {loading && <Spinner label="MediBot réfléchit…" />}
          <div ref={bottomRef} />
        </div>

        <div className="p-4 border-t border-slate-100 flex gap-2">
          <input
            className="input"
            placeholder="Écrivez votre message…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && send()}
          />
          <button onClick={send} disabled={loading} className="btn-primary">
            <Send className="h-5 w-5" />
          </button>
        </div>
      </div>
    </div>
  );
}

