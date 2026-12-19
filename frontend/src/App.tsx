import { useState } from "react";
import LoginForm from "./components/LoginForm";
import AddShowForm from "./components/AddShowForm";
import Watchlist from "./components/Watchlist";

function App() {
  const [shows, setShows] = useState<string[]>([]);
  const [token, setToken] = useState("");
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
  return (
    <div>
      <h1>Watch Companion</h1>
        <LoginForm onLogin={setToken} />
        <p>{token ? "Logged in ✅" : "Not logged in"}</p>
        <AddShowForm token={token} onAdded={handleLoadWatchlist} />
        <Watchlist shows={shows} onLoad={handleLoadWatchlist} />
    </div>
  );
}
export default App;