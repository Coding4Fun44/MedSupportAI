import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useNavigate } from "react-router-dom";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Label,
  CartesianGrid,
} from "recharts";

const Home = () => {
  const user = JSON.parse(localStorage.getItem("user"));
  const [frequencies, setFrequencies] = useState(null);
  const [diseases, setDiseases] = useState(null);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const getFrequencies = async () => {
    const response = await fetch("http://127.0.0.1:5000/symptom-frequencies", {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
      },
    });
    const json = await response.json();

    if (!response.ok) {
      setError(json.error);
    }

    if (response.ok) {
      setFrequencies(json);
    }
  };

  const getDiseases = async () => {
    const response = await fetch("http://127.0.0.1:5000/disease-frequencies", {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
      },
    });
    const json = await response.json();

    if (!response.ok) {
      setError(json.error);
    }

    if (response.ok) {
      setDiseases(json);
    }
  };

  const chatbot = () => {
    navigate(`/chats/${user.id}`);
  };

  useEffect(() => {
    getFrequencies();
  }, []);

  useEffect(() => {
    getDiseases();
  }, []);

  return (
    <div className="main">
      <div className="container">
        <div className="top-container">
          <h1 className="Welcome">Welcome, {user.user}!</h1>
        </div>
      </div>
      <h2>Most Reported Symptoms</h2>
      {error && <p style={{ color: "red" }}>{error}</p>}
      {frequencies ? (
        (() => {
          const frequencyMaxCount = Math.max(
            ...frequencies.map((item) => item.count)
          );
          const frequencyYAxisTicks = Array.from(
            { length: frequencyMaxCount + 1 },
            (_, i) => i
          );
          return (
            <ResponsiveContainer width="100%" height={400}>
              <BarChart data={frequencies}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="symptom">
                  <Label value="Symptom" offset={-10} position="insideBottom" />
                </XAxis>
                <YAxis ticks={frequencyYAxisTicks}>
                  <Label value="Frequency" angle={-90} position="insideLeft" />
                </YAxis>
                <Tooltip />
                <Bar dataKey="count" fill="#82ca9d" />
              </BarChart>
            </ResponsiveContainer>
          );
        })()
      ) : (
        <p>Loading chart...</p>
      )}
      <h2>Most Predicted Diseases</h2>
      {error && <p style={{ color: "red" }}>{error}</p>}
      {diseases ? (
        (() => {
          const diseasesMaxCount = Math.max(
            ...diseases.map((item) => item.count)
          );
          const diseasesYAxisTicks = Array.from(
            { length: diseasesMaxCount + 1 },
            (_, i) => i
          );
          return (
            <ResponsiveContainer width="100%" height={400}>
              <BarChart data={diseases}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="disease">
                  <Label value="Disease" offset={-10} position="insideBottom" />
                </XAxis>
                <YAxis ticks={diseasesYAxisTicks}>
                  <Label value="Frequency" angle={-90} position="insideLeft" />
                </YAxis>
                <Tooltip />
                <Bar dataKey="count" fill="#82ca9d" />
              </BarChart>
            </ResponsiveContainer>
          );
        })()
      ) : (
        <p>Loading chart...</p>
      )}
      <button type="button" className="btn btn-primary" onClick={chatbot}>
        Symptoms Chatbot
      </button>
    </div>
  );
};

export default Home;
