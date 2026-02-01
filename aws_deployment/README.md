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

- **AMI:** Amazon Linux 2 / 2023 (default user: `ec2-user`) or Ubuntu 22.04 LTS
- **Instance:** t3.small or larger (enough RAM for scikit-learn + model)
- **Security group:** Inbound TCP **22** (SSH), **8000** (app) or **80** (if you put Nginx in front)

---

## 1. Launch EC2 and SSH

```bash
ssh -i your-key.pem ec2-user@<EC2_PUBLIC_IP>
```

---

## 2. Install system dependencies

**Amazon Linux 2 / 2023:**

```bash
sudo yum update -y
sudo yum install -y python3 python3-pip
```

**Ubuntu:**

```bash
sudo apt update
sudo apt install -y python3 python3-pip
```

---

## 3. Deploy the project

**Option A — Git (recommended)**

```bash
cd /home/ec2-user
git clone <YOUR_REPO_URL> Indian-Government-Schemes
cd Indian-Government-Schemes
```

**Option B — Upload with SCP/rsync**

From your machine:

```bash
rsync -avz -e "ssh -i your-key.pem" --exclude venv --exclude __pycache__ --exclude .git ./ ec2-user@<EC2_IP>:/home/ec2-user/Indian-Government-Schemes/
```

Then on EC2:

```bash
cd /home/ec2-user/Indian-Government-Schemes
```

---

## 4. Install Python dependencies

```bash
cd /home/ec2-user/Indian-Government-Schemes
pip3 install --upgrade pip
pip3 install -r requirenments.txt
```

(Use `pip3 install --user -r requirenments.txt` if you prefer user install; then Gunicorn may be at `~/.local/bin/gunicorn` — update the service file `ExecStart` to use that path.)

---

## 5. Build model / metadata (if not already in repo)

You need `model_output/schemes_metadata.json` (and optionally `scheme_model.pkl`).

```bash
# Metadata only (no sklearn; lighter)
python3 -m model_training.build_metadata_only

# Or full model (requires enough RAM)
# python3 -m model_training.run_training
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
gunicorn -c gunicorn.py app:app
```

(If `gunicorn` is not in PATH, use `python3 -m gunicorn -c gunicorn.py app:app` or the full path e.g. `/usr/local/bin/gunicorn` or `~/.local/bin/gunicorn`.)

In another terminal (or from your browser): `http://<EC2_PUBLIC_IP>:8000`. Stop with `Ctrl+C` when done.

---

## 8. Install and enable the systemd service

**Copy the service file** (adjust paths if your app is not under `/home/ec2-user/Indian-Government-Schemes`):

```bash
sudo cp /home/ec2-user/Indian-Government-Schemes/aws_deployment/indian-gov-schemes.service /etc/systemd/system/
```

If your **user** or **path** is different, edit the service file:

```bash
sudo nano /etc/systemd/system/indian-gov-schemes.service
```

Update:

- `User=` and `Group=` (e.g. `ec2-user`)
- `WorkingDirectory=` and `ExecStart=` (path to `gunicorn`, e.g. `/usr/local/bin/gunicorn` or `~/.local/bin/gunicorn` if you used `pip3 install --user`)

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
cd /home/ec2-user/Indian-Government-Schemes
bash aws_deployment/deploy.sh
```

This installs dependencies, ensures metadata, copies the service file, and restarts the app.

---

## 10. Troubleshooting

**"Failed to locate executable gunicorn: No such file or directory" (status=203/EXEC)**  
The service must run Gunicorn via Python, not the `gunicorn` script. Fix on EC2:

```bash
sudo sed -i 's|^ExecStart=.*|ExecStart=/usr/bin/python3 -m gunicorn -c gunicorn.py app:app|' /etc/systemd/system/indian-gov-schemes.service
sudo systemctl daemon-reload
sudo systemctl restart indian-gov-schemes
sudo systemctl status indian-gov-schemes
```

Or edit by hand: `sudo nano /etc/systemd/system/indian-gov-schemes.service` and set  
`ExecStart=/usr/bin/python3 -m gunicorn -c gunicorn.py app:app`

If `python3` is elsewhere (e.g. `/usr/bin/python3.7`), use that path in `ExecStart`.

---

## 11. Useful commands

| Task | Command |
|------|---------|
| Start | `sudo systemctl start indian-gov-schemes` |
| Stop | `sudo systemctl stop indian-gov-schemes` |
| Restart | `sudo systemctl restart indian-gov-schemes` |
| Status | `sudo systemctl status indian-gov-schemes` |
| Logs (journal) | `sudo journalctl -u indian-gov-schemes -f` |

---

## 12. Optional: Nginx reverse proxy (port 80)

To serve on port 80 and optionally add HTTPS later:

**Amazon Linux:** `sudo yum install -y nginx` — then create `/etc/nginx/conf.d/indian-gov-schemes.conf`  
**Ubuntu:** `sudo apt install -y nginx` — then create `/etc/nginx/sites-available/indian-gov-schemes`

```bash
# Amazon Linux:
sudo nano /etc/nginx/conf.d/indian-gov-schemes.conf
# Ubuntu:
# sudo nano /etc/nginx/sites-available/indian-gov-schemes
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

**Amazon Linux:** config is in `/etc/nginx/conf.d/`; no symlink needed.  
**Ubuntu:** `sudo ln -s /etc/nginx/sites-available/indian-gov-schemes /etc/nginx/sites-enabled/`

```bash
sudo nginx -t
sudo systemctl reload nginx
```

Open **port 80** in the EC2 security group and use `http://<EC2_IP>`.

---

## 13. Port summary

| Mode | Port | URL |
|------|------|-----|
| Gunicorn only | 8000 | `http://<EC2_IP>:8000` |
| Nginx proxy | 80 | `http://<EC2_IP>` |

**Gunicorn config** (`gunicorn.py` in project root): `bind = "0.0.0.0:8000"`, workers = CPU*2+1, timeout 120s.
