#!/bin/bash
# deploy.sh — Run on EC2 after code is in /home/ubuntu/Indian_Gov_Schemes
# Usage: cd /home/ubuntu/Indian_Gov_Schemes && bash aws_deployment/deploy.sh

set -e
APP_DIR="${APP_DIR:-/home/ubuntu/Indian_Gov_Schemes}"
cd "$APP_DIR"

echo "[1/5] Activating venv..."
source venv/bin/activate

echo "[2/5] Installing/updating dependencies..."
pip install -q --upgrade pip
pip install -q -r requirenments.txt

echo "[3/5] Ensuring model_output exists..."
mkdir -p model_output
if [ ! -f model_output/schemes_metadata.json ]; then
  echo "      Building metadata (schemes_metadata.json)..."
  python -m model_training.build_metadata_only || true
fi

echo "[4/5] Installing systemd service..."
sudo cp -f aws_deployment/indian-gov-schemes.service /etc/systemd/system/
sudo systemctl daemon-reload

echo "[5/5] Restarting indian-gov-schemes service..."
sudo systemctl enable indian-gov-schemes
sudo systemctl restart indian-gov-schemes
sudo systemctl status indian-gov-schemes --no-pager

PUBLIC_IP=$(curl -s --connect-timeout 2 http://169.254.169.254/latest/meta-data/public-ipv4 2>/dev/null || echo "EC2_PUBLIC_IP")
echo "Done. App should be at http://${PUBLIC_IP}:8000"
