import { useState } from "react";

  type Props = {
    onLogin: (token: string) => void;
  };

  function LoginForm({ onLogin }: Props) {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");

    async function handleLogin() {
      const res = await fetch("http://localhost:8000/login", {
        method: "POST",
        body: new URLSearchParams({ username: email, password: password }),
      });
      const data = await res.json();
      if (!res.ok) {
        alert(data.detail);
        return;
      }
      onLogin(data.access_token);
    }

    return (
      <div className="auth-form">
        <h2>Log in</h2>
        <input placeholder="email" value={email} onChange={(e) =>
  setEmail(e.target.value)} />
        <input placeholder="password" type="password" value={password}
  onChange={(e) => setPassword(e.target.value)} />
        <button onClick={handleLogin}>Login</button>
      </div>
    );
  }

  export default LoginForm;
