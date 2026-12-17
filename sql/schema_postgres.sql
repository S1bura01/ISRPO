-- Схема базы данных PostgreSQL для «Системы учёта студентов» (3НФ, Вариант 5)
CREATE TABLE academic_groups (
    id          SERIAL PRIMARY KEY,
    code        VARCHAR(20) NOT NULL UNIQUE,
    specialty   VARCHAR(120) NOT NULL,
    course      SMALLINT NOT NULL CHECK (course BETWEEN 1 AND 6)
);

CREATE TABLE students (
    id          SERIAL PRIMARY KEY,
    group_id    INTEGER NOT NULL REFERENCES academic_groups(id) ON DELETE RESTRICT,
    last_name   VARCHAR(50) NOT NULL,
    first_name  VARCHAR(50) NOT NULL,
    patronymic  VARCHAR(50) NOT NULL DEFAULT '',
    gpa         NUMERIC(3, 2) NOT NULL CHECK (gpa >= 2.00 AND gpa <= 5.00),
    is_active   BOOLEAN NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE student_profiles (
    student_id  INTEGER PRIMARY KEY REFERENCES students(id) ON DELETE CASCADE,
    email       VARCHAR(100) NOT NULL UNIQUE,
    phone       VARCHAR(20) NOT NULL DEFAULT '',
    notes       TEXT NOT NULL DEFAULT ''
);

CREATE TABLE subjects (
    id          SERIAL PRIMARY KEY,
    title       VARCHAR(100) NOT NULL UNIQUE,
    hours       INTEGER NOT NULL CHECK (hours > 0)
);

CREATE TABLE grades (
    id          SERIAL PRIMARY KEY,
    student_id  INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    subject_id  INTEGER NOT NULL REFERENCES subjects(id) ON DELETE RESTRICT,
    score       SMALLINT NOT NULL CHECK (score BETWEEN 2 AND 5),
    exam_date   DATE NOT NULL,
    UNIQUE (student_id, subject_id)
);

CREATE TABLE user_preferences (
    id          SERIAL PRIMARY KEY,
    username    VARCHAR(50) NOT NULL UNIQUE,
    sort_by     VARCHAR(30) NOT NULL DEFAULT '-gpa',
    group_code  VARCHAR(20) NOT NULL DEFAULT '',
    min_gpa     NUMERIC(3, 2) NOT NULL DEFAULT 2.00,
    page_size   SMALLINT NOT NULL DEFAULT 10 CHECK (page_size BETWEEN 5 AND 100)
);

CREATE INDEX idx_students_group ON students(group_id);
CREATE INDEX idx_students_gpa ON students(gpa DESC);
CREATE INDEX idx_grades_student ON grades(student_id);

INSERT INTO academic_groups (code, specialty, course) VALUES
    ('Т9-ИП-25-1', 'Информационные системы и программирование', 2),
    ('ИС-21', 'Прикладная информатика', 3),
    ('ИС-22', 'Прикладная информатика', 3);

INSERT INTO students (group_id, last_name, first_name, patronymic, gpa) VALUES
    (1, 'Жигулин', 'Егор', 'Александрович', 4.85),
    (2, 'Иванов', 'Иван', 'Иванович', 4.20),
    (2, 'Петрова', 'Анна', 'Сергеевна', 4.90),
    (3, 'Сидоров', 'Пётр', '', 3.60),
    (3, 'Кузнецова', 'Мария', 'Олеговна', 4.90);

INSERT INTO student_profiles (student_id, email, phone) VALUES
    (1, 'zhigulin@edu.lgtu.ru', '+7-900-111-22-33'),
    (2, 'ivanov@edu.lgtu.ru', '+7-900-222-33-44'),
    (3, 'petrova@edu.lgtu.ru', '+7-900-333-44-55'),
    (4, 'sidorov@edu.lgtu.ru', '+7-900-444-55-66'),
    (5, 'kuznetsova@edu.lgtu.ru', '+7-900-555-66-77');

INSERT INTO subjects (title, hours) VALUES
    ('Инструментальные средства разработки ПО', 144),
    ('Базы данных', 108),
    ('Алгоритмы и структуры данных', 120);

INSERT INTO grades (student_id, subject_id, score, exam_date) VALUES
    (1, 1, 5, '2026-06-15'),
    (1, 2, 5, '2026-06-20'),
    (2, 1, 4, '2026-06-15'),
    (3, 2, 5, '2026-06-20');
