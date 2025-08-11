import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

const Survey = () => {
  const [gender, setGender] = useState("");
  const [age, setAge] = useState(null);
  const [hypertension, setHypertension] = useState("");
  const [heartDisease, setHeartDisease] = useState("");
  const [smokingStatus, setSmokingStatus] = useState("");
  const [bmi, setBmi] = useState(null);
  const [hb1ac, setHb1ac] = useState(null);
  const [bloodGlucoseLevel, setBloodGlucoseLevel] = useState(null);
  const [everMarried, setEverMarried] = useState("");
  const [workType, setWorkType] = useState("");
  const [residenceType, setResidenceType] = useState("");
  const [predictions, setPredictions] = useState(null);

  function findDiabetesSpecialist() {
    const query = "diabetes specialist clinic near me";
    const url = `https://www.google.com/maps/search/${encodeURIComponent(
      query
    )}`;
    window.open(url, "_blank");
  }

  function findStrokeSpecialist() {
    const query = "stroke specialist clinic near me";
    const url = `https://www.google.com/maps/search/${encodeURIComponent(
      query
    )}`;
    window.open(url, "_blank");
  }

  const handleCalculate = async (e) => {
    e.preventDefault();

    const data = {
      gender: gender,
      age: Number(age),
      hypertension: hypertension,
      heartDisease: heartDisease,
      smokingStatus: smokingStatus,
      bmi: parseFloat(bmi),
      hb1ac: parseFloat(hb1ac),
      bloodGlucoseLevel: parseFloat(bloodGlucoseLevel),
      everMarried: everMarried,
      workType: workType,
      residenceType: residenceType,
    };

    console.log(data);

    try {
      const response = await fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(data),
      });

      const result = await response.json();
      setPredictions(result);
    } catch (error) {
      console.error("Error:", error);
    }
  };

  return (
    <div className="container d-flex justify-content-center align-items-center min-vh-100">
      <div className="col-md-6">
        <form className="border p-4 shadow rounded bg-light">
          <h3 className="text-center mb-4">Predict Possible Health Issues</h3>

          <div className="mb-3">
            <label htmlFor="gender" className="form-label">
              Gender:
            </label>
            <select
              id="firstName"
              name="firstName"
              className="form-select"
              value={gender}
              onChange={(e) => setGender(e.target.value)}
            >
              <option value=""></option>
              <option value="Male">Male</option>
              <option value="Female">Female</option>
              <option value="Other">Other</option>
            </select>
          </div>

          <div className="mb-3">
            <label htmlFor="age" className="form-label">
              Age:
            </label>
            <input
              type="number"
              id="age"
              name="age"
              min="0"
              step="1"
              className="form-control"
              placeholder="Enter age"
              value={age}
              onChange={(event) => setAge(event.target.value)}
            />
          </div>

          <div className="mb-3">
            <label htmlFor="hypertension" className="form-label">
              Do you have hypertension?
            </label>
            <select
              id="hypertension"
              name="hypertension"
              className="form-select"
              value={hypertension}
              onChange={(e) => setHypertension(e.target.value)}
            >
              <option value=""></option>
              <option value="Yes">Yes</option>
              <option value="No">No</option>
            </select>
          </div>

          <div className="mb-3">
            <label htmlFor="hypertension" className="form-label">
              Do you have a heart disease?
            </label>
            <select
              id="heartDisease"
              name="heartDisease"
              className="form-select"
              value={heartDisease}
              onChange={(e) => setHeartDisease(e.target.value)}
            >
              <option value=""></option>
              <option value="Yes">Yes</option>
              <option value="No">No</option>
            </select>
          </div>

          <div className="mb-3">
            <label htmlFor="smokingStatus" className="form-label">
              Smoking History:
            </label>
            <select
              id="smokingStatus"
              name="smokingStatus"
              className="form-select"
              value={smokingStatus}
              onChange={(e) => setSmokingStatus(e.target.value)}
            >
              <option value=""></option>
              <option value="Formerly smoked">Formerly smoked</option>
              <option value="Never smoked">Never smoked</option>
              <option value="Currently smoke">Currently smoke</option>
            </select>
          </div>

          <div className="mb-3">
            <label htmlFor="bmi" className="form-label">
              BMI:
            </label>
            <input
              type="number"
              id="bmi"
              name="bmi"
              min="0"
              step="0.01"
              className="form-control"
              placeholder="Enter BMI"
              value={bmi}
              onChange={(event) => setBmi(event.target.value)}
            />
          </div>

          <div className="mb-3">
            <label htmlFor="hb1ac" className="form-label">
              HbA1c Level:
            </label>
            <input
              type="number"
              id="hb1ac"
              name="hb1ac"
              min="0"
              step="0.1"
              className="form-control"
              placeholder="Enter HbA1c level"
              value={hb1ac}
              onChange={(event) => setHb1ac(event.target.value)}
            />
          </div>

          <div className="mb-3">
            <label htmlFor="bloodGlucoseLevel" className="form-label">
              Blood Glucose Level:
            </label>
            <input
              type="number"
              id="bloodGlucoseLevel"
              name="bloodGlucoseLevel"
              min="0"
              step="1"
              className="form-control"
              placeholder="Enter blood glucose level"
              value={bloodGlucoseLevel}
              onChange={(event) => setBloodGlucoseLevel(event.target.value)}
            />
          </div>

          <div className="mb-3">
            <label htmlFor="everMarried" className="form-label">
              Have you ever married?
            </label>
            <select
              id="everMarried"
              name="everMarried"
              className="form-select"
              value={everMarried}
              onChange={(e) => setEverMarried(e.target.value)}
            >
              <option value=""></option>
              <option value="Yes">Yes</option>
              <option value="No">No</option>
            </select>
          </div>

          <div className="mb-3">
            <label htmlFor="workType" className="form-label">
              Work Status:
            </label>
            <select
              id="workType"
              name="workType"
              className="form-select"
              value={workType}
              onChange={(e) => setWorkType(e.target.value)}
            >
              <option value=""></option>
              <option value="Private">Private</option>
              <option value="Self-employed">Self-employed</option>
              <option value="Government job">Government job</option>
              <option value="Never worked">Never worked</option>
            </select>
          </div>

          <div className="mb-3">
            <label htmlFor="residenceType" className="form-label">
              Residence Type:
            </label>
            <select
              id="residenceType"
              name="residenceType"
              className="form-select"
              value={residenceType}
              onChange={(e) => setResidenceType(e.target.value)}
            >
              <option value=""></option>
              <option value="Rural">Rural</option>
              <option value="Urban">Urban</option>
            </select>
          </div>

          <div className="d-grid">
            <button
              type="button"
              className="btn btn-primary"
              onClick={handleCalculate}
            >
              Calculate
            </button>
          </div>

          {predictions && (
            <div>
              <h3>
                Chance of Diabetes: {predictions.diabetes_prediction}%
                {predictions.diabetes_prediction > 50 && (
                  <>
                    — You are at a high risk for diabetes.
                    <div className="d-grid">
                      <button
                        type="button"
                        className="btn btn-primary"
                        onClick={findDiabetesSpecialist}
                      >
                        Find a Diabetes Specialist near you
                      </button>
                    </div>
                  </>
                )}
              </h3>
              <h3>
                Chance of Stroke: {predictions.stroke_prediction}%
                {predictions.stroke_prediction > 50 && (
                  <>
                    — You are at a high risk for a stroke.
                    <div className="d-grid">
                      <button
                        type="button"
                        className="btn btn-primary"
                        onClick={findStrokeSpecialist}
                      >
                        Find a Stroke Specialist near you
                      </button>
                    </div>
                  </>
                )}
              </h3>
            </div>
          )}
        </form>
      </div>
    </div>
  );
};

export default Survey;
