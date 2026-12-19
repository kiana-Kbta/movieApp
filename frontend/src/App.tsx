import { useEffect, useState } from "react";
import LoginForm from "./components/LoginForm";
import AddShowForm from "./components/AddShowForm";
import Watchlist from "./components/Watchlist";

function App() {
  const [shows, setShows] = useState<string[]>([]);
  const [token, setToken] = useState(localStorage.getItem("token") ?? "");
    function handleLogin(newToken: string) {
        localStorage.setItem("token", newToken);
        setToken(newToken);
    }
    function handleLogout() {
        localStorage.removeItem("token");
        setToken("");
        setShows([]);
    }
async function handleLoadWatchlist() {
      const res = await fetch("http://localhost:8000/watchlist", {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.status === 401) {
          handleLogout();
          return;
      }
      const data = await res.json();
      if (!res.ok) {
          alert(data.detail);
          return;
        }
        setShows(data.map((item: { seriesName: string }) => item.seriesName));
    }
    useEffect(() => {
        if (token) {
            handleLoadWatchlist();
        }
    }, [token]);
  return (
    <div>
      <h1>Watch Companion</h1>
        <LoginForm onLogin={handleLogin} />
        <p>{token ? "Logged in ✅" : "Not logged in"}</p>
        {token && <button onClick={handleLogout}>Logout</button>}
        <AddShowForm token={token} onAdded={handleLoadWatchlist} />
        <Watchlist shows={shows} onLoad={handleLoadWatchlist} />
    </div>
  );
}
export default App;