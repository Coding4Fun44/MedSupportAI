import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Login from "./pages/Login";
import Signup from "./pages/Signup";
import Home from "./pages/Home";
import Main from "./pages/Main";
import Navbar from "./components/Navbar";
import Survey from "./pages/Survey";
import Chatbot from "./pages/Chatbot";
import Chats from "./pages/Chats";
import { useEffect, useState } from "react";

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(
    localStorage.getItem("user") != null
  );
  console.log(isAuthenticated);

  return (
    <div className="App">
      <BrowserRouter>
        <div className="pages">
          <Navbar setIsAuthenticated={setIsAuthenticated} />
          <Routes>
            <Route
              path="/"
              element={isAuthenticated ? <Navigate to="/home" /> : <Main />}
            />
            <Route
              path="/home"
              element={!isAuthenticated ? <Navigate to="/" /> : <Home />}
            />
            <Route
              path="/login"
              element={<Login setIsAuthenticated={setIsAuthenticated} />}
            />
            <Route
              path="/signup"
              element={<Signup setIsAuthenticated={setIsAuthenticated} />}
            />
            <Route
              path="/survey"
              element={!isAuthenticated ? <Navigate to="/" /> : <Survey />}
            />
            <Route
              path="/chats/:user_id"
              element={!isAuthenticated ? <Navigate to="/" /> : <Chats />}
            />
            <Route
              path="/chat/:session_id"
              element={!isAuthenticated ? <Navigate to="/" /> : <Chatbot />}
            />
          </Routes>
        </div>
      </BrowserRouter>
    </div>
  );
}

export default App;
