type Props = {
  name: string;
  imageUrl: string | null;
};

function Poster({ name, imageUrl }: Props) {
  return imageUrl ? <img src={imageUrl} alt={name} /> : <div className="no-poster">?</div>;
}

export default Poster;
