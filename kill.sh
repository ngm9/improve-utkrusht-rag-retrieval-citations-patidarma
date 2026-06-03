#!/usr/bin/env bash
set -euo pipefail

if [ -d /root/task ]; then
  cd /root/task || exit 0
else
  echo 'Task directory /root/task does not exist. Nothing to clean.'
  exit 0
fi

echo 'Stopping and removing Docker containers, networks, and volumes...'
docker-compose down --volumes --remove-orphans || true

echo 'Removing task-related Docker images (if any)...'
image_ids=$(docker images -q '*task*' 2>/dev/null || true)
if [ -n "$image_ids" ]; then
  docker rmi $image_ids 2>/dev/null || true
fi

echo 'Removing chroma_data Docker volume (if present)...'
vol_name=$(docker volume ls -q | grep 'chroma_data' || true)
if [ -n "$vol_name" ]; then
  docker volume rm $vol_name 2>/dev/null || true
fi

echo 'Removing task directory...'
cd /root
rm -rf /root/task || true

echo 'Cleanup complete.'
