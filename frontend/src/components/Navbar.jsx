import { Link } from "react-router-dom";
import './Navbar.css';

const Navbar = ({ isLoggedIn, handleLogout }) => {
  return (
    <nav className="nav-navbar nav-navbar-text">
      <div className="nav-navbar-text">InteriorAI</div>
      <div className="nav-navbar-text">
        {isLoggedIn ? (
          <>
            <Link to="/home" className="nav-navbar-text">Home</Link>
            <Link to="/generate" className="nav-navbar-text">Generate Design</Link>
            <Link to="/" onClick={handleLogout} className="nav-navbar-text">Logout</Link>
          </>
        ) : (
          <>
            <Link to="/" className="nav-navbar-text">Login</Link>
            <Link to="/register" className="nav-navbar-text">Register</Link>
          </>
        )}
      </div>
    </nav>
  );
};

export default Navbar;
