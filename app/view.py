# app/view.py
# Contém toda a lógica de rotas e os formulários.

from app import app, db
# CORREÇÃO: Importando os modelos do arquivo 'app.models'
from app.models import Medico, Paciente, Prontuario, Medicamento, Prescricao
from flask import render_template, redirect, url_for, flash
from flask_login import login_user, current_user, logout_user, login_required
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, Length
from wtforms_sqlalchemy.fields import QuerySelectField

# --- Formulários WTForms ---

class CadastroMedicoForm(FlaskForm):
    nome = StringField('Nome Completo', validators=[DataRequired(), Length(min=3, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    senha = PasswordField('Senha', validators=[DataRequired(), Length(min=4)])
    confirmar_senha = PasswordField('Confirmar Senha', validators=[DataRequired(), EqualTo('senha')])
    submit = SubmitField('Cadastrar')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    senha = PasswordField('Senha', validators=[DataRequired()])
    submit = SubmitField('Entrar')

class PacienteForm(FlaskForm):
    nome = StringField('Nome Completo do Paciente', validators=[DataRequired()])
    cpf = StringField('CPF', validators=[DataRequired(), Length(min=11, max=14)])
    submit = SubmitField('Cadastrar Paciente')

class ProntuarioForm(FlaskForm):
    descricao = TextAreaField('Descrição do Atendimento', validators=[DataRequired()])
    submit = SubmitField('Adicionar Prontuário')

class MedicamentoForm(FlaskForm):
    nome = StringField('Nome do Medicamento', validators=[DataRequired()])
    submit = SubmitField('Cadastrar Medicamento')

def medicamento_query():
    return Medicamento.query.order_by(Medicamento.nome)

class PrescricaoForm(FlaskForm):
    medicamento = QuerySelectField('Medicamento',
                                   query_factory=medicamento_query,
                                   get_label='nome',
                                   allow_blank=False,
                                   validators=[DataRequired()])
    dosagem = StringField('Dosagem', validators=[DataRequired()], render_kw={"placeholder": "Ex: 1 comprimido, 2 vezes ao dia"})
    instrucoes = TextAreaField('Instruções', validators=[DataRequired()], render_kw={"placeholder": "Ex: Tomar após as refeições por 7 dias"})
    submit = SubmitField('Adicionar Prescrição')


# --- Rotas da Aplicação ---

@app.route('/')
@app.route('/index')
@login_required
def homepage():
    pacientes = Paciente.query.order_by(Paciente.nome).all()
    return render_template('index.html', title='Home', pacientes=pacientes)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('homepage'))
    form = LoginForm()
    if form.validate_on_submit():
        medico = Medico.query.filter_by(email=form.email.data).first()
        if medico and medico.senha == form.senha.data:
            login_user(medico)
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('homepage'))
        else:
            flash('Falha no login. Verifique seu email e senha.', 'danger')
    return render_template('login.html', title='Login', form=form)

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if current_user.is_authenticated:
        return redirect(url_for('homepage'))
    form = CadastroMedicoForm()
    if form.validate_on_submit():
        medico_existente = Medico.query.filter_by(email=form.email.data).first()
        if medico_existente:
            flash('Este email já está cadastrado. Tente outro.', 'warning')
            return redirect(url_for('cadastro'))

        novo_medico = Medico(nome=form.nome.data, email=form.email.data, senha=form.senha.data)
        db.session.add(novo_medico)
        db.session.commit()
        flash('Sua conta foi criada! Você já pode fazer login.', 'success')
        return redirect(url_for('login'))
    return render_template('cadastro.html', title='Cadastro', form=form)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/cadastrar_paciente', methods=['GET', 'POST'])
@login_required
def cadastrar_paciente():
    form = PacienteForm()
    if form.validate_on_submit():
        novo_paciente = Paciente(nome=form.nome.data, cpf=form.cpf.data)
        db.session.add(novo_paciente)
        db.session.commit()
        flash('Paciente cadastrado com sucesso!', 'success')
        return redirect(url_for('homepage'))
    return render_template('cadastrar_paciente.html', title='Novo Paciente', form=form)

@app.route('/paciente/<int:paciente_id>', methods=['GET', 'POST'])
@login_required
def ver_paciente(paciente_id):
    paciente = Paciente.query.get_or_404(paciente_id)
    form = ProntuarioForm()
    if form.validate_on_submit():
        novo_prontuario = Prontuario(descricao=form.descricao.data, paciente=paciente, medico=current_user)
        db.session.add(novo_prontuario)
        db.session.commit()
        flash('Novo prontuário adicionado com sucesso!', 'success')
        return redirect(url_for('ver_paciente', paciente_id=paciente.id))
    
    prontuarios = Prontuario.query.filter_by(paciente_id=paciente.id).order_by(Prontuario.data_criacao.desc()).all()
    
    return render_template('ver_paciente.html', title=f"Prontuários de {paciente.nome}", paciente=paciente, form=form, prontuarios=prontuarios)

@app.route('/medicamentos', methods=['GET', 'POST'])
@login_required
def gerenciar_medicamentos():
    form = MedicamentoForm()
    if form.validate_on_submit():
        medicamento_existente = Medicamento.query.filter_by(nome=form.nome.data).first()
        if medicamento_existente:
            flash('Este medicamento já está cadastrado.', 'warning')
        else:
            novo_medicamento = Medicamento(nome=form.nome.data)
            db.session.add(novo_medicamento)
            db.session.commit()
            flash('Medicamento cadastrado com sucesso!', 'success')
        return redirect(url_for('gerenciar_medicamentos'))
    
    medicamentos = Medicamento.query.order_by(Medicamento.nome).all()
    return render_template('medicamentos.html', title='Gerenciar Medicamentos', form=form, medicamentos=medicamentos)

@app.route('/prontuario/<int:prontuario_id>', methods=['GET', 'POST'])
@login_required
def ver_prontuario(prontuario_id):
    prontuario = Prontuario.query.get_or_404(prontuario_id)
    form = PrescricaoForm()

    if form.validate_on_submit():
        medicamento_selecionado = form.medicamento.data
        nova_prescricao = Prescricao(
            dosagem=form.dosagem.data,
            instrucoes=form.instrucoes.data,
            prontuario_id=prontuario.id,
            medicamento_id=medicamento_selecionado.id
        )
        db.session.add(nova_prescricao)
        db.session.commit()
        flash('Prescrição adicionada com sucesso!', 'success')
        return redirect(url_for('ver_prontuario', prontuario_id=prontuario.id))

    return render_template('ver_prontuario.html', title='Detalhes do Prontuário', prontuario=prontuario, form=form)
