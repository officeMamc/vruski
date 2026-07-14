from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    designation = db.Column(db.String(150))
    email = db.Column(db.String(120), nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')
    username = db.Column(db.String(80), nullable=False)

    twacha_assessments = db.relationship('TwachaAssessment', backref='examiner', lazy='dynamic')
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


class Patient(db.Model):
    __tablename__ = 'patients'

    age = db.Column(db.String(10))
    category = db.Column(db.String(50), default='Patient')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    name = db.Column(db.String(150))
    phone = db.Column(db.String(15), nullable=False)
    sex = db.Column(db.String(10))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    village = db.Column(db.String(150))

    twacha_assessments = db.relationship('TwachaAssessment', backref='patient', lazy='dynamic')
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


class TwachaAssessment(db.Model):
    __tablename__ = 'twacha_assessments'

    advice_ayurvedic_treatment = db.Column(db.Boolean, default=False)
    advice_balanced_diet = db.Column(db.Boolean, default=False)
    advice_dermatology = db.Column(db.Boolean, default=False)
    advice_dinacharya = db.Column(db.Boolean, default=False)
    advice_drink_water = db.Column(db.Boolean, default=False)
    advice_personal_hygiene = db.Column(db.Boolean, default=False)
    advice_sun_exposure = db.Column(db.Boolean, default=False)
    advice_other = db.Column(db.String(300))
    assessment_date = db.Column(db.String(20))
    bathing_habits = db.Column(db.String(200))
    chemical_exposure = db.Column(db.String(5))
    colour = db.Column(db.String(200))
    complexion_varna = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    diet = db.Column(db.String(20))
    distribution = db.Column(db.String(300))
    dosha_involvement = db.Column(db.String(50))
    dryness = db.Column(db.String(5))
    dushya = db.Column(db.String(200))
    edema = db.Column(db.String(10))
    elasticity = db.Column(db.String(10))
    examiner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    final_assessment = db.Column(db.String(30))
    hist_allergy = db.Column(db.String(5))
    hist_family_skin_disease = db.Column(db.String(5))
    hist_itching = db.Column(db.String(5))
    hist_other_relevant = db.Column(db.String(500))
    hist_prev_treatment = db.Column(db.String(5))
    hist_skin_disease = db.Column(db.String(5))
    hist_skin_disease_details = db.Column(db.String(300))
    hist_skin_infection = db.Column(db.String(5))
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    lesions = db.Column(db.String(200))
    lustre = db.Column(db.String(10))
    moisture = db.Column(db.String(20))
    occupation = db.Column(db.String(200))
    oiliness = db.Column(db.String(5))
    palpation_temperature = db.Column(db.String(10))
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    possible_twacha_vikara = db.Column(db.String(500))
    prakriti = db.Column(db.String(100))
    rash = db.Column(db.String(10))
    roughness = db.Column(db.String(5))
    scaling = db.Column(db.String(10))
    skin_turgor = db.Column(db.String(10))
    skin_type_twacha = db.Column(db.String(10))
    softness = db.Column(db.String(5))
    status = db.Column(db.String(10), default='draft')
    sunlight_exposure = db.Column(db.String(5))
    temperature_exam = db.Column(db.String(20))
    tenderness = db.Column(db.String(10))
    texture = db.Column(db.String(100))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    water_intake = db.Column(db.String(200))

    @property
    def assessment_type(self):
        return 'twacha'

    @property
    def type_label(self):
        return 'Twacha Indriya Pariksha'

    @property
    def type_icon(self):
        return 'Twacha'


class GhranaAssessment(db.Model):
    __tablename__ = 'ghrana_assessments'

    advice_dinacharya = db.Column(db.Boolean, default=False)
    advice_dust_smoke = db.Column(db.Boolean, default=False)
    advice_ent = db.Column(db.Boolean, default=False)
    advice_nasal_hygiene = db.Column(db.Boolean, default=False)
    advice_nasya = db.Column(db.Boolean, default=False)
    advice_no_self_medicate = db.Column(db.Boolean, default=False)
    advice_other = db.Column(db.String(300))
    advice_yoga = db.Column(db.Boolean, default=False)
    allergy = db.Column(db.String(5))
    altered_smell = db.Column(db.String(5))
    assessment_date = db.Column(db.String(20))
    chemical_exposure = db.Column(db.String(5))
    correctly_identified = db.Column(db.String(5))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    diet = db.Column(db.String(20))
    discharge = db.Column(db.String(10))
    dominant_dosha = db.Column(db.String(100))
    dosha_involvement = db.Column(db.String(50))
    dust_exposure = db.Column(db.String(5))
    examiner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    ext_deformity = db.Column(db.String(10))
    ext_redness = db.Column(db.String(10))
    ext_shape_size = db.Column(db.String(200))
    ext_swelling = db.Column(db.String(10))
    ext_tenderness = db.Column(db.String(10))
    final_assessment = db.Column(db.String(30))
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    interpretation = db.Column(db.String(50))
    left_nostril = db.Column(db.String(15))
    loss_of_smell = db.Column(db.String(5))
    mucosa = db.Column(db.String(15))
    nasal_blockage = db.Column(db.String(5))
    nasal_drops_use = db.Column(db.String(5))
    nose_bleeding = db.Column(db.String(5))
    nose_shape = db.Column(db.String(15))
    nose_size = db.Column(db.String(10))
    occupation = db.Column(db.String(200))
    odour_comments = db.Column(db.String(300))
    other_abnormalities = db.Column(db.String(300))
    other_history = db.Column(db.String(500))
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    polyps = db.Column(db.String(10))
    possible_ghrana_vikara = db.Column(db.String(500))
    prakriti = db.Column(db.String(100))
    prev_nasal_surgery = db.Column(db.String(5))
    reduced_smell = db.Column(db.String(5))
    referral_reason = db.Column(db.String(300))
    right_nostril = db.Column(db.String(15))
    running_nose = db.Column(db.String(5))
    septum = db.Column(db.String(15))
    sinusitis = db.Column(db.String(5))
    skin_type = db.Column(db.String(10))
    smell_discrimination = db.Column(db.String(15))
    smoking = db.Column(db.String(5))
    sneezing = db.Column(db.String(5))
    status = db.Column(db.String(10), default='draft')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    water_intake = db.Column(db.String(200))

    @property
    def assessment_type(self):
        return 'ghrana'

    @property
    def type_label(self):
        return 'Ghrana Indriya Pariksha'

    @property
    def type_icon(self):
        return 'Ghrana'


class KarnaAssessment(db.Model):
    __tablename__ = 'karna_assessments'

    advice_dinacharya = db.Column(db.Boolean, default=False)
    advice_ear_hygiene = db.Column(db.Boolean, default=False)
    advice_ent = db.Column(db.Boolean, default=False)
    advice_no_objects = db.Column(db.Boolean, default=False)
    advice_no_self_medicate = db.Column(db.Boolean, default=False)
    advice_noise = db.Column(db.Boolean, default=False)
    advice_other = db.Column(db.String(300))
    advice_yoga = db.Column(db.Boolean, default=False)
    assessment_date = db.Column(db.String(20))
    canal_appearance = db.Column(db.String(15))
    canal_discharge = db.Column(db.String(10))
    canal_other = db.Column(db.String(200))
    cerumen = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    diet = db.Column(db.String(20))
    dominant_dosha_karna = db.Column(db.String(100))
    dosha_involvement = db.Column(db.String(50))
    ear_cleaning_habit = db.Column(db.String(200))
    ear_colour = db.Column(db.String(15))
    ear_discharge = db.Column(db.String(5))
    ear_pain = db.Column(db.String(5))
    ear_size = db.Column(db.String(10))
    ear_skin = db.Column(db.String(10))
    ear_structure = db.Column(db.String(30))
    earphone_duration = db.Column(db.String(100))
    earphone_use = db.Column(db.String(5))
    examiner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    final_assessment = db.Column(db.String(30))
    foreign_body = db.Column(db.String(10))
    hearing_aid = db.Column(db.String(5))
    hearing_difficulty = db.Column(db.String(5))
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    interpretation = db.Column(db.String(30))
    lobe_type = db.Column(db.String(50))
    loud_noise_exposure = db.Column(db.String(5))
    occupation = db.Column(db.String(200))
    other_history = db.Column(db.String(500))
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    pinna_discharge = db.Column(db.String(10))
    pinna_other = db.Column(db.String(200))
    pinna_redness = db.Column(db.String(10))
    pinna_shape_size = db.Column(db.String(200))
    pinna_swelling = db.Column(db.String(10))
    pinna_tenderness = db.Column(db.String(10))
    possible_karna_vikara = db.Column(db.String(500))
    prakriti = db.Column(db.String(100))
    prev_ear_infection = db.Column(db.String(5))
    prev_ear_surgery = db.Column(db.String(5))
    referral_reason = db.Column(db.String(300))
    rinne_left_ac = db.Column(db.String(50))
    rinne_left_bc = db.Column(db.String(50))
    rinne_left_result = db.Column(db.String(15))
    rinne_right_ac = db.Column(db.String(50))
    rinne_right_bc = db.Column(db.String(50))
    rinne_right_result = db.Column(db.String(15))
    smoking = db.Column(db.String(5))
    status = db.Column(db.String(10), default='draft')
    surgery_type = db.Column(db.String(200))
    swimming_habit = db.Column(db.String(5))
    tinnitus = db.Column(db.String(5))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    vertigo = db.Column(db.String(5))
    water_intake = db.Column(db.String(200))
    weber_result = db.Column(db.String(25))

    @property
    def assessment_type(self):
        return 'karna'

    @property
    def type_label(self):
        return 'Karna Indriya Pariksha'

    @property
    def type_icon(self):
        return 'Karna'


class NetraAssessment(db.Model):
    __tablename__ = 'netra_assessments'

    abhishyanda = db.Column(db.String(20))
    abhishyanda_specify = db.Column(db.String(200))
    accommodation = db.Column(db.String(15))
    advice_given = db.Column(db.Text)
    advice_eye_hygiene = db.Column(db.Boolean, default=False)
    advice_no_rubbing = db.Column(db.Boolean, default=False)
    advice_tarpana_pichhu = db.Column(db.Boolean, default=False)
    advice_avoid_sunlight = db.Column(db.Boolean, default=False)
    advice_palming_trataka = db.Column(db.Boolean, default=False)
    advice_avoid_dim_light = db.Column(db.Boolean, default=False)
    advice_adequate_sleep = db.Column(db.Boolean, default=False)
    advice_limit_screen = db.Column(db.Boolean, default=False)
    advice_ent_ophthalmology = db.Column(db.Boolean, default=False)
    advice_balanced_diet = db.Column(db.Boolean, default=False)
    advice_protective_eyewear = db.Column(db.Boolean, default=False)
    advice_other = db.Column(db.String(300))
    akriti = db.Column(db.String(20))
    akriti_specify = db.Column(db.String(200))
    anterior_chamber = db.Column(db.String(15))
    ashru = db.Column(db.String(20))
    ashru_specify = db.Column(db.String(200))
    assessment_date = db.Column(db.String(20))
    cheshta = db.Column(db.String(20))
    cheshta_specify = db.Column(db.String(200))
    colour_vision = db.Column(db.String(15))
    conjunctiva = db.Column(db.String(15))
    cornea = db.Column(db.String(15))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    distant_vision_difficulty = db.Column(db.String(5))
    double_vision = db.Column(db.String(5))
    drishti = db.Column(db.String(20))
    drishti_specify = db.Column(db.String(200))
    examiner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    extraocular_movements = db.Column(db.String(20))
    extraocular_specify = db.Column(db.String(200))
    eye_disease_history = db.Column(db.String(5))
    eye_itching = db.Column(db.String(5))
    eye_pain = db.Column(db.String(5))
    eye_redness = db.Column(db.String(5))
    eye_watering = db.Column(db.String(5))
    eyebrows = db.Column(db.String(15))
    eyelashes = db.Column(db.String(15))
    eyelids = db.Column(db.String(15))
    family_eye_disease = db.Column(db.String(5))
    findings_impression = db.Column(db.Text)
    fundus_abnormality = db.Column(db.String(300))
    headache_eye = db.Column(db.String(5))
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    iop_left = db.Column(db.String(30))
    iop_right = db.Column(db.String(30))
    iris = db.Column(db.String(15))
    lacrimal_apparatus = db.Column(db.String(15))
    lens = db.Column(db.String(15))
    macula = db.Column(db.String(200))
    near_vision_difficulty = db.Column(db.String(5))
    netra_varna = db.Column(db.String(20))
    netra_varna_specify = db.Column(db.String(200))
    nystagmus = db.Column(db.String(15))
    ocular_motility = db.Column(db.String(15))
    optic_disc = db.Column(db.String(200))
    orbital_exam = db.Column(db.String(15))
    orbital_specify = db.Column(db.String(200))
    other_eye_history = db.Column(db.String(500))
    other_test = db.Column(db.String(200))
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    pupil = db.Column(db.String(15))
    pupillary_consensual = db.Column(db.String(15))
    pupillary_direct = db.Column(db.String(15))
    raga = db.Column(db.String(20))
    raga_specify = db.Column(db.String(200))
    retina = db.Column(db.String(200))
    retinal_vessels = db.Column(db.String(200))
    schirmer_left = db.Column(db.String(30))
    schirmer_right = db.Column(db.String(30))
    sclera = db.Column(db.String(15))
    shopha = db.Column(db.String(20))
    shopha_specify = db.Column(db.String(200))
    slit_lamp = db.Column(db.String(300))
    spectacles_use = db.Column(db.String(5))
    squint = db.Column(db.String(15))
    status = db.Column(db.String(10), default='draft')
    systemic_illness = db.Column(db.String(5))
    tbut = db.Column(db.String(30))
    trauma_history = db.Column(db.String(5))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    va_distance_left = db.Column(db.String(30))
    va_distance_right = db.Column(db.String(30))
    va_near_left = db.Column(db.String(30))
    va_near_right = db.Column(db.String(30))
    vedana = db.Column(db.String(20))
    vedana_specify = db.Column(db.String(200))
    visual_fields = db.Column(db.String(30))
    visual_fields_defect = db.Column(db.String(200))

    @property
    def assessment_type(self):
        return 'netra'

    @property
    def type_label(self):
        return 'Netra Pariksha'

    @property
    def type_icon(self):
        return 'Netra'


class JihvaAssessment(db.Model):
    __tablename__ = 'jihva_assessments'

    advice_avoid_spicy = db.Column(db.Boolean, default=False)
    advice_avoid_tobacco = db.Column(db.Boolean, default=False)
    advice_balanced_diet = db.Column(db.Boolean, default=False)
    advice_clean_tongue = db.Column(db.Boolean, default=False)
    advice_dental_ent = db.Column(db.Boolean, default=False)
    advice_dinacharya = db.Column(db.Boolean, default=False)
    advice_drink_water = db.Column(db.Boolean, default=False)
    advice_oral_hygiene = db.Column(db.Boolean, default=False)
    advice_other = db.Column(db.String(300))
    advice_yoga = db.Column(db.Boolean, default=False)
    alcohol_use = db.Column(db.String(5))
    assessment_date = db.Column(db.String(20))
    bad_breath = db.Column(db.String(5))
    brushing_frequency = db.Column(db.String(30))
    burning_sensation = db.Column(db.String(5))
    coating_distribution = db.Column(db.String(15))
    colour_other = db.Column(db.String(200))
    cracks = db.Column(db.String(10))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    diabetes = db.Column(db.String(5))
    diet = db.Column(db.String(20))
    difficulty_speech = db.Column(db.String(5))
    difficulty_swallowing = db.Column(db.String(5))
    difficulty_taste = db.Column(db.String(5))
    dominant_dosha_jihva = db.Column(db.String(100))
    dosha_involvement = db.Column(db.String(50))
    dry_mouth = db.Column(db.String(5))
    examiner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    excess_salivation = db.Column(db.String(5))
    final_assessment = db.Column(db.String(30))
    fissures = db.Column(db.String(10))
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    indentations = db.Column(db.String(10))
    interpretation = db.Column(db.String(100))
    jihva_coating = db.Column(db.String(200))
    jihva_colour = db.Column(db.String(200))
    jihva_moisture = db.Column(db.String(10))
    jihva_movement = db.Column(db.String(15))
    jihva_shape = db.Column(db.String(200))
    jihva_size = db.Column(db.String(10))
    jihva_tenderness = db.Column(db.String(10))
    loss_of_taste = db.Column(db.String(5))
    occupation = db.Column(db.String(200))
    oral_hygiene = db.Column(db.String(5))
    other_history = db.Column(db.String(500))
    pain_tongue = db.Column(db.String(5))
    papillae = db.Column(db.String(20))
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    possible_jihva_vikara = db.Column(db.String(500))
    prakriti = db.Column(db.String(100))
    prakriti_coating = db.Column(db.String(15))
    prakriti_colour = db.Column(db.String(15))
    prakriti_texture = db.Column(db.String(15))
    prakriti_thickness = db.Column(db.String(15))
    prev_oral_surgery = db.Column(db.String(5))
    referral_reason = db.Column(db.String(300))
    smoking_tobacco = db.Column(db.String(5))
    spicy_food_intake = db.Column(db.String(15))
    status = db.Column(db.String(10), default='draft')
    surface_other = db.Column(db.String(200))
    swelling = db.Column(db.String(10))
    taste_astringent = db.Column(db.String(15))
    taste_bitter = db.Column(db.String(15))
    taste_pungent = db.Column(db.String(15))
    taste_salty = db.Column(db.String(15))
    taste_sour = db.Column(db.String(15))
    taste_sweet = db.Column(db.String(15))
    tea_coffee = db.Column(db.String(5))
    tongue_cleaning_habit = db.Column(db.String(20))
    tongue_ulcer = db.Column(db.String(5))
    ulcer = db.Column(db.String(10))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    water_intake = db.Column(db.String(200))

    @property
    def assessment_type(self):
        return 'jihva'

    @property
    def type_label(self):
        return 'Jihva Indriya Pariksha'

    @property
    def type_icon(self):
        return 'Jihva'


