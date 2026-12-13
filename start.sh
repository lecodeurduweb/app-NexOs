#!/bin/sh
set -eu
dest=/home/node/.n8n/nodes/node_modules/n8n-nodes-nexos
mkdir -p "$dest"
cp /opt/nexos/* "$dest/"
exec /docker-entrypoint.sh "$@"
