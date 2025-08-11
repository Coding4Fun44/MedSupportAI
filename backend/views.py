from datetime import datetime, timedelta
import pytz
from flask import Blueprint, render_template, request, flash, jsonify, redirect, url_for
from flask_login import login_required, current_user
from . import db
from backend.models import User, Symptom_data, Feedback, Disease_data, ChatMessage, ChatSession
from sqlalchemy import and_, func
from backend.training import diabetes_model, stroke_model, device, scaler_diabetes, scaler_stroke
import torch
views = Blueprint('views', __name__)
from flask_cors import CORS
from fuzzywuzzy import process
import nltk
nltk.download('wordnet')
nltk.download('omw-1.4')
nltk.download('punkt')
nltk.download('punkt_tab')
from nltk.corpus import wordnet as wn
from nltk.tokenize import word_tokenize
from backend.chatbot_training import training, combined
import requests
import json
import google.generativeai as genai
import os
import ast
import pandas as pd
import uuid
import threading
from flask import current_app

model, symptoms_only, diseases = training(combined)

API_KEY = "AIzaSyDXsWDntoQTL7nvhFewrgfK7jsJgvEVbs4"
API_URL = f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash-002:generateContent"

@views.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()

    gender_map = {'Male': 0, 'Female': 1, 'Other': 2}
    hypertension_map = {'No': 0, 'Yes': 1}
    heart_disease_map = {'No': 0, 'Yes': 1}
    ever_married_map = {'No': 0, 'Yes': 1}
    residence_type_map = {'Rural': 0, 'Urban': 1}
    work_type_map = {'Government job': 1, 'Never worked': 2, 'Private': 3, 'Self-employed': 4}
    smoking_status_map = {'Formerly smoked': 0, 'Never smoked': 1, 'Currently smoke': 2}
 
    gender = gender_map.get(data.get("gender"), -1)
    age = data.get("age")
    hypertension = hypertension_map.get(data.get("hypertension"), -1)
    heartDisease = heart_disease_map.get(data.get("heartDisease"), -1)
    smokingStatus = smoking_status_map.get(data.get("smokingStatus"), -1)
    bmi = data.get("bmi")
    hb1ac = data.get("hb1ac")
    bloodGlucoseLevel = data.get("bloodGlucoseLevel")
    everMarried = ever_married_map.get(data.get("everMarried"), -1)
    workType = work_type_map.get(data.get("workType"), -1)
    residenceType = residence_type_map.get(data.get("residenceType"), -1)

    diabetes_features = [
        gender,
        age,
        hypertension,
        heartDisease,
        smokingStatus,
        bmi,
        hb1ac,
        bloodGlucoseLevel
    ]

    stroke_features = [
        gender,
        age,
        hypertension,
        heartDisease,
        everMarried,
        workType,
        residenceType,
        bloodGlucoseLevel,
        bmi,
        smokingStatus,
    ]
    
    diabetes_features = scaler_diabetes.transform([diabetes_features])
    diabetes_tensor = torch.tensor([diabetes_features], dtype=torch.float32).to(device)
    diabetes_model.eval()
    diabetes_prediction = diabetes_model(diabetes_tensor)
    diabetes_chance = torch.sigmoid(diabetes_prediction)

    stroke_features = scaler_stroke.transform([stroke_features])
    stroke_tensor = torch.tensor([stroke_features], dtype=torch.float32).to(device)
    stroke_model.eval()
    stroke_prediction = stroke_model(stroke_tensor)
    stroke_chance = torch.sigmoid(stroke_prediction)

    diabetes_chance = round(diabetes_chance.item() * 100, 2)
    stroke_chance = round(stroke_chance.item() * 100, 2)
    
    return jsonify({
        "diabetes_prediction": diabetes_chance,
        "stroke_prediction": stroke_chance
    })


def get_synonyms(word):
    synonyms = set()
    for syn in wn.synsets(word):
        for lemma in syn.lemmas():
            synonyms.add(lemma.name().lower().replace("_", " "))
    return synonyms


def map_to_dataset_symptoms(user_input, dataset_symptoms):
    tokens = word_tokenize(user_input.lower())
    mapped = set()

    for token in tokens:
        token_synonyms = get_synonyms(token)
        for symptom in dataset_symptoms:
            if symptom.lower() == token:
                mapped.add(symptom)
            elif symptom.lower() in token_synonyms:
                mapped.add(symptom)
    
    return mapped

def symptoms_to_vector(user_symptoms, all_symptoms):
    return [1 if symptom in user_symptoms else 0 for symptom in all_symptoms]

def chatbot_predict(symptoms):

    synonyms = map_to_dataset_symptoms(symptoms, symptoms_only)

    features = symptoms_to_vector(synonyms, symptoms_only)

    tensor = torch.tensor([features], dtype=torch.float32).to(device)

    model.eval()
    logits = model(tensor)
    probs = torch.softmax(logits, dim=1)
    top_probs, top_indices = torch.topk(probs, k=3, dim=1)

    results = []
    for i in range(3):
        class_index = top_indices[0][i].item()
        probability = top_probs[0][i].item()
        class_name = diseases[class_index]
        results.append({
            "disease": class_name,
            "probability": round(probability * 100, 2)
        })

    return results

