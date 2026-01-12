from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_required  # если используешь flask-login
from app.db.survey_logic import LogicProvider as SurveyLogicProvider

survey_logic = SurveyLogicProvider('raw')

survey_bp = Blueprint('survey', __name__, template_folder='templates', url_prefix='/survey')


@survey_bp.route('/', methods=['GET'])
def index():
    surveys = survey_logic.get_all_surveys()
    return render_template('surveys.html', all_surveys=surveys)


@survey_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_survey():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        is_anonymous = bool(request.form.get('is_anonymous', False))
        created_by = session.get('user_id')

        survey = survey_logic.create_survey(
            title=title,
            description=description,
            is_anonymous=is_anonymous,
            created_by=created_by
        )
        flash('Survey created', 'success')
        return redirect(url_for('survey.add_option', survey_id=survey['id']))
    return render_template('create_survey.html')


@survey_bp.route('/<int:survey_id>', methods=['GET'])
def get_survey(survey_id):
    user_id = session.get('user_id')
    user_ip = request.remote_addr

    user_voted = survey_logic.is_already_voted(user_id, survey_id, user_ip)
    survey = survey_logic.get_survey(survey_id)
    options = survey_logic.get_survey_options(survey_id)

    return render_template('survey.html',
                           survey=survey,
                           options=options,
                           is_voted=user_voted)


@survey_bp.route('/submit_vote', methods=['POST'])
def submit_vote():
    survey_id = request.form['survey_id']
    user_id = session.get('user_id')
    voter_ip = request.remote_addr
    option_id = request.form.get('option')
    option_ids = [option_id] if option_id else request.form.getlist('options')

    if not option_ids:
        flash('Please select option to vote')
        return redirect(url_for('survey.get_survey', survey_id=survey_id))

    survey_logic.create_vote(
        survey_id=survey_id,
        user_id=user_id,
        voter_ip=voter_ip,
        option_ids=option_ids
    )
    flash('Vote submitted', 'success')
    return redirect(url_for('survey.get_survey', survey_id=survey_id))


@survey_bp.route('/<int:survey_id>/votes', methods=['GET'])
def get_survey_votes(survey_id):
    votes = survey_logic.get_votes_for_survey(survey_id)
    survey = survey_logic.get_survey(survey_id)
    return render_template('votes.html', votes=votes, survey=survey)


@survey_bp.route('/<int:survey_id>/add-option', methods=['GET', 'POST'])
def add_option(survey_id):
    if request.method == 'POST':
        description = request.form['description']
        survey_logic.add_option(survey_id, description)
        flash('Option added', 'success')
        return redirect(url_for('survey.add_option', survey_id=survey_id))

    options = survey_logic.get_survey_options(survey_id)
    return render_template('add_option.html', survey_id=survey_id, options=options)


@survey_bp.route('/<int:survey_id>/delete', methods=['POST'])
def delete_survey(survey_id):
    survey_logic.delete_survey(survey_id)
    flash('Survey deleted', 'success')
    return redirect(url_for('survey.index'))


@survey_bp.route('/<int:survey_id>/votes')
def get_votes_for_survey(survey_id):
    raw_survey = db.get_survey_by_id(survey_id)
    raw_votes = db.get_votes_for_survey(survey_id)

    survey = {
        "id": raw_survey[0],
        "title": raw_survey[1],
        "description": raw_survey[2]
    }

    votes = []
    for v in raw_votes:
        votes.append({
            "user_name": v[0],
            "option_description": v[1]
        })

    return render_template("votes.html", survey=survey, votes=votes)
