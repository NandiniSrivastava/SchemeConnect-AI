# AWS EC2 Deployment — Indian Government Welfare Schemes Portal

This folder contains files to run the Flask app on **AWS EC2** using **Gunicorn** and **systemd**.

## Contents

| File | Description |
|------|-------------|
| **[indian-gov-schemes.service](indian-gov-schemes.service)** | systemd unit file. Install under `/etc/systemd/system/` and enable to run the app as a service. |
| **[deploy.sh](deploy.sh)** | Script to run on EC2 after code is in place: install deps, ensure metadata, install service, restart. |
| **[README.md](README.md)** | This file — setup and run instructions. |

**Gunicorn config** is in the project root: **[../gunicorn.py](../gunicorn.py)**. The app binds to `0.0.0.0:8000` by default.

---

## Prerequisites on EC2

- **AMI:** Ubuntu 22.04 LTS (or similar)
- **Instance:** t3.small or larger (enough RAM for scikit-learn + model)
- **Security group:** Inbound TCP **22** (SSH), **8000** (app) or **80** (if you put Nginx in front)

---

## 1. Launch EC2 and SSH

```bash
ssh -i your-key.pem ubuntu@<EC2_PUBLIC_IP>
```

---

## 2. Install system dependencies

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv
```

---

## 3. Deploy the project

**Option A — Git (recommended)**

```bash
cd /home/ubuntu
git clone <YOUR_REPO_URL> Indian_Gov_Schemes
cd Indian_Gov_Schemes
```

**Option B — Upload with SCP/rsync**

From your machine:

```bash
rsync -avz -e "ssh -i your-key.pem" --exclude venv --exclude __pycache__ --exclude .git ./ ubuntu@<EC2_IP>:/home/ubuntu/Indian_Gov_Schemes/
```

Then on EC2:

```bash
cd /home/ubuntu/Indian_Gov_Schemes
```

---

## 4. Python virtual environment and dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirenments.txt
```

---

## 5. Build model / metadata (if not already in repo)

You need `model_output/schemes_metadata.json` (and optionally `scheme_model.pkl`).

```bash
source venv/bin/activate
# Metadata only (no sklearn; lighter)
python -m model_training.build_metadata_only

# Or full model (requires enough RAM)
# python -m model_training.run_training
```

---

## 6. Configure environment (OpenAI key)

```bash
mkdir -p test_local
nano test_local/.env
```

Add:

```
OPENAI_API_KEY=sk-proj-your-key-here
```

Save and exit.

---

## 7. Test Gunicorn manually

```bash
source venv/bin/activate
gunicorn -c gunicorn.py app:app
```

In another terminal (or from your browser): `http://<EC2_PUBLIC_IP>:8000`. Stop with `Ctrl+C` when done.

---

## 8. Install and enable the systemd service

**Copy the service file** (adjust paths if your app is not under `/home/ubuntu/Indian_Gov_Schemes`):

```bash
sudo cp /home/ubuntu/Indian_Gov_Schemes/aws_deployment/indian-gov-schemes.service /etc/systemd/system/
```

If your **user** or **path** is different, edit the service file:

```bash
sudo nano /etc/systemd/system/indian-gov-schemes.service
```

Update:

- `User=` and `Group=` (e.g. `ubuntu`)
- `WorkingDirectory=` and `Environment="PATH=.../venv/bin"` and `ExecStart=.../venv/bin/gunicorn ...`

Then:

```bash
sudo systemctl daemon-reload
sudo systemctl enable indian-gov-schemes
sudo systemctl start indian-gov-schemes
sudo systemctl status indian-gov-schemes
```

---

## 9. Quick redeploy (after first-time setup)

After pulling new code or changing config:

```bash
cd /home/ubuntu/Indian_Gov_Schemes
bash aws_deployment/deploy.sh
```

This installs dependencies, ensures metadata, copies the service file, and restarts the app.

---

## 10. Useful commands

| Task | Command |
|------|---------|
| Start | `sudo systemctl start indian-gov-schemes` |
| Stop | `sudo systemctl stop indian-gov-schemes` |
| Restart | `sudo systemctl restart indian-gov-schemes` |
| Status | `sudo systemctl status indian-gov-schemes` |
| Logs (journal) | `sudo journalctl -u indian-gov-schemes -f` |

---

## 11. Optional: Nginx reverse proxy (port 80)

To serve on port 80 and optionally add HTTPS later:

```bash
sudo apt install -y nginx
sudo nano /etc/nginx/sites-available/indian-gov-schemes
```

Add:

```nginx
server {
    listen 80;
    server_name _;  # or your domain
    client_max_body_size 10M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 60s;
        proxy_read_timeout 120s;
    }
}
```

Enable and reload:

```bash
sudo ln -s /etc/nginx/sites-available/indian-gov-schemes /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

Open **port 80** in the EC2 security group and use `http://<EC2_IP>`.

---

## 12. Port summary

| Mode | Port | URL |
|------|------|-----|
| Gunicorn only | 8000 | `http://<EC2_IP>:8000` |
| Nginx proxy | 80 | `http://<EC2_IP>` |

**Gunicorn config** (`gunicorn.py` in project root): `bind = "0.0.0.0:8000"`, workers = CPU*2+1, timeout 120s.
