import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router";

type Person = {
  id: number;
  username: string;
};

type Props = {
  token: string;
};

function FindPeople({ token }: Props) {
  //the search is kept in the URL (/people?search=kia), so the results are still there when you go back
  const [searchParams, setSearchParams] = useSearchParams();
  const query = searchParams.get("search") ?? "";
  const [search, setSearch] = useState(query);
  const [people, setPeople] = useState<Person[] | null>(null);

  useEffect(() => {
    async function loadPeople() {
      const res = await fetch(`http://localhost:8000/users?search=${encodeURIComponent(query)}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      const data = await res.json();
      if (!res.ok) {
        alert(JSON.stringify(data.detail));
        return;
      }
      setPeople(data);
    }
    if (query) {
      loadPeople();
    }
  }, [query, token]);

  return (
    <div>
      <h2>Find people</h2>
      <form role="search" onSubmit={(e) => { e.preventDefault(); setSearchParams({ search }); }}>
        <input type="search" placeholder="Search by username" value={search} onChange={(e) => setSearch(e.target.value)} />
        <button type="submit" disabled={search === ""}>Search</button>
      </form>

      {people !== null && people.length === 0 && <p>No one found</p>}
      <div className="people">
        {people?.map((person) => (
          <Link key={person.id} to={`/people/${person.id}`} state={{ username: person.username }}>
            <span className="avatar">{person.username[0]}</span>
            {person.username}
          </Link>
        ))}
      </div>
    </div>
  );
}

export default FindPeople;
