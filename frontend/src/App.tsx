import { useState } from "react";
                                                                                                                                                    
function App() {
  const [title, setTitle] = useState("");
  const [shows, setShows] = useState<string[]>([]);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [token, setToken] = useState("");
  const [score, setScore] = useState(0);
  const [finished, setFinished] = useState(false);
  const [season, setSeason] = useState(1);
  const [episode, setEpisode] = useState(1);
  const [comment, setComment] = useState("");
async function handleLogin() {
      const res = await fetch("http://localhost:8000/login", {
        method: "POST",
        body: new URLSearchParams({ username: email, password: password }),
      });
      const data = await res.json();
      if (!res.ok) {
        alert(data.detail);
        return;
      }
      setToken(data.access_token);
    }
async function handleLoadWatchlist() {
      const res = await fetch("http://localhost:8000/watchlist", {
        headers: { Authorization: `Bearer ${token}` },
      });
      const data = await res.json();
      if (!res.ok) {
          alert(data.detail);
          return;
        }
        setShows(data.map((item: { seriesName: string }) => item.seriesName));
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
        handleLoadWatchlist()
    }
  return (
    <div>
      <h1>Watch Companion</h1>
      <input placeholder="email" value={email} onChange={(e) => setEmail(e.target.value)} />
      <input placeholder="password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
      <button onClick={handleLogin}>Login</button>
        <p>{token ? "Logged in ✅" : "Not logged in"}</p>
        <button onClick={handleLoadWatchlist}>Load watchlist</button>
      <h2>Add a show</h2>
        <input placeholder="title" value={title} onChange={(e) => setTitle(e.target.value)} />
        <input type="number" placeholder="score" value={score} onChange={(e) => setScore(Number(e.target.value))} />
        <label>
          <input type="checkbox" checked={finished} onChange={(e) => setFinished(e.target.checked)} />
          Finished
        </label>
        <input type="number" placeholder="season" value={season} onChange={(e) => setSeason(Number(e.target.value))} />
        <input type="number" placeholder="episode" value={episode} onChange={(e) => setEpisode(Number(e.target.value))} />
        <input placeholder="comment" value={comment} onChange={(e) => setComment(e.target.value)} />
        <button onClick={handleAdd}>Add</button>
        <ul>
          {shows.map((show) => (
            <li key={show}>{show}</li>
          ))}
        </ul>
    </div>
  );
}
export default App;