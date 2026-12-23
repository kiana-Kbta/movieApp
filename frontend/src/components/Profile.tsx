import { useEffect, useState } from "react";

type Props = {
  token: string;
};

function Profile({ token }: Props) {
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");

  useEffect(() => {
    async function loadProfile() {
      const res = await fetch("http://localhost:8000/profile", {
        headers: { Authorization: `Bearer ${token}` },
      });
      const data = await res.json();
      if (!res.ok) {
        alert(data.detail);
        return;
      }
      setUsername(data.username);
      setEmail(data.email);
    }
    loadProfile();
  }, [token]);

  async function handleSave() {
    const res = await fetch("http://localhost:8000/profile", {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ username, email }),
    });
    const data = await res.json();
    if (!res.ok) {
      alert(JSON.stringify(data.detail));
      return;
    }
    alert("Saved");
  }

  return (
    <div>
      <h2>Profile</h2>
      <input placeholder="username" value={username} onChange={(e) => setUsername(e.target.value)} />
      <input placeholder="email" value={email} onChange={(e) => setEmail(e.target.value)} />
      <button onClick={handleSave}>Save</button>
    </div>
  );
}

export default Profile;
