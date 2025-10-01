from app import db, login_manager
from flask_login import UserMixin
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    return Medico.query.get(int(user_id))

class Medico(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha = db.Column(db.String(60), nullable=False)
    prontuarios = db.relationship('Prontuario', backref='medico', lazy=True)

class Paciente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    cpf = db.Column(db.String(14), unique=True, nullable=False)
    prontuarios = db.relationship('Prontuario', backref='paciente', lazy=True)

class Medicamento(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), unique=True, nullable=False)
    prescricoes = db.relationship('Prescricao', backref='medicamento', lazy=True)

    def __repr__(self):
        return f"Medicamento('{self.nome}')"

class Prontuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    descricao = db.Column(db.Text, nullable=False)
    data_criacao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    medico_id = db.Column(db.Integer, db.ForeignKey('medico.id'), nullable=False)
    # Relacionamento: Um prontuário pode ter várias prescrições
    prescricoes = db.relationship('Prescricao', backref='prontuario', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"Prontuario('Paciente {self.paciente_id}', '{self.data_criacao}')"

class Prescricao(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    dosagem = db.Column(db.String(100), nullable=False)
    instrucoes = db.Column(db.Text, nullable=False)
    data_prescricao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    prontuario_id = db.Column(db.Integer, db.ForeignKey('prontuario.id'), nullable=False)
    medicamento_id = db.Column(db.Integer, db.ForeignKey('medicamento.id'), nullable=False)

    def __repr__(self):
        return f"Prescricao('{self.medicamento.nome}', '{self.dosagem}')"