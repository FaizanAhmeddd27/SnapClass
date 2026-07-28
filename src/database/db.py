from src.database.config import supabase
import bcrypt


def hash_pass(pwd):
    """Hash a password using bcrypt and return it as a string."""
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()


def check_pass(pwd, hashed):
    """Verify a plaintext password against a bcrypt hash."""
    return bcrypt.checkpw(pwd.encode(), hashed.encode())


def check_teacher_exists(username):
    """Check if a teacher with the given username already exists."""
    response = supabase.table('teachers').select('username').eq('username', username).execute()
    return len(response.data) > 0


def create_teacher(username, password, name):
    """Create a new teacher record with a hashed password."""
    data = {
        "username": username,
        "password": hash_pass(password),
        "name": name
    }
    response = supabase.table('teachers').insert(data).execute()
    return response.data


def teacher_login(username, password):
    """Authenticate a teacher — returns the teacher dict or None."""
    response = supabase.table('teachers').select('*').eq('username', username).execute()
    if response.data:
        teacher = response.data[0]
        if check_pass(password, teacher["password"]):
            return teacher
    return None


def get_all_students():
    """Fetch all students from the 'students' table."""
    response = supabase.table('students').select('*').execute()
    return response.data


def create_student(new_name, face_embedding=None, voice_embedding=None):
    """Create a new student record with optional face and voice embeddings."""
    
    data = {
        "name": new_name,
        "face_embedding": face_embedding,
        "voice_embedding": voice_embedding
    }
    response = supabase.table('students').insert(data).execute()
    return response.data


def get_student_by_id(student_id):
    """Fetch a single student by their ID."""
    response = supabase.table('students').select('*').eq('id', student_id).execute()
    if response.data:
        return response.data[0]
    return None


def mark_attendance(student_id, method="face"):
    """Mark attendance for a student.
    
    Args:
        student_id: the student's database ID
        method: 'face' or 'voice' — how the student was identified
    """
    from datetime import datetime
    data = {
        "student_id": student_id,
        "method": method,
        "marked_at": datetime.now().isoformat()
    }
    response = supabase.table('attendance').insert(data).execute()
    return response.data