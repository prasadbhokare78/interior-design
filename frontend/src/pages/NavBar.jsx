import Navbar from "../components/Navbar";

export default function NavBarElement({ isLoggedIn, handleLogout}) {
  return (
    <div >
      <Navbar isLoggedIn={isLoggedIn} handleLogout={handleLogout} />
    </div>
  );
}
