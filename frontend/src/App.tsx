import { useState } from "react";
                                                                                                                                                    
function App() {
  const [question, setQuestion] = useState("");
  const [shows, setShows] = useState<string[]>([]);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  function handleAdd() {
      setShows([...shows, question]);
      setQuestion("");
  }
  async function handleLogin() {
      const res = await fetch("http://localhost:8000/login", {
        method: "POST",
        body: new URLSearchParams({ username: email, password: password }),
      });
      const data = await res.json();
      console.log(res.status, data);
    }
  return (
    <div>
      <h1>Watch Companion</h1>
      <input placeholder="email" value={email} onChange={(e) => setEmail(e.target.value)} />
      <input placeholder="password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
      <button onClick={handleLogin}>Login</button>
      <input
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
      />
      <p>You typed: {question}</p>
        <button onClick={handleAdd}>Add</button>
        <ul>
          {shows.map((show) => (
            <li key={show}>{show}</li>
          ))}
        </ul>
    </div>
  );
}
export default App;