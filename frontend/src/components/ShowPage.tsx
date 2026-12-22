import { useParams } from "react-router";
import AskBox from "./AskBox";
import EditShowForm from "./EditShowForm";
import TvmazeCredit from "./TvmazeCredit";
import { type WatchlistItem } from "./Watchlist";

type Props = {
  shows: WatchlistItem[];
  token: string;
  onSaved: () => void;
};

function ShowPage({ shows, token, onSaved }: Props) {
  const { id } = useParams();
  const show = shows.find((s) => s.seriesId === Number(id));

  if (!show) {
    return <p>Show not found</p>;
  }

  return (
    <>
      <div className="show-page">
        <div>
          {show.imageUrl && <img src={show.imageUrl} alt={show.seriesName} />}
        </div>
        <EditShowForm show={show} token={token} onSaved={onSaved} />
      </div>
      <AskBox showName={show.seriesName} token={token} />
      <TvmazeCredit />
    </>
  );
}

export default ShowPage;
