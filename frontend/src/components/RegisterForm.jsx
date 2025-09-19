import { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import './RegisterForm.css'

export default function RegisterForm({setIsLoggedIn}) {
  const navigate = useNavigate();
  const [username, setUsername] = useState("")
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(false);
  const [errormessage, setErrorMessage] = useState("")

  const handleLogin = async (e) => {
    e.preventDefault();
    try {
      const response = await axios.post("http://localhost:8004/register", { username, email, password });
      // console.log(response.data.id, response.data.username, response.data.email, response.status)
      if (response.status === 200) { // Check response.data.status
        setError(false);
        localStorage.setItem("id", response.data.id);
        localStorage.setItem("username", response.data.username);
        setIsLoggedIn(true);
        navigate("/home");
      } else {
        setErrorMessage(response.data.message || "An unexpected error occurred.");
        setError(true);
      }
    } catch (error) {
      setErrorMessage(error.response?.data?.message || "Error while creating account.");
      setError(true);
    }
  };

  return (
    <div >
      {error && (
        <div className="register-error-model">
          {errormessage}
        </div>
      )}
      <div className="register-form-model">
        <div className="register-auth-form">
          <h2>
            Register New User
          </h2>
        </div>
        <form onSubmit={handleLogin} className="register-auth-form">
        <div>
            <label htmlFor="username" >
              User Name
            </label>
            <div >
              <input
                id="username"
                name="username"
                type="name"
                value={username}
                placeholder="User Name"
                onChange={(e) => setUsername(e.target.value)}
                required
                autoComplete="name"
                className="register-input-element"
              />
            </div>
          </div>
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
                className="register-input-element"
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
                className="register-input-element"
              />
            </div>
          </div>
          <div>
            <button
              type="submit"
              className="register-submit-button" 
            >
              Register
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
