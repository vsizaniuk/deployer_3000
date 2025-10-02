venv/Scripts/python.exe .\create_users.py -n postgres -d postgres -p ****
venv/Scripts/python.exe .\main.py -n service -p service
venv/Scripts/python.exe .\main.py -n service -p service --include_files=activate.sql
venv/Scripts/python.exe .\revoke_su.py -n postgres -d postgres -p ****
