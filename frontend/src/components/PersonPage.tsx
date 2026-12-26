import { useEffect, useState } from "react";
import { useLocation, useParams } from "react-router";
import Watchlist, { type WatchlistItem } from "./Watchlist";

type Props = {
  token: string;
};

function PersonPage({ token }: Props) {
  const { id } = useParams();
  const username = useLocation().state?.username;   //sent by the link on the Find people page
  const [shows, setShows] = useState<WatchlistItem[] | null>(null);

  useEffect(() => {
    async function loadShows() {
      const res = await fetch(`http://localhost:8000/users/${id}/watchlist`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      const data = await res.json();
      if (!res.ok) {
        alert(JSON.stringify(data.detail));
        return;
      }
      setShows(data);
    }
    loadShows();
  }, [id, token]);

  return (
    <>
      <h2>{username ? `${username}'s shows` : "Shows"}</h2>
      {shows !== null && (shows.length === 0 ? <p>No shows yet</p> : <Watchlist shows={shows} basePath={`/people/${id}/shows`} />)}
    </>
  );
}

export default PersonPage;
