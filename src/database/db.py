import streamlit as st

_supabase = None


def _get_supabase():
    global _supabase
    if _supabase is None:
        from src.database.config import supabase
        _supabase = supabase
    return _supabase


def hash_pass(pwd):
    import bcrypt
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()


def check_pass(pwd, hashed):
    import bcrypt
    return bcrypt.checkpw(pwd.encode(), hashed.encode())


def check_teacher_exists(username):
    response = _get_supabase().table('teachers').select('username').eq('username', username).execute()
    return len(response.data) > 0


def create_teacher(username, password, name):
    data = {
        "username": username,
        "password": hash_pass(password),
        "name": name
    }
    response = _get_supabase().table('teachers').insert(data).execute()
    return response.data


def teacher_login(username, password):
    response = _get_supabase().table('teachers').select('*').eq('username', username).execute()
    if response.data:
        teacher = response.data[0]
        if check_pass(password, teacher["password"]):
            return teacher
    return None


def get_all_students():
    response = _get_supabase().table('students').select('*').execute()
    return response.data


def create_student(new_name, face_embedding=None, voice_embedding=None):
    data = {
        "name": new_name,
        "face_embedding": face_embedding,
        "voice_embedding": voice_embedding
    }
    response = _get_supabase().table('students').insert(data).execute()
    return response.data


def get_student_by_id(student_id):
    response = _get_supabase().table('students').select('*').eq('student_id', student_id).execute()
    if response.data:
        return response.data[0]
    return None


def mark_attendance(student_id, subject_id=None):
    data = {
        "student_id": student_id,
        "is_present": True
    }
    if subject_id:
        data["subject_id"] = subject_id
    response = _get_supabase().table('attendance_logs').insert(data).execute()
    return response.data


def create_subject(subject_code, name, section, teacher_id):
    data = {
        "subject_code": subject_code,
        "name": name,
        "section": section,
        "teacher_id": teacher_id
    }
    response = _get_supabase().table('subjects').insert(data).execute()
    return response.data


def get_subjects_by_teacher(teacher_id):
    response = _get_supabase().table('subjects').select('*').eq('teacher_id', teacher_id).execute()
    return response.data


def delete_subject(subject_id):
    response = _get_supabase().table('subjects').delete().eq('subject_id', subject_id).execute()
    return response.data


def get_subject_students(subject_id):
    response = (
        _get_supabase().table('subject_students')
        .select('student_id, students(student_id, name)')
        .eq('subject_id', subject_id)
        .execute()
    )
    return response.data


def enroll_student_in_subject(subject_id, student_id):
    data = {
        "subject_id": subject_id,
        "student_id": student_id
    }
    try:
        response = _get_supabase().table('subject_students').insert(data).execute()
        return response.data
    except Exception:
        return None


def check_student_enrolled(subject_id, student_id):
    response = (
        _get_supabase().table('subject_students')
        .select('subject_id')
        .eq('subject_id', subject_id)
        .eq('student_id', student_id)
        .execute()
    )
    return len(response.data) > 0


def get_attendance_count(subject_id):
    response = (
        _get_supabase().table('attendance_logs')
        .select('timestamp')
        .eq('subject_id', subject_id)
        .execute()
    )
    if response.data:
        unique_dates = set()
        for log in response.data:
            ts = log.get('timestamp', '')
            if ts:
                unique_dates.add(ts[:10])
        return len(unique_dates)
    return 0


def get_attendance_logs(subject_id):
    response = (
        _get_supabase().table('attendance_logs')
        .select('id, timestamp, student_id, is_present, students(name)')
        .eq('subject_id', subject_id)
        .order('timestamp', desc=True)
        .execute()
    )
    return response.data
