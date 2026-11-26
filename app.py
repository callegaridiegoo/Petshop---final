from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from functools import wraps
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'petshop-manager-dev-key-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///petshop.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    celular = db.Column(db.String(30)); data_nascimento = db.Column(db.String(10)); cpf = db.Column(db.String(14))
    nivel_acesso = db.Column(db.String(30), nullable=False, default='Funcionário')
    cep = db.Column(db.String(9)); endereco = db.Column(db.String(150)); numero = db.Column(db.String(20))
    complemento = db.Column(db.String(100)); cidade = db.Column(db.String(80)); estado = db.Column(db.String(2))

class Produto(db.Model):
    id = db.Column(db.Integer, primary_key=True); nome = db.Column(db.String(120), nullable=False)
    categoria = db.Column(db.String(80), nullable=False); marca = db.Column(db.String(80)); preco = db.Column(db.Float, nullable=False)
    estoque = db.Column(db.Integer, nullable=False); fornecedor = db.Column(db.String(120))

class Servico(db.Model):
    id = db.Column(db.Integer, primary_key=True); nome = db.Column(db.String(120), nullable=False)
    descricao = db.Column(db.String(255)); preco = db.Column(db.Float, nullable=False); duracao = db.Column(db.Integer, nullable=False)
    responsavel = db.Column(db.String(120))


class Perfil(db.Model):
    id = db.Column(db.Integer, primary_key=True); nome = db.Column(db.String(80), nullable=False, unique=True)
    descricao = db.Column(db.String(255)); permissoes = db.Column(db.String(255))

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get('usuario_logado'):
            return redirect(url_for('login'))
        return fn(*args, **kwargs)
    return wrapper

with app.app_context(): db.create_all()

@app.route('/', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        # A autenticação demonstrativa pode ser substituída por uma tabela de credenciais.
        email = request.form.get('email','').strip().lower(); senha = request.form.get('senha','')
        if email == 'admin@petshop.com' and senha == 'admin123':
            session['usuario_logado'] = 'Administrador'; flash('Bem-vindo ao PetShop Manager!', 'success'); return redirect(url_for('index'))
        flash('E-mail ou senha inválidos.', 'error')
    if session.get('usuario_logado'): return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/sair')
def sair(): session.clear(); return redirect(url_for('login'))

@app.route('/dashboard')
@app.route('/inicio')
@login_required
def index():
    return render_template('index.html', total_usuarios=Usuario.query.count(), total_produtos=Produto.query.count(), total_servicos=Servico.query.count(), total_perfis=Perfil.query.count())

@app.route('/sem-menu')
def sem_menu(): return redirect(url_for('login'))

# Cadastro/listagem/edição/exclusão de entidades do sistema.
def crud_routes(endpoint, model, template_folder, fields, title):
    list_endpoint = f'listar_{endpoint}'; form_endpoint = f'cadastrar_{endpoint}'
    def listing(): return render_template(f'{template_folder}/listar.html', **{endpoint: model.query.order_by(model.id.desc()).all()})
    listing.__name__ = list_endpoint
    app.add_url_rule(f'/{endpoint}', endpoint=list_endpoint, view_func=login_required(listing))
    def form(item_id=None):
        item = model.query.get_or_404(item_id) if item_id else None
        if request.method == 'POST':
            try:
                if item is None:
                    item = model()
                for field, kind in fields.items():
                    value = request.form.get(field) or None
                    if kind == 'float' and value is not None: value = float(value)
                    elif kind == 'int' and value is not None: value = int(value)
                    setattr(item, field, value)
                db.session.add(item); db.session.commit(); flash(f'{title} salvo com sucesso!', 'success')
                return redirect(url_for(list_endpoint))
            except (ValueError, TypeError):
                db.session.rollback(); flash('Verifique os campos numéricos informados.', 'error')
        return render_template(f'{template_folder}/cadastrar.html', item=item, editando=bool(item))
    form.__name__ = form_endpoint
    app.add_url_rule(f'/{endpoint}/cadastrar', endpoint=form_endpoint, view_func=login_required(form), methods=['GET','POST'])
    edit_endpoint = f'editar_{endpoint}'
    edit_view = lambda item_id: form(item_id)
    edit_view.__name__ = edit_endpoint
    app.add_url_rule(f'/{endpoint}/<int:item_id>/editar', endpoint=edit_endpoint, view_func=login_required(edit_view), methods=['GET','POST'])
    delete_endpoint = f'excluir_{endpoint}'
    def delete(item_id):
        item = model.query.get_or_404(item_id); db.session.delete(item); db.session.commit(); flash(f'{title} excluído com sucesso!', 'success'); return redirect(url_for(list_endpoint))
    delete.__name__ = delete_endpoint
    app.add_url_rule(f'/{endpoint}/<int:item_id>/excluir', endpoint=delete_endpoint, view_func=login_required(delete), methods=['POST'])

crud_routes('usuarios', Usuario, 'usuarios', {'nome':'str','email':'str','celular':'str','data_nascimento':'str','cpf':'str','nivel_acesso':'str','cep':'str','endereco':'str','numero':'str','complemento':'str','cidade':'str','estado':'str'}, 'Usuário')
crud_routes('produtos', Produto, 'produtos', {'nome':'str','categoria':'str','marca':'str','preco':'float','estoque':'int','fornecedor':'str'}, 'Produto')
crud_routes('servicos', Servico, 'servicos', {'nome':'str','descricao':'str','preco':'float','duracao':'int','responsavel':'str'}, 'Serviço')
crud_routes('perfis', Perfil, 'perfis', {'nome':'str','descricao':'str','permissoes':'str'}, 'Perfil')

# Mantém os nomes de endpoints já utilizados pelos templates originais.
for plural, singular in [('usuarios','usuario'),('produtos','produto'),('servicos','servico'),('perfis','perfil')]:
    app.add_url_rule(f'/{plural}/cadastrar', endpoint=f'cadastrar_{singular}', view_func=app.view_functions[f'cadastrar_{plural}'], methods=['GET','POST'])
    app.add_url_rule(f'/{plural}/<int:item_id>/editar', endpoint=f'editar_{singular}', view_func=app.view_functions[f'editar_{plural}'], methods=['GET','POST'])

@app.errorhandler(404)
def nao_encontrado(error): return render_template('erro.html', codigo=404, mensagem='Página não encontrada.'), 404
@app.errorhandler(500)
def erro_servidor(error): db.session.rollback(); return render_template('erro.html', codigo=500, mensagem='Ocorreu um erro interno.'), 500

if __name__ == '__main__': app.run(debug=True)
