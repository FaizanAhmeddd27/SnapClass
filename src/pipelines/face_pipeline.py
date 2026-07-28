import dlib
import numpy as np  
import face_recognition_models
import streamlit as st 
import json
from scipy.spatial.distance import cosine

from src.database.db import get_all_students

@st.cache_resource
def load_dlib_models():
    """Load dlib detection, landmark prediction, and face recognition models."""
    detector = dlib.get_frontal_face_detector()
    sp = dlib.shape_predictor(face_recognition_models.pose_predictor_model_location())
    facerec = dlib.face_recognition_model_v1(face_recognition_models.face_recognition_model_location())
    return detector, sp, facerec


def get_face_embeddings(image_np):
    """Compute face embeddings (128-dimensional vector) using dlib."""
    detector, sp, facerec = load_dlib_models()
    faces = detector(image_np, 1)
  
    encodings = []
    for face in faces:
        shape = sp(image_np, face)
        face_descriptor = facerec.compute_face_descriptor(image_np, shape, 1)
        encodings.append(np.array(face_descriptor))
        
    return encodings 


def recognize_face(image_np):
    """Recognize student from a face image using cosine similarity.
    
    Returns the student_id if recognized, else None.
    """
    encodings = get_face_embeddings(image_np)
    if not encodings:
        return None

    face_encoding = encodings[0]
    student_db = get_all_students()

    if not student_db:
        return None

    best_match_id = None
    best_distance = float('inf')

    for student in student_db:
        # FIXED: column is 'face_embedding' (singular), not 'face_embeddings'
        emb_data = student.get("face_embedding")
        if not emb_data:
            continue

        if isinstance(emb_data, str):
            try:
                stored_emb = json.loads(emb_data)
            except Exception:
                continue
        else:
            stored_emb = emb_data

        stored_emb = np.array(stored_emb)
        distance = cosine(face_encoding, stored_emb)

        if distance < best_distance:
            best_distance = distance
            best_match_id = student.get("student_id")

    # Cosine distance < 0.4 = strong match (lower = more similar)
    if best_distance < 0.4 and best_match_id is not None:
        return best_match_id

    return None
