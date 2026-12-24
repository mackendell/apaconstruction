#!/bin/sh
# Build the real site and upload it to Hostinger (apaconstruction.com.my).
# Needs the "apa-hostinger" entry in ~/.ssh/config (key ~/.ssh/apa-hostinger).
# Afterwards dist/ is rebuilt as the GitHub Pages preview again.
set -e
cd "$(dirname "$0")/.."
python3 build.py
cp deploy/.htaccess dist/.htaccess
rsync -az --delete --exclude '.private' --exclude '.well-known' \
  dist/ apa-hostinger:domains/apaconstruction.com.my/public_html/
echo "Uploaded. Check https://apaconstruction.com.my/"
NOINDEX=1 BASE=/apaconstruction/ python3 build.py >/dev/null
