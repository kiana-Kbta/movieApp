import { useState } from "react";
import { Link } from "react-router";
import { cleanNumber } from "../cleanNumber";
import TvmazeCredit from "./TvmazeCredit";
import type { WatchlistItem } from "./Watchlist";

type TvmazeShow = {
  id: number;
  name: string;
  premiered: string | null;
  image: { medium: string } | null;
};

type Props = {
  shows: WatchlistItem[];
  token: string;
  onAdded: () => void;
};

function AddShowForm({ shows, token, onAdded }: Props) {
  const [title, setTitle] = useState("");
  const [score, setScore] = useState("0");
  const [finished, setFinished] = useState(false);
  const [season, setSeason] = useState("1");
  const [episode, setEpisode] = useState("1");
  const [comment, setComment] = useState("");
  const [search, setSearch] = useState("");
  const [results, setResults] = useState<TvmazeShow[] | null>(null);

  async function handleSearch() {
    const res = await fetch(`https://api.tvmaze.com/search/shows?q=${encodeURIComponent(search)}`);
    if (!res.ok) {
      alert("Search failed, try again");
      return;
    }
    const data: { show: TvmazeShow }[] = await res.json();
    setResults(data.map((item) => item.show));
    setTitle("");
  }

  function handlePick(show: TvmazeShow) {
    setTitle(show.name);
    setResults(null);
  }

  async function handleAdd() {
    const res = await fetch("http://localhost:8000/series", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        title,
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
    setTitle("");
    setScore("0");
    setFinished(false);
    setSeason("1");
    setEpisode("1");
    setComment("");
    onAdded();
  }

  const existing = shows.find((show) => show.seriesName.toLowerCase() === title.toLowerCase());

  return (
    <div>
      <h2>Add a show</h2>
      <form role="search" onSubmit={(e) => { e.preventDefault(); handleSearch(); }}>
        <input type="search" placeholder="Search for a show" value={search} onChange={(e) => setSearch(e.target.value)} />
        <button type="submit" disabled={search === ""}>Search</button>
      </form>

      {results?.length === 0 && <p>Nothing found. Check the spelling, or try without "the".</p>}
      <div className="results">
        {results?.map((show) => (
          <button key={show.id} className="secondary outline" onClick={() => handlePick(show)}>
            {show.image && <img src={show.image.medium} alt="" />}
            {show.name} {show.premiered && `(${show.premiered.slice(0, 4)})`}
          </button>
        ))}
      </div>

      {existing && (
        <p>{title} is already in your list. <Link to={`/shows/${existing.seriesId}`}>Edit it</Link></p>
      )}

      {title && !existing && (
        <>
          <h3>{title}</h3>
          <label>
            Score
            <input type="number" min={0} max={10} value={score} onChange={(e) => setScore(cleanNumber(e.target.value, 10))} />
          </label>
          <label>
            <input type="checkbox" checked={finished} onChange={(e) => setFinished(e.target.checked)} />
            Finished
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
            Comment
            <input value={comment} onChange={(e) => setComment(e.target.value)} />
          </label>
          <button onClick={handleAdd}>Add</button>
        </>
      )}
      <TvmazeCredit />
    </div>
  );
}

export default AddShowForm;
