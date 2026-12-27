import { useState } from "react";
import { useNavigate } from "react-router";
import { type WatchlistItem } from "./Watchlist";
import { cleanNumber } from "../cleanNumber";

type Props = {
  show: WatchlistItem;
  token: string;
  onSaved: () => void;
};

function EditShowForm({ show, token, onSaved }: Props) {
  const [score, setScore] = useState(String(show.seriesScore ?? 0));
  const [finished, setFinished] = useState(show.finished);
  const [season, setSeason] = useState(String(show.lastSeason ?? 1));
  const [episode, setEpisode] = useState(String(show.lastEpisode ?? 1));
  const [comment, setComment] = useState(show.seriesComment ?? "");
  const navigate = useNavigate();

  async function handleSave() {
    const res = await fetch("http://localhost:8000/series", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        title: show.seriesName,
        score: Number(score),
        finished,
        lastSeasonWatched: Number(season),
        lastEpisodeWatched: Number(episode),
        comment,
      }),
    });
    const data = await res.json();
    if (!res.ok) {
      alert(JSON.stringify(data.detail));
      return;
    }
    alert("Saved");
    onSaved();
  }

  async function handleDelete() {
    if (!confirm(`Remove ${show.seriesName} from your watchlist?`)) {
      return;
    }
    const res = await fetch(`http://localhost:8000/watchlist/${show.seriesId}`, {
      method: "DELETE",
      headers: { Authorization: `Bearer ${token}` },
    });
    if (!res.ok) {
      const data = await res.json();
      alert(JSON.stringify(data.detail));
      return;
    }
    navigate("/");
    onSaved();
  }

  return (
    <div>
      <h2>{show.seriesName}</h2>
      <label>
        Score
        <input type="number" min={0} max={10} value={score} onChange={(e) => setScore(cleanNumber(e.target.value, 10))} />
      </label>
      <label>
        Last season watched
        <input type="number" min={0} value={season} onChange={(e) => setSeason(cleanNumber(e.target.value))} />
      </label>
      <label>
        Last episode watched
        <input type="number" min={0} value={episode} onChange={(e) => setEpisode(cleanNumber(e.target.value))} />
      </label>
      <label>
        <input type="checkbox" checked={finished} onChange={(e) => setFinished(e.target.checked)} />
        Finished
      </label>
      <label>
        Comment
        <input value={comment} onChange={(e) => setComment(e.target.value)} />
      </label>
      <button onClick={handleSave}>Save</button>
      <button className="delete-button" onClick={handleDelete}>Delete</button>
    </div>
  );
}

export default EditShowForm;
