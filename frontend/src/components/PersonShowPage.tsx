import { useLocation } from "react-router";
import Poster from "./Poster";
import TvmazeCredit from "./TvmazeCredit";
import type { WatchlistItem } from "./Watchlist";

function PersonShowPage() {
  const show: WatchlistItem | undefined = useLocation().state?.show;   //sent by the link in Watchlist

  if (!show) {
    return <p>Show not found</p>;
  }

  return (
    <>
      <div className="show-page">
        <Poster name={show.seriesName} imageUrl={show.imageUrl} />
        <div>
          <h2>{show.seriesName}</h2>
          <p><strong>Score:</strong> {show.seriesScore} / 10</p>
          <p><strong>Last season watched:</strong> {show.lastSeason}</p>
          <p><strong>Last episode watched:</strong> {show.lastEpisode}</p>
          <p><strong>Finished:</strong> {show.finished ? "Yes" : "No"}</p>
          <p className="comment"><strong>Comment:</strong> {show.seriesComment || "No comment"}</p>
        </div>
      </div>
      <TvmazeCredit />
    </>
  );
}

export default PersonShowPage;
