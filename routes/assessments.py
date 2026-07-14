from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from extensions import db
from models import Patient, TwachaAssessment, GhranaAssessment, KarnaAssessment, NetraAssessment, JihvaAssessment

assessments_bp = Blueprint('assessments', __name__)

ASSESSMENT_MAP = {
    'twacha': TwachaAssessment,
    'ghrana': GhranaAssessment,
    'karna': KarnaAssessment,
    'netra': NetraAssessment,
    'jihva': JihvaAssessment,
}

ASSESSMENT_ORDER = [
    ('netra',  'Netra', 'Netra Pariksha',         'Eye Examination'),
    ('twacha', 'Twacha', 'Twacha Indriya Pariksha', 'Skin Assessment'),
    ('ghrana', 'Ghrana', 'Ghrana Indriya Pariksha', 'Nose & Smell Assessment'),
    ('karna',  'Karna', 'Karna Indriya Pariksha',  'Ear & Hearing Assessment'),
    ('jihva',  'Jihva', 'Jihva Indriya Pariksha',  'Tongue Assessment'),
]


@assessments_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_admin:
        all_types = list(ASSESSMENT_MAP.values())
        drafts = []
        for model in all_types:
            drafts += model.query.filter_by(status='draft').order_by(model.updated_at.desc()).limit(5).all()
    else:
        uid = current_user.id
        drafts = []
        for model in ASSESSMENT_MAP.values():
            drafts += model.query.filter_by(status='draft', examiner_id=uid).order_by(model.updated_at.desc()).all()

    drafts = sorted(drafts, key=lambda a: a.updated_at, reverse=True)
    recent_patients = Patient.query.order_by(Patient.updated_at.desc()).limit(8).all()
    return render_template('assessments/dashboard.html',
                           drafts=drafts,
                           recent_patients=recent_patients)


@assessments_bp.route('/lookup_patient')
@login_required
def lookup_patient():
    phone = request.args.get('phone', '').strip()
    if not phone:
        return jsonify({'found': False})
    p = Patient.query.filter_by(phone=phone).first()
    if p:
        return jsonify({
            'found': True,
            'name': p.name,
            'hub_url': url_for('assessments.patient_hub', phone=phone)
        })
    return jsonify({
        'found': False,
        'register_url': url_for('assessments.patient_register', phone=phone)
    })


@assessments_bp.route('/patient/register', methods=['GET', 'POST'])
@login_required
def patient_register():
    phone = request.args.get('phone', '').strip()
    if request.method == 'POST':
        phone = request.form.get('phone', '').strip()
        if not phone:
            flash('Phone number is required.', 'danger')
            return redirect(url_for('assessments.patient_register'))
        patient = Patient.query.filter_by(phone=phone).first()
        if patient:
            flash('Patient with this phone number already exists.', 'warning')
            return redirect(url_for('assessments.patient_hub', phone=phone))
        patient = Patient(
            phone=phone,
            name=request.form.get('name', '').strip() or None,
            age=request.form.get('age', '').strip() or None,
            sex=request.form.get('sex', '').strip() or None,
            village=request.form.get('village', '').strip() or None,
            category=request.form.get('category', '').strip() or 'Patient',
        )
        db.session.add(patient)
        db.session.commit()
        flash(f'Patient registered! Now complete all 5 assessments for {patient.name or phone}.', 'success')
        return redirect(url_for('assessments.patient_hub', phone=phone))
    return render_template('assessments/patient_register.html', phone=phone)


@assessments_bp.route('/patient/<phone>/hub')
@login_required
def patient_hub(phone):
    patient = Patient.query.filter_by(phone=phone).first_or_404()
    hub = patient.hub_status()
    return render_template('assessments/patient_hub.html',
                           patient=patient,
                           hub=hub,
                           assessment_order=ASSESSMENT_ORDER)


