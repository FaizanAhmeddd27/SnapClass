import json
import streamlit as st

from src.database.db import get_all_students


@st.cache_resource
def load_voice_encoder():
    from resemblyzer import VoiceEncoder
    return VoiceEncoder()


def preprocess_audio(audio_data, sr=None):
    import numpy as np
    import librosa
    target_sr = 16000

    if isinstance(audio_data, str):
        try:
            import soundfile as sf
            wav, file_sr = sf.read(audio_data)
            if wav.ndim > 1:
                wav = np.mean(wav, axis=1)
            if file_sr != target_sr:
                wav = librosa.resample(wav.astype(np.float32), orig_sr=file_sr, target_sr=target_sr)
        except Exception:
            wav, _ = librosa.load(audio_data, sr=target_sr)
    elif sr and sr != target_sr:
        wav = librosa.resample(audio_data.astype(np.float32), orig_sr=sr, target_sr=target_sr)
    else:
        wav = audio_data.astype(np.float32)

    wav, _ = librosa.effects.trim(wav, top_db=30)

    peak = np.max(np.abs(wav))
    if peak > 0:
        wav = wav / peak

    return wav


def get_voice_embedding(audio_source, sr=None):
    import numpy as np
    encoder = load_voice_encoder()

    processed_wav = preprocess_audio(audio_source, sr=sr)

    embedding = encoder.embed_utterance(processed_wav)
    return np.array(embedding)


def get_trained_voice_model():
    import numpy as np
    from sklearn.svm import SVC
    X = []
    y = []

    student_db = get_all_students()

    if not student_db:
        return None

    for student in student_db:
        emb_data = student.get("voice_embedding")
        if not emb_data:
            continue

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
    import numpy as np
    from scipy.spatial.distance import cosine

    try:
        embedding = get_voice_embedding(audio_source, sr=sr)
    except Exception as e:
        st.error(f"Error processing audio: {str(e)}")
        return None

    student_db = get_all_students()
    if not student_db:
        return None

    best_match_id = None
    best_distance = float('inf')

    for student in student_db:
        emb_data = student.get("voice_embedding")
        if not emb_data:
            continue

        if isinstance(emb_data, str):
            try:
                stored_emb = json.loads(emb_data)
            except Exception:
                continue
        else:
            stored_emb = emb_data

        if stored_emb:
            try:
                distance = cosine(embedding, np.array(stored_emb))
                if distance < best_distance:
                    best_distance = distance
                    best_match_id = student.get("student_id")
            except Exception:
                continue

    if best_distance < 0.30 and best_match_id is not None:
        return best_match_id

    try:
        clf = get_trained_voice_model()
        if clf:
            voice_encoding = embedding.reshape(1, -1)
            probabilities = clf.predict_proba(voice_encoding)[0]
            max_prob_idx = np.argmax(probabilities)
            max_prob = probabilities[max_prob_idx]
            if max_prob > 0.65:
                return clf.classes_[max_prob_idx]
    except Exception:
        pass

    return None
