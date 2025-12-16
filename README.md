# SGEA - Sistema de Gestão de Eventos Acadêmicos

Aplicação web em Django para cadastro, inscrição e certificação de eventos acadêmicos, utilizando o Design System GOV.br na interface.

## Funcionalidades

### Eventos

- Listagem, busca por título/descrição/local/responsável

- Detalhe do evento com status (agendado/em andamento/finalizado)

- CRUD para administradores/organizadores

- Controle de vagas e inscrições dos usuários

### Inscrições do usuário

- Página “Minhas inscrições” com ações contextuais

- Emitir certificado quando o evento estiver finalizado

### Certificados

- Emissão (POST) após o evento finalizado.

### Contas

- Login/Logout, recuperação de senha (auth padrão do Django)

- Criar conta (público)

- Meu perfil: visualizar e editar dados da própria conta

- Administração de usuários (somente staff): listar, buscar, editar, ativar/desativar, perfis e permissões

### Interface GOV.BR

- Cabeçalho com menu hambúrguer retrátil

- Busca retrátil por eventos (ícone de lupa)

- Tabelas, cards, mensagens e botões conforme o DS GOV.BR

## Arquitetura

- accounts/ – Usuários, telas de signup, meu perfil, gestão de usuários para staff.

- events/ – Eventos e inscrições:

    Event (campos: type, titulo, dt_inicio, dt_fim, local, capacidade, descricao, admin)

    Registration (unique_together = (user, event))

    Propriedade Event.slots_left para vagas restantes

- certificates/ – Emissão de certificados para inscritos após o término.

### Perfis e permissões:

- student: padrão para novos cadastros.

- organizer: pode criar/editar eventos.

- staff (is_staff=True): acesso a gestão de usuários e a ações administrativas.

- superuser: acesso total.

## Requisitos

- Python 3.12+

- Django 4/5 (compatível)

- PostgreSQL 14+ (recomendado) ou SQLite para desenvolvimento rápido

- Node não é obrigatório (front via CDN do DS GOV.BR)

## Configuração

### Variáveis de ambiente

 - Crie um arquivo .env na raiz do projeto, podendo utilizar o template .env.example utilizando o comando:
    cp .env.example .env
    alterando as credenciais conforme a necessidade.

        DEBUG=True
        SECRET_KEY=Uma_Chave_Secreta
        DB_NAME=Nome_do_Banco
        DB_USER=Usuario_do_Banco
        DB_PASSWORD=Senha_do_Banco
        DB_HOST=127.0.0.1
        DB_PORT=5432

### Banco de dados

- docker-compose.yml

        services:
            db:
                image: postgres:16
                environment:
                POSTGRES_DB: ${DB_NAME}
                POSTGRES_USER: ${DB_USER}
                POSTGRES_PASSWORD: ${DB_PASSWORD}
                ports:
                - "${DB_PORT}:${DB_PORT}"
                volumes:
                - pgdata:/var/lib/postgresql/data

            volumes:
            pgdata:

- subir o banco
    no bash:
    para a instalação:

        sudo apt-get update
        sudo apt-get install -y ca-certificates curl gnupg

        sudo install -m 0755 -d /etc/apt/keyrings
        curl -fsSL https://download.docker.com/linux/ubuntu/gpg | \
        sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
        echo \
        "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
        https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" | \
        sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
        
        sudo apt-get update

        sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

        sudo usermod -aG docker $USER

    rode com:

        docker compose up -d

### Ambiente Virtual e dependências
- no bash:

        sudo apt update
        sudo apt install pkg-config libcairo2-dev
        sudo apt install python3 python3-venv python3-pip
        python -m venv venv
        . venv/bin/activate
        pip install -r requirements.txt

### Migrações e Superusuário
- no bash:

        python manage.py makemigrations
        python manage.py migrate
        python manage.py createsuperuser

### Rodar o Servidor:

    python manage.py runserver

## Acesso e rotas principais

- Admin Django: /admin/

- Autenticação:

    Login: 
     

    Logout (POST): /accounts/logout/

    Recuperar senha: /accounts/password_reset/

-Cadastro: /signup/

- Meu perfil:

    Ver: /perfil/

    Editar: /perfil/editar/

- Eventos:

    Listar/Buscar: /events/ (?q=...)

    Detalhar: /events/<id>/

    Criar/Editar/Excluir: restrito a organizer/staff/admin do evento

    Minhas inscrições: /events/minhas

    Inscrever/cancelar: POST nas rotas respectivas

- Certificados:

    Emitir: POST em /certificates/<event_id>/emitir (disponível quando o evento finaliza)

## Interface (Design System GOV.BR)

- Header

    Menu hambúrguer retrátil (mobile e desktop)

    Busca retrátil (ícone de lupa)

    Botões de acesso, “Criar conta” e atalho para “Meu perfil”

- Páginas padronizadas

    Listas com br-table

    Cards (br-card) para detalhes e formulários

    Mensagens com br-message (info/success/warning/danger)

    Botões br-button em tamanhos x-small/small/…

    ## API

    ### Access Token
    `bash`
    curl -X POST http://localhost:8000/api/token/ \
        -H "Content-Type: application/json" \
        -d '{
            "username": "aluno",
            "password": "123456"
        }'

    `Windows`

    wget --method=POST \
        --header="Content-Type: application/json" \
        --body-data='{
            "username": "aluno",
            "password": "123456"
        }' \
        -O - \
        http://localhost:8000/api/token/


    ### List Events

    `bash`
    curl http://localhost:8000/api/eventos/ \
        -H "Authorization: Bearer _Token_"


    `Windows`

    wget \
        --header="Authorization: Bearer _Token_" \
        -O - \
        http://localhost:8000/api/eventos/

    
    ### Inscrever
    `bash`
    curl -X POST http://localhost:8000/api/eventos/1/inscrever/ \
        -H "Authorization: Bearer _Token_" \
        -H "Content-Type: application/json"

    `Windows`

    wget --method=POST \
        --header="Authorization: Bearer _Token_" \
        --header="Content-Type: application/json" \
        --body-data='' \
        -O - \
        http://localhost:8000/api/eventos/1/inscrever/

    ## Rodar DEMO

    .\setup_demo.bat


    python manage.py shell -c "from scripts.demo_data import create_demo_data; create_demo_data()"

  ## Autores

  [@pedroalbuquerque1](https://github.com/pedroalbuquerque1) <br>
  [@MariaBrandao18](https://github.com/MariaBrandao18)
