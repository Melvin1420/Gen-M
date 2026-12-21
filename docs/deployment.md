# Deployment (Ubuntu 24.04)

Nginx (port 80) -> Uvicorn (127.0.0.1:8000, run by systemd) -> MySQL.

## Prerequisites
- Python 3.12, MySQL 8.0, Git, systemd
- `sudo apt update && sudo apt install -y nginx python3-venv`

## 1. Application
```bash
git clone https://github.com/Melvin1420/Gen-M.git ~/Gen-M
cd ~/Gen-M
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Create the database and a scoped user, then copy `.env.example` to `.env`
and set real values. Never commit `.env`.
```bash
alembic upgrade head
python scripts/create_admin.py
```

## 2. Service
Edit `User`, `WorkingDirectory` and `ExecStart` in `deploy/gen-m.service`
to match your user and clone path.
```bash
sudo cp deploy/gen-m.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now gen-m
```

## 3. Nginx
```bash
sudo cp deploy/gen-m.nginx.conf /etc/nginx/sites-available/gen-m
sudo ln -sf /etc/nginx/sites-available/gen-m /etc/nginx/sites-enabled/gen-m
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl
cat > docs/deployment.md << 'EOF'
# Deployment (Ubuntu 24.04)

Nginx (port 80) -> Uvicorn (127.0.0.1:8000, run by systemd) -> MySQL.

## Prerequisites
- Python 3.12, MySQL 8.0, Git, systemd
- `sudo apt update && sudo apt install -y nginx python3-venv`

## 1. Application
```bash
git clone https://github.com/Melvin1420/Gen-M.git ~/Gen-M
cd ~/Gen-M
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Create the database and a scoped user, then copy `.env.example` to `.env`
and set real values. Never commit `.env`.
```bash
alembic upgrade head
python scripts/create_admin.py
```

## 2. Service
Edit `User`, `WorkingDirectory` and `ExecStart` in `deploy/gen-m.service`
to match your user and clone path.
```bash
sudo cp deploy/gen-m.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now gen-m
```

## 3. Nginx
```bash
sudo cp deploy/gen-m.nginx.conf /etc/nginx/sites-available/gen-m
sudo ln -sf /etc/nginx/sites-available/gen-m /etc/nginx/sites-enabled/gen-m
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
```

## Verify and troubleshoot
```bash
systemctl status gen-m
curl -I http://localhost/
journalctl -u gen-m -n 50
sudo tail -n 50 /var/log/nginx/error.log
```

## Updating
```bash
git pull
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
sudo systemctl restart gen-m
```

## Limitations
HTTP only. Add TLS before exposing this beyond a trusted machine, because
logins and tokens would otherwise travel in plain text.
