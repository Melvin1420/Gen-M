# Deployment (Ubuntu 24.04)

Nginx (HTTPS 443; port 80 redirects) -> Uvicorn (127.0.0.1:8000, run by systemd) -> MySQL.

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
Create a self-signed certificate (valid 365 days; rerun to renew).
The private key must never be committed.
```bash
sudo openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
  -keyout /etc/ssl/private/gen-m.key -out /etc/ssl/certs/gen-m.crt \
  -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
sudo cp deploy/gen-m.nginx.conf /etc/nginx/sites-available/gen-m
sudo ln -sf /etc/nginx/sites-available/gen-m /etc/nginx/sites-enabled/gen-m
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
```

## Verify and troubleshoot
```bash
systemctl status gen-m
curl -I http://localhost/    # expect 301
curl -kI https://localhost/  # expect 200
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
The certificate is self-signed, so browsers show a warning. It is suitable
for local use only; use a certificate from a trusted CA for real users.
