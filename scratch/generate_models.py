import re

def clean_default(val):
    if 'datetime.utcnow' in val:
        return 'datetime.utcnow'
    if val == 'True':
        return 'True'
    if val == 'False':
        return 'False'
    if val == 'draft':
        return "'draft'"
    return val

classes = {}
current_class = None

# Parse models_inspected.txt
with open(r'C:\Users\USER8\.gemini\antigravity-ide\brain\81a5a248-dfa5-42b0-8c5b-7c2c6fab5159\scratch\models_inspected.txt', 'r', encoding='utf-8') as f:
    in_cols = False
    in_rels = False
    for line in f:
        line = line.rstrip()
        if line.startswith('Class:'):
            current_class = line.split()[-1]
            classes[current_class] = {'tablename': 'None', 'columns': [], 'relationships': [], 'methods': []}
            in_cols = False
            in_rels = False
        elif line.startswith('TableName:'):
            classes[current_class]['tablename'] = line.split()[-1]
        elif line.startswith('Columns:'):
            in_cols = True
            in_rels = False
        elif line.startswith('Relationships:'):
            in_cols = False
            in_rels = True
        elif line.startswith('Methods/Properties:'):
            in_cols = False
            in_rels = False
        elif in_cols and line.strip():
            # Parse column: col_name: type pk fk nullable default
            parts = line.strip().split(': ', 1)
            col_name = parts[0]
            col_info = parts[1]
            
            is_pk = 'PK' in col_info
            is_fk = 'FK(' in col_info
            is_nullable = 'NOT NULL' not in col_info
            
            # Extract type
            col_type = col_info.split()[0]
            
            # Extract ForeignKey target
            fk_target = None
            if is_fk:
                match = re.search(r'FK\((.*?)\)', col_info)
                if match:
                    fk_target = match.group(1)
            
            # Extract default
            default_val = None
            if 'default=' in col_info:
                default_val = col_info.split('default=')[-1].strip()
                default_val = clean_default(default_val)
                
            classes[current_class]['columns'].append({
                'name': col_name,
                'type': col_type,
                'pk': is_pk,
                'fk': fk_target,
                'nullable': is_nullable,
                'default': default_val
            })
        elif in_rels and line.strip():
            # relationship
            classes[current_class]['relationships'].append(line.strip())

# Write models.py
with open(r'c:\Users\USER8\Documents\Ayurgrama 3.0 Survey\models.py', 'w', encoding='utf-8') as out_f:
    out_f.write("""from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db

""")
    
    for cls_name, cls_data in classes.items():
        # Setup class declaration
        bases = "db.Model"
        if cls_name == "User":
            bases = "UserMixin, db.Model"
            
        out_f.write(f"class {cls_name}({bases}):\n")
        out_f.write(f"    __tablename__ = '{cls_data['tablename']}'\n\n")
        
        # Columns
        for col in cls_data['columns']:
            args = []
            
            # Type mapping
            t = col['type']
            if t.startswith('String'):
                args.append(f"db.{t}")
            elif t == 'Integer':
                args.append("db.Integer")
            elif t == 'Boolean':
                args.append("db.Boolean")
            elif t == 'DateTime':
                args.append("db.DateTime")
            elif t == 'Text':
                args.append("db.Text")
                
            if col['pk']:
                args.append("primary_key=True")
            if col['fk']:
                args.append(f"db.ForeignKey('{col['fk']}')")
            if not col['nullable']:
                args.append("nullable=False")
            if col['default']:
                args.append(f"default={col['default']}")
                
            # Add onupdate for datetime columns if applicable
            if col['name'] == 'updated_at' and t == 'DateTime':
                args.append("onupdate=datetime.utcnow")
                
            out_f.write(f"    {col['name']} = db.Column({', '.join(args)})\n")
            
        out_f.write("\n")
        
        # Relationships and custom code/methods
        if cls_name == "User":
            out_f.write("""    twacha_assessments = db.relationship('TwachaAssessment', backref='examiner', lazy='dynamic')
    ghrana_assessments = db.relationship('GhranaAssessment', backref='examiner', lazy='dynamic')
    karna_assessments = db.relationship('KarnaAssessment', backref='examiner', lazy='dynamic')
    netra_assessments = db.relationship('NetraAssessment', backref='examiner', lazy='dynamic')
    jihva_assessments = db.relationship('JihvaAssessment', backref='examiner', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        return self.role == 'admin'

    @property
    def is_teacher(self):
        return self.role == 'teacher'

    def __repr__(self):
        return f'<User {self.username} [{self.role}]>'
""")
        elif cls_name == "Patient":
            out_f.write("""    twacha_assessments = db.relationship('TwachaAssessment', backref='patient', lazy='dynamic')
    ghrana_assessments = db.relationship('GhranaAssessment', backref='patient', lazy='dynamic')
    karna_assessments = db.relationship('KarnaAssessment', backref='patient', lazy='dynamic')
    netra_assessments = db.relationship('NetraAssessment', backref='patient', lazy='dynamic')
    jihva_assessments = db.relationship('JihvaAssessment', backref='patient', lazy='dynamic')

    def all_assessments(self):
        combined = (
            list(self.netra_assessments) +
            list(self.twacha_assessments) +
            list(self.ghrana_assessments) +
            list(self.karna_assessments) +
            list(self.jihva_assessments)
        )
        return sorted(combined, key=lambda a: a.updated_at, reverse=True)

    def hub_status(self):
        order = ['netra', 'twacha', 'ghrana', 'karna', 'jihva']
        result = {}
        for atype in order:
            items = list(getattr(self, atype + '_assessments').order_by(None).all())
            complete = [a for a in items if a.status == 'complete']
            draft = [a for a in items if a.status == 'draft']
            if complete:
                result[atype] = complete[-1]
            elif draft:
                result[atype] = draft[-1]
            else:
                result[atype] = None
        return result

    def __repr__(self):
        return f'<Patient {self.phone} - {self.name}>'
""")
        elif cls_name.endswith("Assessment"):
            t_type = cls_name.replace("Assessment", "").lower()
            t_icon = ""
            t_label = ""
            if t_type == "twacha":
                t_icon = "lung" # Wait, emoji lungs is lung. Let's make it clean without emojis
                t_icon = "Twacha"
                t_label = "Twacha Indriya Pariksha"
            elif t_type == "ghrana":
                t_icon = "Ghrana"
                t_label = "Ghrana Indriya Pariksha"
            elif t_type == "karna":
                t_icon = "Karna"
                t_label = "Karna Indriya Pariksha"
            elif t_type == "netra":
                t_icon = "Netra"
                t_label = "Netra Pariksha"
            elif t_type == "jihva":
                t_icon = "Jihva"
                t_label = "Jihva Indriya Pariksha"
                
            out_f.write(f"""    @property
    def assessment_type(self):
        return '{t_type}'

    @property
    def type_label(self):
        return '{t_label}'

    @property
    def type_icon(self):
        return '{t_icon}'
""")
        out_f.write("\n\n")

print("Rebuilt models.py successfully!")
