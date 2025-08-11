import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

const Chats = () => {
  const user = JSON.parse(localStorage.getItem("user"));
  const [chats, setChats] = useState([]);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const getChats = async () => {
    const response = await fetch(
      `http://127.0.0.1:5000/all-chats?user_id=${user.id}`
    );
    const json = await response.json();

    if (!response.ok) {
      setError(json.error);
    } else {
      setChats(json);
    }
  };

  const newChat = async () => {
    const response = await fetch("http://127.0.0.1:5000/new-chat", {
      method: "POST",
      body: JSON.stringify({ user_id: user.id }),
      headers: {
        "Content-Type": "application/json",
      },
    });

    const json = await response.json();

    if (!response.ok) {
      setError(json.error);
    } else {
      localStorage.setItem("sessionId", json.session_id);
      navigate(`/chat/${json.session_id}`);
    }
  };

  useEffect(() => {
    getChats();
  }, []);

  return (
    <div className="container mt-4">
      <h2 className="mb-4">Your Chat Sessions</h2>

      {error && <div className="alert alert-danger">{error}</div>}

      {chats.length === 0 ? (
        <p>No chats found.</p>
      ) : (
        <div className="list-group">
          {chats.map((chat, index) => (
            <div
              key={chat.session_id}
              className="list-group-item d-flex justify-content-between align-items-center"
            >
              <Link
                to={`/chat/${chat.session_id}`}
                className="text-decoration-none text-dark flex-grow-1"
                onClick={() =>
                  localStorage.setItem("sessionId", chat.session_id)
                }
              >
                <strong>{chat.name}</strong>
                <br />
                <small className="text-muted">
                  {chat.created_at || "No timestamp"}
                </small>
              </Link>
            </div>
          ))}
        </div>
      )}

      <button type="button" className="btn btn-primary mt-4" onClick={newChat}>
        New Chat
      </button>
    </div>
  );
};

export default Chats;
