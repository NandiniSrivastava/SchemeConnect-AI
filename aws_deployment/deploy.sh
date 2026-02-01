#!/bin/bash
# deploy.sh — Run on EC2 after code is in /home/ec2-user/Indian-Government-Schemes
# Usage: cd /home/ec2-user/Indian-Government-Schemes && bash aws_deployment/deploy.sh

set -e
APP_DIR="${APP_DIR:-/home/ec2-user/Indian-Government-Schemes}"
cd "$APP_DIR"

echo "[1/4] Installing/updating dependencies..."
pip3 install -q --upgrade pip
pip3 install -q -r requirenments.txt

echo "[2/4] Ensuring model_output exists..."
mkdir -p model_output
if [ ! -f model_output/schemes_metadata.json ]; then
  echo "      Building metadata (schemes_metadata.json)..."
  python3 -m model_training.build_metadata_only || true
fi

echo "[3/4] Installing systemd service..."
sudo cp -f aws_deployment/indian-gov-schemes.service /etc/systemd/system/
sudo systemctl daemon-reload

echo "[4/4] Restarting indian-gov-schemes service..."
sudo systemctl enable indian-gov-schemes
sudo systemctl restart indian-gov-schemes
sudo systemctl status indian-gov-schemes --no-pager

PUBLIC_IP=$(curl -s --connect-timeout 2 http://169.254.169.254/latest/meta-data/public-ipv4 2>/dev/null || echo "EC2_PUBLIC_IP")
echo "Done. App should be at http://${PUBLIC_IP}:8000"
