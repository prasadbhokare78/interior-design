import { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import './AuthForm.css'

export default function AuthForm({ setIsLoggedIn}) {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    try {
      const response = await axios.post("http://localhost:8004/login", { email, password });
      if (response.data.status_code === 200) { // Check response.data.status_code
        setError(false);
        localStorage.setItem("id", response.data.id); // Save token in local storage
        localStorage.setItem("username", response.data.username);
        setIsLoggedIn(true)
        navigate("/home");
      } else {
        setError(true);
      }
    } catch (error) {
      setError(true);
    }
  };

  return (
    <div >
      {error && (
        <div className="login-error-model">
          Invalid credentials. Please try again.
        </div>
      )}
      <div className="login-form-model">
        <div className="login-auth-form">
          <h2>
            Sign in to your account
          </h2>
        </div>
        <form onSubmit={handleLogin} className="login-auth-form">
          <div>
            <label htmlFor="email" >
              Email address
            </label>
            <div >
              <input
                id="email"
                name="email"
                type="email"
                value={email}
                placeholder="Email"
                onChange={(e) => setEmail(e.target.value)}
                required
                autoComplete="email"
                className="login-input-element"
              />
            </div>
          </div>
          <div>
            <label htmlFor="password" >
              Password
            </label>
            <div >
              <input
                id="password"
                name="password"
                type="password"
                placeholder="Password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                autoComplete="current-password"
                className="login-input-element"
              />
            </div>
          </div>
          <div>
            <button
              type="submit"
              className="login-submit-button" 
            >
              Sign in
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
