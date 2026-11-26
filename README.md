# PetShop Manager — Projeto Flask

Sistema acadêmico de gerenciamento de pet shop, mantendo o layout, as cores e os componentes visuais originais do projeto.

## Funcionalidades

- Login e encerramento de sessão.
- Cadastro, listagem, edição e exclusão de usuários.
- Cadastro, listagem, edição e exclusão de produtos.
- Cadastro, listagem, edição e exclusão de serviços.
- Cadastro, listagem, edição e exclusão de perfis de acesso.
- Páginas de erro 404 e 500.
- Persistência em SQLite por padrão.

## Requisitos

- Python 3.10+

## Instalação no Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Se o PowerShell bloquear o `Activate.ps1`, use:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

Acesse http://127.0.0.1:5000

## Acesso demonstrativo

- E-mail: `admin@petshop.com`
- Senha: `admin123`

Altere a chave `SECRET_KEY` por variável de ambiente antes de publicar o sistema. O login atual é demonstrativo e utiliza credenciais fixas; não representa autenticação adequada para produção.

## Banco de dados

Por padrão, o banco SQLite `petshop.db` é criado automaticamente na primeira execução. É possível informar outra URI SQLAlchemy pela variável `DATABASE_URL`.

## Rotas principais

- `/` — login
- `/dashboard` — dashboard
- `/usuarios` e `/usuarios/cadastrar`
- `/produtos` e `/produtos/cadastrar`
- `/servicos` e `/servicos/cadastrar`
- `/perfis` e `/perfis/cadastrar`
- `/sair` — encerrar sessão
