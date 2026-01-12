import psycopg2
from app.config import DATABASE_CONFIG


def get_connection():
    return psycopg2.connect(**DATABASE_CONFIG)


# --- USERS ---
def get_user_by_username(username):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, user_name, password FROM users WHERE user_name = %s", (username,))
    user = cur.fetchone()
    conn.close()
    return user


def create_user(username, password):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO users (user_name, password) VALUES (%s, %s)", (username, password))
    conn.commit()
    conn.close()


def get_user_by_id(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, user_name, password FROM users WHERE id = %s", (user_id,))
    user = cur.fetchone()
    conn.close()
    return user


# --- SURVEYS ---
def get_all_surveys():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, title, description, created_by FROM surveys")
    surveys = cur.fetchall()
    conn.close()
    return surveys


def get_survey_by_id(survey_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, title, description, created_by, created_at, is_anonymous FROM surveys WHERE id = %s",
                (survey_id,))
    survey = cur.fetchone()
    conn.close()
    return survey


def create_survey(title, description, user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO surveys (title, description, created_by) VALUES (%s, %s, %s)",
                (title, description, user_id))
    conn.commit()
    conn.close()


def delete_survey(survey_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM surveys WHERE id = %s", (survey_id,))
    conn.commit()
    conn.close()


# --- OPTIONS ---
def get_options_for_survey(survey_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, description FROM options WHERE survey_id = %s", (survey_id,))
    options = cur.fetchall()
    conn.close()
    return options


def add_option(survey_id, option_text):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO options (survey_id, description) VALUES (%s, %s)", (survey_id, option_text))
    conn.commit()
    conn.close()


# --- VOTES ---
def submit_vote(user_id, survey_id, selected_options):
    conn = get_connection()
    cur = conn.cursor()
    for option_id in selected_options:
        cur.execute("INSERT INTO votes (user_id, survey_id, option_id) VALUES (%s, %s, %s)",
                    (user_id, survey_id, option_id))
    conn.commit()
    conn.close()


def get_votes_for_survey(survey_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT u.username, o.description
        FROM votes v
        JOIN users u ON v.user_id = u.id
        JOIN options o ON v.option_id = o.id
        WHERE v.survey_id = %s
    """, (survey_id,))
    votes = cur.fetchall()
    conn.close()
    return votes


def check_if_voted(user_id, survey_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM votes WHERE user_id = %s AND survey_id = %s", (user_id, survey_id))
    result = cur.fetchone()
    conn.close()
    return result is not None
