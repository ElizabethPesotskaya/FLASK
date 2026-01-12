from werkzeug.security import generate_password_hash, check_password_hash
from app.db.raw_connection import connect
from app.db import queries


class RawDataProvider:
    # --- Работа с пользователями ---
    @staticmethod
    def create_user(user_name, password):
        hashed_password = generate_password_hash(password)

        conn = connect()
        with conn.cursor() as cursor:
            cursor.execute(queries.CREATE_USER, (user_name, hashed_password))
            user = cursor.fetchone()
            conn.commit()
            return {
                'id': user[0],
                'user_name': user[1]
            }

    @staticmethod
    def get_user(user_name):
        conn = connect()
        with conn.cursor() as cursor:
            cursor.execute(queries.GET_USER_BY_USERNAME, (user_name,))
            user = cursor.fetchone()
            if not user:
                return None
            return {
                'id': user[0],
                'user_name': user[1],
                'password': user[2]  # захэшированный пароль
            }

    # --- Работа с опросами ---
    @staticmethod
    def create_survey(**kwargs):
        title = kwargs.get("title")
        description = kwargs.get("description")
        is_anonymous = kwargs.get("is_anonymous")
        created_by = kwargs.get("created_by")

        conn = connect()
        with conn.cursor() as cursor:
            cursor.execute(queries.CREATE_SURVEY, (title, description, created_by, is_anonymous))
            survey = cursor.fetchone()
            conn.commit()
            return {
                'id': survey[0],
                'title': survey[1],
                'description': survey[2],
                'created_by': survey[3],
                'is_anonymous': survey[4]
            }

    @staticmethod
    def get_all_surveys():
        conn = connect()
        surveys = []
        with conn.cursor() as cursor:
            cursor.execute(queries.ALL_SURVEYS)
            raw_surveys = cursor.fetchall()
            for survey in raw_surveys:
                surveys.append({
                    'id': survey[0],
                    'title': survey[1],
                    'description': survey[2],
                    'created_by': survey[3],
                    'created_at': survey[4],
                    'is_anonymous': survey[5]
                })
        return surveys

    @staticmethod
    def get_survey(survey_id):
        conn = connect()
        with conn.cursor() as cursor:
            cursor.execute(queries.GET_SURVEY, (survey_id,))
            result = cursor.fetchone()
            if not result:
                return None
            return {
                'id': result[0],
                'title': result[1],
                'description': result[2],
                'created_by': result[3],
                'created_at': result[4],
                'is_anonymous': result[5],
                'user_name': result[6]
            }

    @staticmethod
    def is_already_voted(survey_id, user_id, user_ip):
        conn = connect()
        with conn.cursor() as cursor:
            if user_id:
                cursor.execute(queries.CHECK_USER_VOTED, (survey_id, user_id))
            else:
                cursor.execute(queries.CHECK_ANONYMOUS_USER_VOTED, (survey_id, user_ip))
            result = cursor.fetchone()
            return bool(result)

    @staticmethod
    def get_survey_options(survey_id):
        conn = connect()
        with conn.cursor() as cursor:
            cursor.execute(queries.GET_OPTIONS_FOR_SURVEY, (survey_id,))
            results = cursor.fetchall()
            return [{'id': option[0], 'description': option[1]} for option in results]

    @staticmethod
    def create_vote(**kwargs):
        survey_id = kwargs.get("survey_id")
        user_id = kwargs.get("user_id")
        voter_ip = kwargs.get("voter_ip")
        option_ids = kwargs.get("option_ids", [])

        conn = connect()
        with conn.cursor() as cursor:
            cursor.execute(queries.CREATE_VOTE, (survey_id, user_id, voter_ip))
            vote_id = cursor.fetchone()[0]

            for opt_id in option_ids:
                cursor.execute(queries.CREATE_VOTE_OPTIONS, (vote_id, opt_id))

            conn.commit()
            return vote_id

    @staticmethod
    def add_option(survey_id, description):
        conn = connect()
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO options (survey_id, description) VALUES (%s, %s) RETURNING id",
                (survey_id, description)
            )
            option_id = cursor.fetchone()[0]
            conn.commit()
            return option_id
