import { useState } from "react";

type Source = {
  season: number | string;
  episode: number;
};

type Props = {
  showName: string;
  token: string;
};

function AskBox({ showName, token }: Props) {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState<Source[]>([]);
  const [loading, setLoading] = useState(false);

  async function handleAsk() {
    setLoading(true);
    setAnswer("");
    setSources([]);
    const res = await fetch("http://localhost:8000/ask", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ show: showName, question }),
    });
    const data = await res.json();
    setLoading(false);
    if (!res.ok) {
      alert(JSON.stringify(data.detail));
      return;
    }
    setAnswer(data.answer);
    setSources(data.sources);
  }

  return (
    <section>
      <h3>Ask about this show</h3>
      <input placeholder="e.g. who destroys the moon?" value={question} onChange={(e) => setQuestion(e.target.value)} />
      <button onClick={handleAsk} disabled={loading || question === ""}>
        {loading ? "Thinking..." : "Ask"}
      </button>
      {answer && <p>{answer}</p>}
      {sources.length > 0 && (
        <small>
          Sources: {sources.map((s) => `S${s.season}E${s.episode}`).join(", ")}
        </small>
      )}
    </section>
  );
}

export default AskBox;
