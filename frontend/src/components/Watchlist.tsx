type Props = {
  shows: string[];
  onLoad: () => void;
};

function Watchlist({ shows, onLoad }: Props) {
  return (
    <div>
      <button onClick={onLoad}>Load watchlist</button>
      <ul>
        {shows.map((show) => (
          <li key={show}>{show}</li>
        ))}
      </ul>
    </div>
  );
}

export default Watchlist;