@assessments_bp.route('/patient/<phone>')
@login_required
def patient_detail(phone):
    patient = Patient.query.filter_by(phone=phone).first_or_404()
    assessments = patient.all_assessments()
    return render_template('assessments/patient_detail.html',
                           patient=patient,
                           assessments=assessments,
                           assessment_order=ASSESSMENT_ORDER)


@assessments_bp.route('/netra/new', methods=['GET', 'POST'])
@login_required
def netra_new():
    phone = request.args.get('phone', '').strip()
    patient = Patient.query.filter_by(phone=phone).first() if phone else None
    if request.method == 'POST':
        return _save_assessment('netra', None)
    return render_template('assessments/netra.html', assessment=None, patient=patient, phone=phone)


@assessments_bp.route('/netra/<int:aid>/edit', methods=['GET', 'POST'])
@login_required
def netra_edit(aid):
    a = NetraAssessment.query.get_or_404(aid)
    _check_access(a)
    if request.method == 'POST':
        return _save_assessment('netra', a)
    return render_template('assessments/netra.html', assessment=a, patient=a.patient, phone=a.patient.phone)


@assessments_bp.route('/twacha/new', methods=['GET', 'POST'])
@login_required
def twacha_new():
    phone = request.args.get('phone', '').strip()
    patient = Patient.query.filter_by(phone=phone).first() if phone else None
    if request.method == 'POST':
        return _save_assessment('twacha', None)
    return render_template('assessments/twacha.html', assessment=None, patient=patient, phone=phone)


@assessments_bp.route('/twacha/<int:aid>/edit', methods=['GET', 'POST'])
@login_required
def twacha_edit(aid):
    a = TwachaAssessment.query.get_or_404(aid)
    _check_access(a)
    if request.method == 'POST':
        return _save_assessment('twacha', a)
    return render_template('assessments/twacha.html', assessment=a, patient=a.patient, phone=a.patient.phone)


@assessments_bp.route('/ghrana/new', methods=['GET', 'POST'])
@login_required
def ghrana_new():
    phone = request.args.get('phone', '').strip()
    patient = Patient.query.filter_by(phone=phone).first() if phone else None
    if request.method == 'POST':
        return _save_assessment('ghrana', None)
    return render_template('assessments/ghrana.html', assessment=None, patient=patient, phone=phone)


@assessments_bp.route('/ghrana/<int:aid>/edit', methods=['GET', 'POST'])
@login_required
def ghrana_edit(aid):
    a = GhranaAssessment.query.get_or_404(aid)
    _check_access(a)
    if request.method == 'POST':
        return _save_assessment('ghrana', a)
    return render_template('assessments/ghrana.html', assessment=a, patient=a.patient, phone=a.patient.phone)


@assessments_bp.route('/karna/new', methods=['GET', 'POST'])
@login_required
def karna_new():
    phone = request.args.get('phone', '').strip()
    patient = Patient.query.filter_by(phone=phone).first() if phone else None
    if request.method == 'POST':
        return _save_assessment('karna', None)
    return render_template('assessments/karna.html', assessment=None, patient=patient, phone=phone)


@assessments_bp.route('/karna/<int:aid>/edit', methods=['GET', 'POST'])
@login_required
def karna_edit(aid):
    a = KarnaAssessment.query.get_or_404(aid)
    _check_access(a)
    if request.method == 'POST':
        return _save_assessment('karna', a)
    return render_template('assessments/karna.html', assessment=a, patient=a.patient, phone=a.patient.phone)


@assessments_bp.route('/jihva/new', methods=['GET', 'POST'])
@login_required
def jihva_new():
    phone = request.args.get('phone', '').strip()
    patient = Patient.query.filter_by(phone=phone).first() if phone else None
    if request.method == 'POST':
        return _save_assessment('jihva', None)
    return render_template('assessments/jihva.html', assessment=None, patient=patient, phone=phone)


