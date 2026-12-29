from src.database.config import supabase
import bcrypt


def normalize_username(username):
    return (username or "").strip().lower()


def hash_pass(pwd):
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()


def check_pass(pwd, hashed):
    return bcrypt.checkpw(pwd.encode(), hashed.encode())


def _escape_like(value):
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _find_teachers_by_username(username, columns="*"):
    """Find teacher rows matching username, supporting legacy mixed-case DB rows."""
    normalized = normalize_username(username)
    if not normalized:
        return []

    response = supabase.table("teachers").select(columns).eq("username", normalized).execute()
    if response.data:
        return response.data

    fallback = supabase.table("teachers").select(columns).ilike("username", _escape_like(normalized)).execute()
    return [row for row in (fallback.data or []) if normalize_username(row.get("username")) == normalized]


def check_teacher_exists(username):
    """Return True if a teacher with the normalized username already exists."""
    return len(_find_teachers_by_username(username, columns="username")) > 0


def create_teacher(username, password, name):
    data = {
        "username": normalize_username(username),
        "password": hash_pass(password),
        "name": (name or "").strip(),
    }
    response = supabase.table("teachers").insert(data).execute()
    return response.data


def teacher_login(username, password):
    if not normalize_username(username) or not password:
        return None
    for teacher in _find_teachers_by_username(username, columns="*"):
        if check_pass(password, teacher['password']):
            return {k: v for k, v in teacher.items() if k != 'password'}
    return None


def get_all_students():
    response = supabase.table('students').select("*").execute()
    return response.data


def create_student(new_name, face_embedding=None, voice_embedding=None):
    data = {'name': (new_name or "").strip(), 'face_embedding': face_embedding, "voice_embedding": voice_embedding}
    response = supabase.table('students').insert(data).execute()
    return response.data


def get_subject_by_code(subject_code):
    code = (subject_code or "").strip()
    if not code:
        return None
    response = supabase.table('subjects').select('subject_id, name, subject_code').eq('subject_code', code).execute()
    return response.data[0] if response.data else None


def create_subject(subject_code, name, section, teacher_id):
    code = (subject_code or "").strip()
    if get_subject_by_code(code):
        raise ValueError(f"Subject code '{code}' already exists.")
    data = {
        "subject_code": code,
        "name": (name or "").strip(),
        "section": (section or "").strip(),
        "teacher_id": teacher_id,
    }
    response = supabase.table("subjects").insert(data).execute()
    return response.data


def get_teacher_subjects(teacher_id):
    response = supabase.table('subjects').select("*, subject_students(count), attendance_logs(timestamp)").eq("teacher_id", teacher_id).execute()
    subjects = response.data

    for sub in subjects:
        sub['total_students'] = sub.get("subject_students", [{}])[0].get('count', 0) if sub.get('subject_students') else 0
        attendance = sub.get('attendance_logs', [])
        unique_sessions = len(set(log['timestamp'] for log in attendance))
        sub['total_classes'] = unique_sessions

        sub.pop('subject_students', None)
        sub.pop('attendance_logs', None)

    return subjects


def is_student_enrolled(student_id, subject_id):
    response = (
        supabase.table('subject_students')
        .select('student_id')
        .eq('subject_id', subject_id)
        .eq('student_id', student_id)
        .execute()
    )
    return len(response.data) > 0


def get_subject_enrolled_students(subject_id):
    response = supabase.table('subject_students').select("*, students(*)").eq('subject_id', subject_id).execute()
    return response.data


def enroll_student_to_subject(student_id, subject_id):
    if is_student_enrolled(student_id, subject_id):
        return []
    data = {'student_id': student_id, "subject_id": subject_id}
    response = supabase.table('subject_students').insert(data).execute()
    return response.data


def unenroll_student_to_subject(student_id, subject_id):
    response = supabase.table('subject_students').delete().eq('student_id', student_id).eq('subject_id', subject_id).execute()
    return response.data


def get_student_subjects(student_id):
    response = supabase.table('subject_students').select('*, subjects(*)').eq('student_id', student_id).execute()
    return response.data


def get_student_attendance(student_id):
    response = supabase.table('attendance_logs').select('*, subjects(*)').eq('student_id', student_id).execute()
    return response.data


def create_attendance(logs):
    if not logs:
        return []
    subject_id = logs[0].get('subject_id')
    timestamp = logs[0].get('timestamp')
    existing = (
        supabase.table('attendance_logs')
        .select('student_id')
        .eq('subject_id', subject_id)
        .eq('timestamp', timestamp)
        .execute()
    )
    existing_ids = {row['student_id'] for row in (existing.data or [])}
    new_logs = [log for log in logs if log.get('student_id') not in existing_ids]
    if not new_logs:
        return []
    response = supabase.table('attendance_logs').insert(new_logs).execute()
    return response.data


def get_attendance_for_teacher(teacher_id):
    response = supabase.table('attendance_logs').select("*, subjects!inner(*), students(name)").eq('subjects.teacher_id', teacher_id).execute()
    return response.data

