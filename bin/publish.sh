#!/bin/sh
# Publish the site: stamp stylesheet links with a content hash so browsers
# never reuse a stale cached CSS file, then rsync to the web server.
#
#   sh bin/publish.sh          stamp and sync
#   sh bin/publish.sh --stamp  stamp only, no sync
set -eu

cd "$(dirname "$0")/.."

# Short hash of the stylesheets; the query string changes only when they do.
V=$(cat css/reset.css css/site.css | shasum | cut -c1-8)

for f in index.html book/index.html data/index.html magnum/index.html workshops/index.html; do
  sed -i '' -E "s#(href=\"(\.\./)?css/(reset|site)\.css)(\?v=[0-9a-f]+)?\"#\1?v=$V\"#g" "$f"
done
echo "stylesheets stamped v=$V"

if [ "${1:-}" = "--stamp" ]; then
  exit 0
fi

rsync -avz \
  --exclude '.git' --exclude '.gitignore' --exclude '.DS_Store' \
  --exclude 'bin' --exclude 'PUBLISH.md' \
  --exclude 'img/hero/mosaic.txt' --exclude 'img/hero/mosaic.jpg' \
  ./ taylorar@distantviewing.org:/home/taylorar/public_html/distantviewing/
