-- Run in Supabase SQL Editor to enforce database-level uniqueness.
-- Clean up any legacy duplicate enrollments or attendance rows first if needed.

ALTER TABLE teachers
    ADD CONSTRAINT teachers_username_unique UNIQUE (username);

ALTER TABLE subjects
    ADD CONSTRAINT subjects_subject_code_unique UNIQUE (subject_code);

ALTER TABLE subject_students
    ADD CONSTRAINT subject_students_student_subject_unique UNIQUE (student_id, subject_id);

ALTER TABLE attendance_logs
    ADD CONSTRAINT attendance_logs_unique_session UNIQUE (student_id, subject_id, timestamp);
