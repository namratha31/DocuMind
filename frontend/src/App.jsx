import { useEffect, useState } from "react";
import "./App.css";

const API = "http://localhost:8000";

export default function App() {
  const [docs, setDocs] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [chats, setChats] = useState({});
  const [q, setQ] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const messages = chats[activeId] || [];

  const loadDocs = async () => {
    const r = await fetch(`${API}/documents`);
    setDocs(await r.json());
  };
  useEffect(() => {
    loadDocs().catch(() => setError("Backend not reachable"));
  }, []);

  const upload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setBusy(true);
    setError("");
    const form = new FormData();
    form.append("file", file);
    try {
      const r = await fetch(`${API}/upload`, { method: "POST", body: form });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail);
      await loadDocs();
      setActiveId(d.id);
    } catch (err) {
      setError(err.message);
    }
    setBusy(false);
    e.target.value = "";
  };

  const ask = async (e) => {
    e.preventDefault();
    if (!q.trim() || !activeId || busy) return;
    const question = q;
    const history = messages.map((m) => ({ role: m.role, content: m.content }));
    const next = [...messages, { role: "user", content: question }];
    setChats((c) => ({ ...c, [activeId]: next }));
    setQ("");
    setBusy(true);
    setError("");
    try {
      const r = await fetch(`${API}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ document_id: activeId, question, history }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail);
      setChats((c) => ({
        ...c,
        [activeId]: [...next, { role: "assistant", content: d.answer, sources: d.sources }],
      }));
    } catch (err) {
      setError(err.message);
    }
    setBusy(false);
  };

  const remove = async (id) => {
    await fetch(`${API}/documents/${id}`, { method: "DELETE" });
    if (id === activeId) setActiveId(null);
    loadDocs();
  };

  return (
    <div className="app">
      <aside>
        <h2>DocuMind</h2>
        <label className="upload">
          {busy && !activeId ? "Processing..." : "+ Upload PDF"}
          <input type="file" accept=".pdf" onChange={upload} hidden />
        </label>
        {docs.map((d) => (
          <div
            key={d.id}
            className={`doc ${d.id === activeId ? "active" : ""}`}
            onClick={() => setActiveId(d.id)}
          >
            <span>{d.name} ({d.pages}p)</span>
            <button onClick={(e) => { e.stopPropagation(); remove(d.id); }}>x</button>
          </div>
        ))}
      </aside>
      <main>
        <div className="messages">
          {!activeId && <p className="hint">Upload or select a PDF to start.</p>}
          {messages.map((m, i) => (
            <div key={i} className={`msg ${m.role}`}>
              <p>{m.content}</p>
              {m.sources?.length > 0 && (
                <small>
                  Sources: pages {[...new Set(m.sources.map((s) => s.page))].sort((a, b) => a - b).join(", ")}
                </small>
              )}
            </div>
          ))}
          {busy && activeId && <p className="hint">Thinking...</p>}
          {error && <p className="error">{error}</p>}
        </div>
        <form onSubmit={ask}>
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Ask about the document..."
            disabled={!activeId}
          />
          <button disabled={!activeId || busy}>Ask</button>
        </form>
      </main>
    </div>
  );
}