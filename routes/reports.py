from flask import Blueprint, render_template, abort, make_response, Response, current_app, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Patient, TwachaAssessment, GhranaAssessment, KarnaAssessment, NetraAssessment, JihvaAssessment
import os
import csv
import zipfile
import re
from io import BytesIO, StringIO
from xhtml2pdf import pisa

reports_bp = Blueprint('reports', __name__)

ASSESSMENT_MAP = {
    'twacha': TwachaAssessment,
    'ghrana': GhranaAssessment,
    'karna': KarnaAssessment,
    'netra': NetraAssessment,
    'jihva': JihvaAssessment,
}


def render_pdf(template_path, **kwargs):
    # Load CSS content to inject inline (xhtml2pdf renders local styled HTML best this way)
    css_path = os.path.join(current_app.root_path, 'static', 'css', 'style.css')
    css_content = ""
    variables = {}
    try:
        with open(css_path, 'r', encoding='utf-8') as f:
            css_content = f.read()
            
            # Remove all CSS comments to avoid issues in regex parsing
            css_content = re.sub(r'/\*.*?\*/', '', css_content, flags=re.DOTALL)

            # Strip keyframes blocks which crash xhtml2pdf css parser
            while "@keyframes" in css_content:
                idx = css_content.find("@keyframes")
                brace_count = 0
                end_idx = -1
                for i in range(idx, len(css_content)):
                    if css_content[i] == '{':
                        brace_count += 1
                    elif css_content[i] == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            end_idx = i
                            break
                if end_idx != -1:
                    css_content = css_content[:idx] + css_content[end_idx+1:]
                else:
                    break

            # Strip blocks containing ":has(" which crash xhtml2pdf css parser
            while ":has(" in css_content:
                idx = css_content.find(":has(")
                start_idx = 0
                for i in range(idx, -1, -1):
                    if css_content[i] == '}':
                        start_idx = i + 1
                        break
                brace_count = 0
                end_idx = -1
                found_brace = False
                for i in range(idx, len(css_content)):
                    if css_content[i] == '{':
                        brace_count += 1
                        found_brace = True
                    elif css_content[i] == '}':
                        brace_count -= 1
                        if found_brace and brace_count == 0:
                            end_idx = i
                            break
                if end_idx != -1:
                    css_content = css_content[:start_idx] + css_content[end_idx+1:]
                else:
                    css_content = css_content.replace(":has(", ":disabled(")

            # Resolve CSS variables (xhtml2pdf does not support var(--variable-name))
            root_start = css_content.find(":root")
            if root_start != -1:
                brace_count = 0
                root_end = -1
                found_brace = False
                for i in range(root_start, len(css_content)):
                    if css_content[i] == '{':
                        brace_count += 1
                        found_brace = True
                    elif css_content[i] == '}':
                        brace_count -= 1
                        if found_brace and brace_count == 0:
                            root_end = i
                            break
                if root_end != -1:
                    root_block = css_content[root_start:root_end+1]
                    # Match --name: value;
                    matches = re.findall(r'(--[\w\-]+)\s*:\s*([^;\}]+);?', root_block)
                    for name, value in matches:
                        variables[name.strip()] = value.strip()
                    
                    # Replace variable usages
                    for _ in range(3): # Multiple passes for nested variables if any
                        for name, value in variables.items():
                            pattern = re.compile(rf'var\(\s*{re.escape(name)}\s*\)', re.IGNORECASE)
                            css_content = pattern.sub(value, css_content)
    except Exception:
        pass

    html = render_template(template_path, css_content=css_content, is_pdf=True, **kwargs)
    
    # Resolve CSS variables inside the rendered HTML (e.g. inline styles)
    if variables:
        for name, value in variables.items():
            pattern = re.compile(rf'var\(\s*{re.escape(name)}\s*\)', re.IGNORECASE)
            html = pattern.sub(value, html)
            
    pdf = BytesIO()
    pisa_status = pisa.CreatePDF(html, dest=pdf)
    if pisa_status.err:
        return None
    pdf.seek(0)
    return pdf.read()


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


