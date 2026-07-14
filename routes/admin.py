from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from extensions import db
from models import User, Patient, TwachaAssessment, GhranaAssessment, KarnaAssessment, NetraAssessment, JihvaAssessment

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_patients = Patient.query.count()
    total_users = User.query.count()
    total_twacha = TwachaAssessment.query.count()
    total_ghrana = GhranaAssessment.query.count()
    total_karna = KarnaAssessment.query.count()
    total_netra = NetraAssessment.query.count()
    total_jihva = JihvaAssessment.query.count()
    total_assessments = total_twacha + total_ghrana + total_karna + total_netra + total_jihva

    draft_twacha = TwachaAssessment.query.filter_by(status='draft').count()
    draft_ghrana = GhranaAssessment.query.filter_by(status='draft').count()
    draft_karna = KarnaAssessment.query.filter_by(status='draft').count()
    draft_netra = NetraAssessment.query.filter_by(status='draft').count()
    draft_jihva = JihvaAssessment.query.filter_by(status='draft').count()
    total_drafts = draft_twacha + draft_ghrana + draft_karna + draft_netra + draft_jihva

    recent_patients = Patient.query.order_by(Patient.updated_at.desc()).limit(10).all()
    users = User.query.order_by(User.created_at.desc()).limit(8).all()

    stats = {
        'patients': total_patients,
        'users': total_users,
        'assessments': total_assessments,
        'drafts': total_drafts,
        'twacha': total_twacha,
        'ghrana': total_ghrana,
        'karna': total_karna,
        'netra': total_netra,
        'jihva': total_jihva,
    }
    return render_template('admin/dashboard.html',
                           stats=stats,
                           recent_patients=recent_patients,
                           users=users)


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=all_users)


@admin_bp.route('/users/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_user():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        full_name = request.form.get('full_name', '').strip()
        designation = request.form.get('designation', '').strip()
        role = request.form.get('role', 'student')
        password = request.form.get('password', '')

        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
        elif User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
        elif len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
        else:
            user = User(username=username, email=email, full_name=full_name,
                        designation=designation, role=role)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash(f'User "{username}" created successfully.', 'success')
            return redirect(url_for('admin.users'))
    return render_template('admin/create_user.html')


@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        user.full_name = request.form.get('full_name', user.full_name).strip()
        user.email = request.form.get('email', user.email).strip()
        user.designation = request.form.get('designation', '').strip()
        user.role = request.form.get('role', user.role)
        user.is_active = bool(request.form.get('is_active'))

        new_password = request.form.get('password', '').strip()
        if new_password and len(new_password) >= 6:
            user.set_password(new_password)

        db.session.commit()
        flash(f'User "{user.username}" updated.', 'success')
        return redirect(url_for('admin.users'))
    return render_template('admin/edit_user.html', user=user)


@admin_bp.route('/patients')
@login_required
@admin_required
def patients():
    q = request.args.get('q', '').strip()
    category = request.args.get('category', '').strip()
    query = Patient.query
    if q:
        query = query.filter(
            (Patient.phone.contains(q)) | (Patient.name.contains(q))
        )
    if category:
        query = query.filter(Patient.category == category)
    pts = query.order_by(Patient.updated_at.desc()).all()
    return render_template('admin/patients.html', patients=pts, q=q, category=category)