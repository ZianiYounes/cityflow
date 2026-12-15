import { useState, useRef, useEffect } from "react";
import { aiRag } from "../lib/api.js";

// BONUS GenAI : assistant base sur le RAG. Chaque reponse affiche les PASSAGES
// SOURCES retrouves dans la base de connaissances (citations) -> on montre que
// la reponse n'est pas inventee mais ancree dans des documents.
const SUGGESTIONS = [
  "Comment debloquer un vehicule ?",
  "Quels sont les tarifs ?",
  "Que se passe-t-il si la batterie est faible ?",
  "Comment le paiement evite-t-il un double debit ?",
];

export default function Assistant() {
  const [history, setHistory] = useState([]);
  const [q, setQ] = useState("");
  const [loading, setLoading] = useState(false);
  const bottom = useRef(null);

  useEffect(() => { bottom.current?.scrollIntoView({ behavior: "smooth" }); }, [history, loading]);

  async function ask(text) {
    text = (text || "").trim();
    if (!text || loading) return;
    setQ("");
    setLoading(true);
    try {
      const res = await aiRag(text);
      setHistory((h) => [...h, { q: text, reply: res.reply, sources: res.sources || [] }]);
    } catch {
      setHistory((h) => [...h, { q: text, reply: "Assistant injoignable (le service ai tourne-t-il ?).", sources: [] }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Assistant data (RAG)</h1>
          <p>Reponses ancrees dans la base de connaissances, avec les passages sources.</p>
        </div>
        <span className="live"><i className="live__dot" />RAG</span>
      </div>

      {history.length === 0 && (
        <section className="panel" style={{ marginBottom: 16 }}>
          <div className="panel__head"><h2>Exemples</h2></div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8, padding: "4px 2px" }}>
            {SUGGESTIONS.map((s) => (
              <button key={s} className="btn btn--ghost" onClick={() => ask(s)}>{s}</button>
            ))}
          </div>
        </section>
      )}

      <section style={{ display: "flex", flexDirection: "column", gap: 16 }}>
        {history.map((item, i) => (
          <div key={i} className="panel">
            <div style={{ fontWeight: 700, marginBottom: 8 }}>❓ {item.q}</div>
            <div style={{ marginBottom: 12, lineHeight: 1.5 }}>💬 {item.reply}</div>
            {item.sources.length > 0 && (
              <div>
                <div style={{ fontSize: 12.5, color: "var(--muted,#6b6880)", marginBottom: 6, textTransform: "uppercase", letterSpacing: ".04em" }}>
                  Passages sources ({item.sources.length})
                </div>
                {item.sources.map((s, j) => (
                  <div key={j} style={{ fontSize: 13.5, padding: "8px 12px", marginBottom: 6, borderLeft: "3px solid #5b4cf0", background: "rgba(91,76,240,.06)", borderRadius: 8 }}>
                    {s}
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
        {loading && <div className="panel">Recherche dans la base de connaissances...</div>}
        <div ref={bottom} />
      </section>

      <form
        onSubmit={(e) => { e.preventDefault(); ask(q); }}
        style={{ display: "flex", gap: 8, marginTop: 16, position: "sticky", bottom: 0 }}
      >
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Pose une question sur la plateforme..."
          style={{ flex: 1, padding: "12px 14px", borderRadius: 12, border: "1px solid #e4e2ee", fontSize: 14 }}
        />
        <button className="btn" type="submit" disabled={loading}>Envoyer</button>
      </form>
    </>
  );
}