@reports_bp.route('/assessment/<atype>/<int:aid>/pdf')
@login_required
def assessment_report_pdf(atype, aid):
    model = ASSESSMENT_MAP.get(atype)
    if not model:
        abort(404)
    a = model.query.get_or_404(aid)
    if not current_user.is_admin and a.examiner_id != current_user.id:
        abort(403)

    pdf_data = render_pdf(f'reports/{atype}_report.html', a=a, patient=a.patient)
    if not pdf_data:
        return "Error generating PDF", 500

    response = make_response(pdf_data)
    response.headers['Content-Type'] = 'application/pdf'
    safe_name = (a.patient.name or a.patient.phone).replace(' ', '_')
    response.headers['Content-Disposition'] = f'inline; filename={atype}_report_{safe_name}.pdf'
    return response


@reports_bp.route('/patient/<phone>')
@login_required
def patient_report(phone):
    patient = Patient.query.filter_by(phone=phone).first_or_404()
    assessments = patient.all_assessments()
    return render_template('reports/patient_report.html', patient=patient, assessments=assessments)


@reports_bp.route('/patient/<phone>/pdf')
@login_required
def patient_report_pdf(phone):
    patient = Patient.query.filter_by(phone=phone).first_or_404()
    assessments = patient.all_assessments()

    pdf_data = render_pdf('reports/patient_report.html', patient=patient, assessments=assessments)
    if not pdf_data:
        return "Error generating PDF", 500

    response = make_response(pdf_data)
    response.headers['Content-Type'] = 'application/pdf'
    safe_name = (patient.name or patient.phone).replace(' ', '_')
    response.headers['Content-Disposition'] = f'inline; filename=patient_report_{safe_name}.pdf'
    return response


@reports_bp.route('/patient/<phone>/print')
@login_required
def patient_report_print(phone):
    patient = Patient.query.filter_by(phone=phone).first_or_404()
    assessments = patient.all_assessments()
    # Fallback to standard patient report HTML since print template is handled in CSS media query anyway
    return render_template('reports/patient_report.html', patient=patient, assessments=assessments)


@reports_bp.route('/export/patients')
@login_required
def export_patients():
    pts = Patient.query.order_by(Patient.updated_at.desc()).all()

    def generate():
        data = StringIO()
        writer = csv.writer(data)
        # Write BOM to support UTF-8 in Excel
        data.write('\ufeff')
        writer.writerow(['ID', 'Name', 'Phone', 'Age', 'Sex', 'Category', 'Village', 'Registered At', 'Last Updated', 'Assessments Count'])

        for p in pts:
            count = p.twacha_assessments.count() + p.ghrana_assessments.count() + p.karna_assessments.count() + p.netra_assessments.count() + p.jihva_assessments.count()
            writer.writerow([
                p.id,
                p.name or '—',
                p.phone,
                p.age or '—',
                p.sex or '—',
                p.category or 'Patient',
                p.village or '—',
                p.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                p.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
                count
            ])
            yield data.getvalue()
            data.seek(0)
            data.truncate(0)

    response = Response(generate(), mimetype='text/csv')
    response.headers['Content-Disposition'] = 'attachment; filename=all_patients.csv'
    return response


@reports_bp.route('/export/assessments/<atype>')
@login_required
def export_assessments(atype):
    model = ASSESSMENT_MAP.get(atype)
    if not model:
        abort(404)

    assessments = model.query.filter_by(status='complete').order_by(model.updated_at.desc()).all()
    cols = [col.name for col in model.__table__.columns]

    def generate():
        data = StringIO()
        writer = csv.writer(data)
        # Write BOM to support UTF-8 in Excel
        data.write('\ufeff')
        writer.writerow(['patient_name', 'patient_phone', 'examiner_name'] + cols)

        for a in assessments:
            row_data = [
                a.patient.name or '—',
                a.patient.phone,
                a.examiner.full_name
            ]
            for col in cols:
                row_data.append(getattr(a, col))
            writer.writerow(row_data)
            yield data.getvalue()
            data.seek(0)
            data.truncate(0)

    response = Response(generate(), mimetype='text/csv')
    response.headers['Content-Disposition'] = f'attachment; filename=all_{atype}_assessments.csv'
    return response