@assessments_bp.route('/jihva/<int:aid>/edit', methods=['GET', 'POST'])
@login_required
def jihva_edit(aid):
    a = JihvaAssessment.query.get_or_404(aid)
    _check_access(a)
    if request.method == 'POST':
        return _save_assessment('jihva', a)
    return render_template('assessments/jihva.html', assessment=a, patient=a.patient, phone=a.patient.phone)


@assessments_bp.route('/autosave/<atype>/<int:aid>', methods=['POST'])
@login_required
def autosave(atype, aid):
    model = ASSESSMENT_MAP.get(atype)
    if not model:
        return jsonify({'ok': False, 'error': 'unknown type'}), 400
    a = model.query.get_or_404(aid)
    _check_access(a)
    data = request.get_json() or {}
    _apply_fields(a, data)
    a.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'ok': True, 'updated_at': a.updated_at.strftime('%H:%M:%S')})


@assessments_bp.route('/<atype>/<int:aid>/delete', methods=['POST'])
@login_required
def delete_assessment(atype, aid):
    model = ASSESSMENT_MAP.get(atype)
    if not model:
        flash('Unknown assessment type.', 'danger')
        return redirect(url_for('assessments.dashboard'))
    a = model.query.get_or_404(aid)
    _check_access(a)
    db.session.delete(a)
    db.session.commit()
    flash('Assessment deleted.', 'info')
    return redirect(url_for('assessments.dashboard'))


def _check_access(assessment):
    if not current_user.is_admin and assessment.examiner_id != current_user.id:
        abort(403)


def _get_or_create_patient(phone, form_data):
    patient = Patient.query.filter_by(phone=phone).first()
    if not patient:
        patient = Patient(phone=phone)
        db.session.add(patient)
    for field, key in [('name', 'patient_name'), ('age', 'patient_age'),
                       ('sex', 'patient_sex'), ('village', 'patient_village'),
                       ('category', 'patient_category')]:
        val = form_data.get(key, '').strip()
        if val:
            setattr(patient, field, val)
    patient.updated_at = datetime.utcnow()
    db.session.flush()
    return patient


def _save_assessment(atype, existing):
    form = request.form
    action = form.get('action', 'draft')
    phone = form.get('phone', '').strip()

    if not phone:
        flash('Phone number is required.', 'danger')
        return redirect(request.url)

    patient = _get_or_create_patient(phone, form)

    if existing is None:
        model = ASSESSMENT_MAP[atype]
        a = model(patient_id=patient.id, examiner_id=current_user.id)
        db.session.add(a)
    else:
        a = existing

    _apply_fields(a, form)
    a.status = 'complete' if action == 'complete' else 'draft'
    a.updated_at = datetime.utcnow()
    db.session.commit()

    label = a.type_label
    if action == 'complete':
        flash(f'{label} completed!', 'success')
        return redirect(url_for('assessments.patient_hub', phone=phone))
    else:
        flash(f'{label} saved as draft.', 'info')
        return redirect(url_for('assessments.patient_hub', phone=phone))


MULTI_FIELDS = {'colour', 'lesions', 'dosha_involvement', 'jihva_colour', 'jihva_coating', 'interpretation', 'texture'}


def _apply_fields(obj, data):
    _set(obj, 'assessment_date', data)
    for col in obj.__table__.columns:
        name = col.name
        if name in ('id', 'patient_id', 'examiner_id', 'status',
                    'created_at', 'updated_at', 'assessment_date'):
            continue
        if col.type.__class__.__name__ == 'Boolean':
            setattr(obj, name, name in data)
        elif name in MULTI_FIELDS:
            if hasattr(data, 'getlist'):
                vals = data.getlist(name)
                setattr(obj, name, ','.join(v for v in vals if v) if vals else None)
            else:
                val = data.get(name)
                if val is not None:
                    setattr(obj, name, val if val != '' else None)
        else:
            val = data.get(name)
            if val is not None:
                setattr(obj, name, val if val != '' else None)


def _set(obj, attr, data, default=None):
    val = data.get(attr, default)
    if val is not None:
        setattr(obj, attr, val)