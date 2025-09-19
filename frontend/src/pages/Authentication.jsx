import { useEffect } from "react";
import { useNavigate } from "react-router-dom";
import AuthForm from "../components/AuthForm";

export default function Authentication({ setIsLoggedIn }) {
  const navigate = useNavigate();

  const handleLoginSuccess = () => {
    setIsLoggedIn(true);
    navigate('/home'); // Redirect to /home after login
  };

  return (
    <div>
      <AuthForm setIsLoggedIn={handleLoginSuccess} />
    </div>
  );
}
