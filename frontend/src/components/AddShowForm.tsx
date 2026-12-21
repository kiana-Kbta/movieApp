import { useState } from "react";

type Props = {
  token: string;
  onAdded: () => void;
};

function AddShowForm({ token, onAdded }: Props) {
  const [title, setTitle] = useState("");
  const [score, setScore] = useState(0);
  const [finished, setFinished] = useState(false);
  const [season, setSeason] = useState(1);
  const [episode, setEpisode] = useState(1);
  const [comment, setComment] = useState("");

  async function handleAdd() {
    const res = await fetch("http://localhost:8000/series", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        title,
        score,
        finished,
        lastSeasonWatched: season,
        lastEpisodeWatched: episode,
        comment,
      }),
    });
    const data = await res.json();
    if (!res.ok) {
      alert(JSON.stringify(data.detail));
      return;
    }
    setTitle("");
    setScore(0);
    setFinished(false);
    setSeason(1);
    setEpisode(1);
    setComment("");
    onAdded();
  }

  return (
    <div>
      <h2>Add a show</h2>
      <label>
        Title
        <input value={title} onChange={(e) => setTitle(e.target.value)} />
      </label>
      <label>
        Score
        <input type="number" min={0} max={10} value={score} onChange={(e) => setScore(Math.min(10, Math.max(0, Number(e.target.value))))} />
      </label>
      <label>
        <input type="checkbox" checked={finished} onChange={(e) => setFinished(e.target.checked)} />
        Finished
      </label>
      <label>
        Last season watched
        <input type="number" min={0} value={season} onChange={(e) => setSeason(Math.max(0, Number(e.target.value)))} />
      </label>
      <label>
        Last episode watched
        <input type="number" min={0} value={episode} onChange={(e) => setEpisode(Math.max(0, Number(e.target.value)))} />
      </label>
      <label>
        Comment
        <input value={comment} onChange={(e) => setComment(e.target.value)} />
      </label>
      <button onClick={handleAdd}>Add</button>
    </div>
  );
}

export default AddShowForm;