@reports_bp.route('/bulk-export', methods=['GET', 'POST'])
@login_required
def bulk_export():
    if request.method == 'POST':
        patient_ids = request.form.getlist('patient_ids')
        if not patient_ids:
            flash('No patients selected for export.', 'warning')
            return redirect(url_for('reports.bulk_export'))

        patients = Patient.query.filter(Patient.id.in_(patient_ids)).all()
        if not patients:
            flash('No matching patients found.', 'danger')
            return redirect(url_for('reports.bulk_export'))

        # Generate ZIP in memory
        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            written_filenames = set()
            for p in patients:
                assessments = p.all_assessments()
                # Generate PDF for the patient's entire report
                pdf_data = render_pdf('reports/patient_report.html', patient=p, assessments=assessments)
                if not pdf_data:
                    continue

                # Sanitize filename
                # Use patient's name if present, else fallback
                p_name = p.name or 'Unknown'
                # Clean name: remove characters invalid in zip/filesystems
                base_name = re.sub(r'[\\/*?:"<>|]', "", p_name).strip()
                if not base_name:
                    base_name = f"Patient_{p.phone or p.id}"

                filename = f"{base_name}.pdf"
                # Handle duplicate names
                counter = 1
                while filename in written_filenames:
                    filename = f"{base_name}_{counter}.pdf"
                    counter += 1
                written_filenames.add(filename)

                zip_file.writestr(filename, pdf_data)

        zip_buffer.seek(0)
        response = make_response(zip_buffer.read())
        response.headers['Content-Type'] = 'application/zip'
        response.headers['Content-Disposition'] = 'attachment; filename=all_patient_reports.zip'
        return response

    # GET request: render bulk export panel
    pts = Patient.query.order_by(Patient.name.asc()).all()
    for p in pts:
        p.assessment_count = (
            p.twacha_assessments.count() +
            p.ghrana_assessments.count() +
            p.karna_assessments.count() +
            p.netra_assessments.count() +
            p.jihva_assessments.count()
        )
    return render_template('reports/bulk_export.html', patients=pts)


@reports_bp.route('/export/all-data')
@login_required
def export_all_data():
    pts = Patient.query.order_by(Patient.updated_at.desc()).all()

    data = StringIO()
    writer = csv.writer(data)
    # Write BOM to support UTF-8 in Excel
    data.write('\ufeff')
    
    headers = [
        'Patient ID', 'Name', 'Phone', 'Age', 'Sex', 'Category', 'Village', 'Registered At',
        'Netra Status', 'Netra Date', 'Netra Examiner', 'Netra Findings',
        'Twacha Status', 'Twacha Date', 'Twacha Examiner', 'Twacha Findings',
        'Ghrana Status', 'Ghrana Date', 'Ghrana Examiner', 'Ghrana Findings',
        'Karna Status', 'Karna Date', 'Karna Examiner', 'Karna Findings',
        'Jihva Status', 'Jihva Date', 'Jihva Examiner', 'Jihva Findings'
    ]
    writer.writerow(headers)

    for p in pts:
        hstatus = p.hub_status()
        row = [
            p.id,
            p.name or '—',
            p.phone,
            p.age or '—',
            p.sex or '—',
            p.category or 'Patient',
            p.village or '—',
            p.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        ]
        
        for atype in ['netra', 'twacha', 'ghrana', 'karna', 'jihva']:
            a = hstatus.get(atype)
            if a:
                findings = a.findings_impression if atype == 'netra' else a.final_assessment
                row.extend([
                    a.status,
                    a.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
                    a.examiner.full_name,
                    findings or '—'
                ])
            else:
                row.extend(['—', '—', '—', '—'])
        
        writer.writerow(row)

    response = Response(data.getvalue(), mimetype='text/csv')
    response.headers['Content-Disposition'] = 'attachment; filename=all_patient_assessment_data.csv'
    return response

