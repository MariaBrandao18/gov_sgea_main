@echo off
setlocal

cd /d %~dp0

where python >nul 2>nul
if errorlevel 1 (
    echo ERRO: Python nao encontrado no PATH.
    pause
    exit /b 1
)

if not exist .venv (
    echo Criando ambiente virtual .venv...
    python -m venv .venv
)

call .venv\Scripts\activate.bat

echo.
echo Atualizando pip e instalando dependencias...
python -m pip install --upgrade pip
pip install -r requirements.txt

if not exist .env (
    echo Criando arquivo .env de desenvolvimento...
    (
        echo SECRET_KEY=dev-secret-key-trocar-depois
        echo DEBUG=True
        echo.
        echo DB_NAME=sgea
        echo DB_USER=sgea
        echo DB_PASSWORD=sgea
        echo DB_HOST=localhost
        echo DB_PORT=5432
        echo.
        echo EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
        echo EMAIL_HOST=localhost
        echo EMAIL_PORT=1025
        echo EMAIL_USE_TLS=False
        echo EMAIL_HOST_USER=
        echo EMAIL_HOST_PASSWORD=
        echo DEFAULT_FROM_EMAIL=no-reply@sgea.local
    )> .env
    echo .env criado.
)

echo.
echo Subindo container do Postgres via Docker...
docker compose up -d db

if errorlevel 1 (
    echo.
    echo ERRO ao executar "docker compose".
    echo Verifique se o Docker Desktop esta instalado e em execucao.
    pause
    exit /b 1
)

echo.
echo Aguardando o Postgres iniciar...
timeout /t 8 /nobreak >nul

echo.
echo Rodando migracoes do Django...
python manage.py migrate

if errorlevel 1 (
    echo.
    echo ERRO ao rodar migrate. Verifique as mensagens acima.
    pause
    exit /b 1
)

echo.
echo Criando usuarios e eventos de demonstracao...
python manage.py shell < scripts\demo_data.py

echo.
echo ==========================================
echo  TUDO PRONTO!
echo  Acesse: http://localhost:8000
echo.
echo  Usuarios de DEMO:
echo     admin  / 123456  (admin)
echo     prof   / 123456  (teacher)
echo     aluno  / 123456  (student)
echo ==========================================
echo.

python manage.py runserver 8000


endlocal