genai.configure(api_key=API_KEY)

gemModel = genai.GenerativeModel(
    'gemini-1.5-flash-002',
    system_instruction=(
        "You are a medical intake assistant.\n"
        "When the user responds with symptoms like 'I feel dizzy and tired', "
        "extract only the symptoms they say they *have*, not what they *don’t* have.\n"
        "Keep multi-word symptoms like 'stuffy nose' or 'chest pain' together.\n"
        "If the user greets you (e.g., says 'Hi' or 'Hello'), respond politely and ask them to describe any symptoms they are experiencing.\n"
        "If they say 'Thanks', 'Thank you', or something similar, acknowledge it politely and continue asking if they have any other symptoms."
        "Ask: 'Are you having any other symptoms?' until the user says 'No' or 'That’s all'.\n"
        "Then respond with the list of symptoms in an array like ['headache', 'stuffy nose']. Respond with ONLY the array.\n"
        "Then if they say what the correct disease was after that, then respond with the disease they stated between two lines like this: |FLU|.\n"
        "If the user says something unrelated (not a greeting, symptom, or polite reply), respond with: 'Sorry, I can only help with symptoms.'"
    )
)

chats = {}
feedback_id = 0

@views.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    session_id = data.get("session_id")
    user_message = data.get("message", "")
    user_id = data.get("user_id")

    if not session_id or not user_id:
        return jsonify({"error": "session_id and user_id are required"}), 400

    if session_id not in chats:
        chats[session_id] = {
            "chat_session": gemModel.start_chat(),
            "feedback_id": None
        }

    # Ensure chat session is in DB
    chat_session_db = ChatSession.query.filter_by(session_id=session_id).first()
    if not chat_session_db:
        add_chat_session(session_id, user_id)

    # Save user message
    save_message(session_id, "user", user_message)

    chat_session = chats[session_id]["chat_session"]
    response = chat_session.send_message(user_message)
    reply = response.text.strip()

    # Save bot reply
    save_message(session_id, "bot", reply)

    # Handle symptom list
    if reply.startswith("["):
        try:
            symptom_list = ast.literal_eval(reply)
            update_symptoms_data(symptom_list, user_id)
            predictions = chatbot_predict(" ".join(symptom_list))

            last_message = (
                ChatMessage.query
                .filter_by(session_id=session_id)
                .order_by(ChatMessage.id.desc())
                .first()
            )

            db.session.delete(last_message)
            db.session.commit()

            follow_up = "Would you like to find specialists for any of the predictions?"
            
            reply = "Thanks. I’ll now process your symptoms.<br /><br /><b>Here are my predictions:</b><br />"
            for idx, p in enumerate(predictions):
                reply += f"{idx + 1}. {p['disease']} (Probability: {round(p['probability'], 2)}%)<br />"

            reply += (
                "<br /><b>Note:</b> These are only predictions. Please consult with a healthcare professional "
                "for proper diagnosis and treatment.<br /><br />"
                f"{follow_up}"
            )

            save_message(session_id, "bot", reply)
            print(predictions)
            update_disease_data(predictions, user_id)
            fid = create_feedback(symptom_list)
            chats[session_id]["feedback_id"] = fid
        except Exception as e:
            print("Failed to parse symptoms array:", e)

    # Handle follow-up feedback correction
    elif reply.startswith("|") and reply.endswith("|"):
        try:
            correct_disease = reply.strip("|").strip()
            fid = chats[session_id].get("feedback_id")
            if fid:
                update_feedback(correct_disease, fid)
                threading.Thread(target=handle_training, args=(fid, symptoms_only, current_app._get_current_object())).start()
            last_message = (
                ChatMessage.query
                .filter_by(session_id=session_id)
                .order_by(ChatMessage.id.desc())
                .first()
            )
            db.session.delete(last_message)
            db.session.commit()

            reply = "Thank you for providing the correct disease! I will use your response to improve my accuracy for future predictions."
            save_message(session_id, "bot", reply)
        except Exception as e:
            print("Failed to parse disease:", e)

    return jsonify({"reply": reply})



def update_symptoms_data(symptom_list, user_id):
    for symptom in symptom_list:
        symptom_data = Symptom_data(user_id=user_id, symptom=symptom, reported_at=datetime.now())
        db.session.add(symptom_data)
    db.session.commit()

def get_symptom_frequencies():
    results = (
        db.session.query(Symptom_data.symptom, func.count(Symptom_data.symptom))
        .group_by(Symptom_data.symptom)
        .order_by(func.count(Symptom_data.symptom).desc())
        .limit(5)
        .all()
    )

    return [{"symptom": r[0], "count": r[1]} for r in results]

@views.route('/symptom-frequencies')
def symptom_frequencies():
    frequencies = get_symptom_frequencies()
    return jsonify(frequencies)

