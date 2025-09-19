import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Authentication from './pages/Authentication';
import GenerateDesign from './pages/GenerateDesign';
import NavBarElement from './pages/NavBar';
import RegisterForm from './components/RegisterForm';
import Home from './pages/Home'; // Import the new Home component
import { useState } from 'react';


export default function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(true);

  const handleLogout = () => {
    localStorage.clear(); // Clear local storage on logout
    setIsLoggedIn(false);
  };

  return (
    <Router>
      <NavBarElement isLoggedIn={isLoggedIn} handleLogout={handleLogout} />
      <Routes>
        <Route path="/" element={<Authentication setIsLoggedIn={setIsLoggedIn} />} />
        <Route path='/register' element={<RegisterForm setIsLoggedIn={setIsLoggedIn} /> } />
        {isLoggedIn ? (   
          <>
            <Route path="/home" element={<Home />} />
            <Route path="/generate" element={<GenerateDesign />} />
          </>
        ) : (
          <Route path="*" element={<Navigate to="/" replace />} />
        )}
      </Routes>
    </Router>
  );
}
