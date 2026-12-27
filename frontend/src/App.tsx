import { useEffect, useState } from "react";
import { Link, Route, Routes } from "react-router";
import LoginForm from "./components/LoginForm";
import RegisterForm from "./components/RegisterForm";
import AddShowForm from "./components/AddShowForm";
import Profile from "./components/Profile";
import FindPeople from "./components/FindPeople";
import PersonPage from "./components/PersonPage";
import PersonShowPage from "./components/PersonShowPage";
import ShowPage from "./components/ShowPage";
import Watchlist, { type WatchlistItem } from "./components/Watchlist";

function App() {
  const [shows, setShows] = useState<WatchlistItem[]>([]);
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
        setShows(data);
    }
    useEffect(() => {
        if (token) {
            handleLoadWatchlist();
        }
    }, [token]);
    if (!token) {
        return (
            <div className="container">
                <h1>Watch Companion</h1>
                <Routes>
                    <Route path="/register" element={
                        <>
                            <RegisterForm />
                            <p>Already have an account? <Link to="/">Log in</Link></p>
                        </>
                    } />
                    <Route path="*" element={
                        <>
                            <LoginForm onLogin={handleLogin} />
                            <p>New here? <Link to="/register">Create an account</Link></p>
                        </>
                    } />
                </Routes>
            </div>
        );
    }
  return (
    <div className="container">
        <nav>
          <ul>
            <li><strong>Watch Companion</strong></li>
          </ul>
          <ul>
            <li><Link to="/">My shows</Link></li>
            <li><Link to="/add">Add a show</Link></li>
            <li><Link to="/people">Find people</Link></li>
            <li><Link to="/profile">Profile</Link></li>
            <li><button className="secondary" onClick={handleLogout}>Logout</button></li>
          </ul>
        </nav>
        <Routes>
          <Route path="/" element={<Watchlist shows={shows} />} />
          <Route path="/add" element={<AddShowForm shows={shows} token={token} onAdded={handleLoadWatchlist} />} />
          <Route path="/people" element={<FindPeople token={token} />} />
          <Route path="/people/:id" element={<PersonPage token={token} />} />
          <Route path="/people/:id/shows/:seriesId" element={<PersonShowPage />} />
          <Route path="/profile" element={<Profile token={token} />} />
          <Route path="/shows/:id" element={<ShowPage shows={shows} token={token} onSaved={handleLoadWatchlist} />} />
        </Routes>
    </div>
  );
}
export default App;