def update_disease_data(predictions, user_id):
    for prediction in predictions:
        disease_data = Disease_data(user_id=user_id, disease=prediction['disease'], reported_at=datetime.now())
        db.session.add(disease_data)
    db.session.commit()

def get_disease_frequencies():
    results = (
        db.session.query(Disease_data.disease, func.count(Disease_data.disease))
        .group_by(Disease_data.disease)
        .order_by(func.count(Disease_data.disease).desc())
        .limit(5)
        .all()
    )

    return [{"disease": r[0], "count": r[1]} for r in results]

@views.route('/disease-frequencies')
def disease_frequencies():
    frequencies = get_disease_frequencies()
    return jsonify(frequencies)

def create_feedback(symptom_list):
    feedback = Feedback(symptoms=symptom_list)
    db.session.add(feedback)
    db.session.commit()
    return feedback.id

def update_feedback(disease, feedback_id):
    feedback = Feedback.query.filter_by(id=feedback_id).first()
    feedback.disease = disease
    db.session.commit()

def train_model_after_feedback(feedback_id, all_symptoms):
    feedback = Feedback.query.filter_by(id=feedback_id).first()

    feedback_dict = {
        "symptoms": feedback.symptoms,
        "symptoms_mapped": feedback.symptoms_mapped,
        "disease": feedback.disease
    }

    symptom_vector, disease = feedback_final(feedback_dict, all_symptoms)

    new_row = dict(zip(all_symptoms, symptom_vector))
    new_row["disease"] = disease

    new_row_df = pd.DataFrame([new_row])
    print(new_row_df.columns.duplicated().any())

    combined2 = pd.concat([combined, new_row_df], ignore_index=True)

    training(combined2)

    db.session.commit()

def handle_training(fid, symptoms_only, app):
    with app.app_context():
        train_model_after_feedback(fid, symptoms_only)

def feedback_final(feedback_dict, all_symptoms):
    correct_disease = feedback_dict.get("disease", "unknown")

    raw_symptoms = feedback_dict.get("symptoms", [])

    user_input_str = " ".join(raw_symptoms)

    disease_synonyms = get_synonyms(correct_disease)

    final_disease = correct_disease

    for disease in diseases:
        if disease.lower() in disease_synonyms or disease.lower() == correct_disease.lower():
            final_disease = disease
            break

    matched_symptoms = map_to_dataset_symptoms(user_input_str, all_symptoms)

    symptom_vector = symptoms_to_vector(matched_symptoms, all_symptoms)

    return symptom_vector, final_disease

@views.route('/new-chat', methods=['POST'])
def new_chat():
    user_id = request.json.get("user_id")
    session_id = str(uuid.uuid4())
    add_chat_session(session_id, user_id)
    welcome_message(session_id)
    return jsonify({"session_id": session_id})

def add_chat_session(session_id, user_id):
    session = ChatSession(session_id=session_id, user_id=user_id, created_at=datetime.now())
    db.session.add(session)
    db.session.commit()

def welcome_message(session_id):
    message = ChatMessage(
        session_id=session_id,
        sender='bot',
        message='Hello, my name is Sam! What symptoms can I check for you?'
    )
    db.session.add(message)
    db.session.commit()

def save_message(session_id, sender, message):
    message = ChatMessage(session_id=session_id, sender=sender, message=message)
    db.session.add(message)
    db.session.commit()

@views.route('/all-chats', methods=['GET'])
def get_chats():
    user_id = request.args.get("user_id")

    chat_sessions = ChatSession.query.filter_by(user_id=user_id).all()

    chat_data = []
    for session in chat_sessions:
        chat_data.append({
            "session_id": session.session_id,
            "created_at": session.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "name": session.name
        })

    return jsonify(chat_data)
    
@views.route('/chat/messages/<session_id>', methods=['GET'])
def get_chat_messages(session_id):
    messages = ChatMessage.query.filter_by(session_id=session_id).all()
    result = [
        {"role": msg.sender, "parts": [{"text": msg.message}]}
        for msg in messages
    ]
    return jsonify(result)

@views.route('/delete-chat/<session_id>', methods=['POST'])
def remove_chat(session_id):
    ChatMessage.query.filter_by(session_id=session_id).delete()
    chat = ChatSession.query.filter_by(session_id=session_id).first()
    if chat:
        db.session.delete(chat)
    db.session.commit()
    return jsonify({"success": True, "message": "Chat deleted successfully"})


@views.route('/update-name/<session_id>', methods=['PATCH'])
def update_name(session_id):
    data = request.get_json()
    name = data.get("name")
    chat = ChatSession.query.filter_by(session_id=session_id).first()
    chat.name = name
    db.session.commit()
    return jsonify({"success": True, "message": "Chat name updated successfully"})

@views.route('/get-chat/<session_id>', methods=['GET'])
def get_chat(session_id):
    chat = ChatSession.query.filter_by(session_id=session_id).first()
    chat_dict = {
        "id": chat.id,
        "name": chat.name,
        "session_id": chat.session_id,
        "user_id": None,
        "created_at": chat.created_at,
    }
    return jsonify(chat_dict)
