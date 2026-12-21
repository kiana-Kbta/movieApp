import { Link } from "react-router";
import TvmazeCredit from "./TvmazeCredit";

export type WatchlistItem = {
  seriesId: number;
  seriesName: string;
  imageUrl: string | null;
  finished: boolean;
  lastSeason: number | null;
  lastEpisode: number | null;
  seriesScore: number | null;
  seriesComment: string | null;
};

type Props = {
  shows: WatchlistItem[];
};

function Watchlist({ shows }: Props) {
  return (
    <>
      <ul className="shows">
        {shows.map((show) => (
          <li key={show.seriesId}>
            <Link to={`/shows/${show.seriesId}`}>
              {show.imageUrl && <img src={show.imageUrl} alt={show.seriesName} />}
              <strong>{show.seriesName}</strong>
            </Link>
            <br />
            <small>
              ⭐ {show.seriesScore}
              <br />
              Season {show.lastSeason}, Episode {show.lastEpisode}
            </small>
          </li>
        ))}
      </ul>
      <TvmazeCredit />
    </>
  );
}

export default Watchlist;
