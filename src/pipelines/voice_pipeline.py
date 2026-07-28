import numpy as np
import librosa
from resemblyzer import VoiceEncoder
import streamlit as st
import json
from sklearn.svm import SVC

from src.database.db import get_all_students


@st.cache_resource
def load_voice_encoder():
    """Load the Resemblyzer VoiceEncoder model and cache it."""
    return VoiceEncoder()


def preprocess_audio(audio_data, sr=None):
    """Preprocess audio: resample to 16kHz, normalize, trim silence.
    
    Uses librosa instead of resemblyzer's preprocess_wav 
    (which requires webrtcvad and fails to build on some systems).
    
    Args:
        audio_data: raw audio numpy array or file path
        sr: original sample rate (None if passing a file path)
    
    Returns:
        Preprocessed float32 numpy array at 16000Hz
    """
    target_sr = 16000

    if isinstance(audio_data, str):
        # Load from file path
        wav, _ = librosa.load(audio_data, sr=target_sr)
    elif sr and sr != target_sr:
        # Resample if needed
        wav = librosa.resample(audio_data.astype(np.float32), orig_sr=sr, target_sr=target_sr)
    else:
        wav = audio_data.astype(np.float32)

    # Trim leading and trailing silence
    wav, _ = librosa.effects.trim(wav, top_db=30)

    # Normalize volume to [-1, 1]
    peak = np.max(np.abs(wav))
    if peak > 0:
        wav = wav / peak

    return wav


def get_voice_embedding(audio_source, sr=None):
    """Extract a 256-dimensional speaker embedding from audio.
    
    Args:
        audio_source: file path (str) or numpy array of audio samples
        sr: sample rate (required if audio_source is a numpy array)
    
    Returns:
        256-dim numpy array representing the speaker's voice identity
    """
    encoder = load_voice_encoder()

    # Preprocess the audio (resample, trim silence, normalize)
    processed_wav = preprocess_audio(audio_source, sr=sr)

    # Generate the embedding using Resemblyzer
    embedding = encoder.embed_utterance(processed_wav)
    return np.array(embedding)


def get_trained_voice_model():
    """Train a Support Vector Classifier (SVC) using stored student voice embeddings."""
    X = []
    y = []

    student_db = get_all_students()

    if not student_db:
        return None

    for student in student_db:
        # FIXED: column is 'voice_embedding' (singular)
        emb_data = student.get("voice_embedding")
        if not emb_data:
            continue

        # Parse list/array if stored as string JSON, otherwise direct use
        if isinstance(emb_data, str):
            try:
                embedding = json.loads(emb_data)
            except Exception:
                continue
        else:
            embedding = emb_data

        if embedding:
            X.append(np.array(embedding))
            y.append(student.get("student_id"))

    if len(X) < 1:
        return None

    clf = SVC(kernel='linear', probability=True)
    clf.fit(X, y)
    return clf


def recognize_voice(audio_source, sr=None):
    """Recognize a student from their voice recording.

    Args:
        audio_source: file path (str) or numpy array of audio samples
        sr: sample rate (required if audio_source is a numpy array)

    Returns:
        student_id if recognized with high confidence, else None
    """
    try:
        embedding = get_voice_embedding(audio_source, sr=sr)
    except Exception as e:
        st.error(f"Error processing audio: {str(e)}")
        return None

    clf = get_trained_voice_model()
    if not clf:
        return None

    # Reshape embedding for classifier input
    voice_encoding = embedding.reshape(1, -1)

    # Get probability estimates to verify confidence
    probabilities = clf.predict_proba(voice_encoding)[0]
    max_prob_idx = np.argmax(probabilities)
    max_prob = probabilities[max_prob_idx]

    # Must be > 65% confident to prevent false attendance claims
    if max_prob > 0.65:
        predicted_id = clf.classes_[max_prob_idx]
        return predicted_id

    return None
