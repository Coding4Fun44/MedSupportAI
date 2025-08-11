import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import "bootstrap/dist/css/bootstrap.min.css";

const Chatbot = () => {
  const user = JSON.parse(localStorage.getItem("user"));
  const session_id = localStorage.getItem("sessionId");
  const [chat, setChat] = useState(null);
  const [userInput, setUserInput] = useState("");
  const [conversation, setConversation] = useState([]);
  const [loading, setLoading] = useState(false);
  const [editing, setEditing] = useState(false);
  const [newChatName, setNewChatName] = useState(null);
  const [predictions, setPredictions] = useState(null);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const getChat = async () => {
    const response = await fetch(
      `http://127.0.0.1:5000/get-chat/${session_id}`
    );
    const json = await response.json();

    if (!response.ok) {
      setError(json.error);
    } else {
      setChat(json);
    }
  };

  useEffect(() => {
    getChat();
  }, []);

  const handleEditToggle = () => {
    setEditing(true);
  };

  const handleSave = async (event) => {
    event.preventDefault();
    const name = { name: newChatName };

    const response = await fetch(
      `http://127.0.0.1:5000/update-name/${session_id}`,
      {
        method: "PATCH",
        body: JSON.stringify(name),
        headers: {
          "Content-Type": "application/json",
        },
      }
    );

    const json = await response.json();

    if (!response.ok) {
      setError(json.error);
    }

    if (response.ok) {
      setEditing(false);
      getChat();
    }
  };

  useEffect(() => {
    if (!user || !session_id) {
      navigate("/");
      return;
    }

    const fetchMessages = async () => {
      try {
        const response = await fetch(
          `http://127.0.0.1:5000/chat/messages/${session_id}`
        );
        const json = await response.json();
        if (Array.isArray(json)) {
          setConversation(json);
        } else {
          setError(json.error);
        }
      } catch (err) {
        console.error("Failed to fetch messages:", err);
      }
    };

    fetchMessages();
  }, [session_id]);

  const sendMessage = async () => {
    if (!userInput.trim()) return;

    const newUserMessage = { role: "user", parts: [{ text: userInput }] };
    setConversation((prev) => [...prev, newUserMessage]);
    setUserInput("");
    setLoading(true);

    try {
      const res = await fetch("http://127.0.0.1:5000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: session_id,
          user_id: user.id,
          message: userInput,
        }),
      });

      const data = await res.json();
      let fullReply = data.reply;
      const newBotMessage = { role: "model", parts: [{ text: fullReply }] };
      setConversation((prev) => [...prev, newBotMessage]);
      setPredictions(data.predictions || null);
    } catch (err) {
      console.error("Error sending message:", err);
    } finally {
      setLoading(false);
    }
  };

  const deleteChat = async () => {
    try {
      const response = await fetch(
        `http://127.0.0.1:5000/delete-chat/${session_id}`,
        {
          method: "POST",
        }
      );
      const json = await response.json();
      if (response) {
        localStorage.removeItem("sessionId");
        navigate(`/chats/${user.id}`);
      } else {
        alert("Failed to delete chat.");
      }
    } catch (err) {
      console.error("Error deleting chat:", err);
      alert("An error occurred while deleting the chat.");
    }
  };

  return (
    <div className="container mt-5">
      <div className="card shadow">
        <div className="card-header bg-primary text-white d-flex justify-content-between align-items-center">
          <div className="d-flex align-items-center gap-2">
            {editing ? (
              <>
                <input
                  className="form-control form-control-sm"
                  value={newChatName}
                  onChange={(e) => setNewChatName(e.target.value)}
                />
                <button className="btn btn-success btn-sm" onClick={handleSave}>
                  Save
                </button>
              </>
            ) : (
              <>
                <h4 className="mb-0">{chat?.name}</h4>
                <button
                  className="btn btn-light btn-sm"
                  onClick={handleEditToggle}
                >
                  Edit
                </button>
              </>
            )}
          </div>
          <button className="btn btn-danger btn-sm" onClick={deleteChat}>
            Delete Chat
          </button>
        </div>

        <div
          className="card-body"
          style={{ maxHeight: "400px", overflowY: "auto" }}
        >
          {conversation.map((msg, idx) => (
            <div key={idx} className="mb-3">
              <div
                className={`alert ${
                  msg.role === "user" ? "alert-secondary" : "alert-info"
                }`}
              >
                <strong>{msg.role === "user" ? "You" : "Sam"}:</strong>{" "}
                <span
                  dangerouslySetInnerHTML={{
                    __html: msg.parts[0].text.replace(/\n/g, "<br />"),
                  }}
                />
              </div>
            </div>
          ))}
          {loading && <div className="text-muted">Sam is typing...</div>}
        </div>

        <div className="card-footer d-flex">
          <input
            type="text"
            className="form-control me-2"
            placeholder="Describe your symptom..."
            value={userInput}
            onChange={(e) => setUserInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && sendMessage()}
          />
          <button className="btn btn-primary" onClick={sendMessage}>
            Send
          </button>
        </div>
      </div>
    </div>
  );
};

export default Chatbot;
