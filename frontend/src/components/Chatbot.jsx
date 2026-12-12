import { useState, useRef, useEffect } from "react";
import { aiChat } from "../lib/api.js";
import "./Chatbot.css";

const ChatIcon = () => (
  <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
    <path d="M21 11.5a8.5 8.5 0 0 1-12.2 7.7L3 21l1.9-5.6A8.5 8.5 0 1 1 21 11.5Z" />
    <path d="M8.5 11.5h.01M12 11.5h.01M15.5 11.5h.01" />
  </svg>
);
const CloseIcon = () => (
  <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
    <path d="M6 6l12 12M18 6 6 18" />
  </svg>
);
const SendIcon = () => (
  <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
    <path d="M22 2 11 13M22 2l-7 20-4-9-9-4 20-7Z" />
  </svg>
);
const BikeMini = () => (
  <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="5.5" cy="17.5" r="3.3" /><circle cx="18.5" cy="17.5" r="3.3" />
    <path d="M5.5 17.5 10 8h4.5l2 4" /><path d="M10 8l4 9.5" />
  </svg>
);

export default function Chatbot() {
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
  const [typing, setTyping] = useState(false);
  const [messages, setMessages] = useState([
    { from: "bot", text: "Bonjour, je suis l'assistant CityFlow. Vehicule proche, suivi de trajet, pannes : demande-moi." },
  ]);
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, open, typing]);

  const send = async (e) => {
    e.preventDefault();
    const text = input.trim();
    if (!text) return;
    setMessages((m) => [...m, { from: "user", text }]);
    setInput("");
    setTyping(true);
    try {
      const { reply } = await aiChat(text);
      setMessages((m) => [...m, { from: "bot", text: reply }]);
    } catch {
      setMessages((m) => [...m, { from: "bot", text: "Service IA indisponible (lance-le sur le port 8006)." }]);
    } finally {
      setTyping(false);
    }
  };

  return (
    <>
      <button className={"fab" + (open ? " is-open" : "")} onClick={() => setOpen((o) => !o)} aria-label="Ouvrir l'assistant">
        {open ? <CloseIcon /> : <ChatIcon />}
      </button>

      <section className={"chat" + (open ? " is-open" : "")} role="dialog" aria-label="Assistant CityFlow">
        <header className="chat__head">
          <span className="chat__ava"><BikeMini /></span>
          <div>
            <div className="chat__title">Assistant CityFlow</div>
            <div className="chat__status"><i />en ligne</div>
          </div>
          <button className="chat__close" onClick={() => setOpen(false)} aria-label="Fermer"><CloseIcon /></button>
        </header>

        <div className="chat__body">
          {messages.map((m, i) => (
            <div key={i} className={"bubble bubble--" + m.from}>{m.text}</div>
          ))}
          {typing && <div className="bubble bubble--bot bubble--typing"><span /><span /><span /></div>}
          <div ref={endRef} />
        </div>

        <form className="chat__input" onSubmit={send}>
          <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Pose ta question..." />
          <button type="submit" aria-label="Envoyer"><SendIcon /></button>
        </form>
      </section>
    </>
  );
}
