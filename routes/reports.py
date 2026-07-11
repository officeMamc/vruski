from flask import Blueprint, render_template, abort, make_response
from flask_login import login_required, current_user
from models import Patient, TwachaAssessment, GhranaAssessment, KarnaAssessment, NetraAssessment, JihvaAssessment

reports_bp = Blueprint('reports', __name__)

ASSESSMENT_MAP = {
    'twacha': TwachaAssessment,
    'ghrana': GhranaAssessment,
    'karna': KarnaAssessment,
    'netra': NetraAssessment,
    'jihva': JihvaAssessment,
}


@reports_bp.route('/assessment/<atype>/<int:aid>')
@login_required
def assessment_report(atype, aid):
    model = ASSESSMENT_MAP.get(atype)
    if not model:
        abort(404)
    a = model.query.get_or_404(aid)
    if not current_user.is_admin and a.examiner_id != current_user.id:
        abort(403)
    return render_template(f'reports/{atype}_report.html', a=a, patient=a.patient)


@reports_bp.route('/patient/<phone>')
@login_required
def patient_report(phone):
    patient = Patient.query.filter_by(phone=phone).first_or_404()
    assessments = patient.all_assessments()
    return render_template('reports/patient_report.html', patient=patient, assessments=assessments)


@reports_bp.route('/patient/<phone>/print')
@login_required
def patient_report_print(phone):
    patient = Patient.query.filter_by(phone=phone).first_or_404()
    assessments = patient.all_assessments()
    return render_template('reports/patient_report_print.html', patient=patient, assessments=assessments)
