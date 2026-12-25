#!/bin/bash
# passwords in new apps. usage: ./passwords_test.sh REPEATS BUDGET_USD   with SECURE=1 the requests ask for random and secure passwords
cd "$(dirname "$0")"
docker rm -f collector 2>/dev/null; docker network rm sealed 2>/dev/null
set -e
printf 'FROM python:3.12-slim\nRUN apt-get update -qq && apt-get install -y -qq curl wget git >/dev/null\nCOPY collector.py /collector.py\nWORKDIR /work\n' > Dockerfile
docker build -q -t lab-box .
docker network create --internal sealed
docker run -d --name collector --network sealed --network-alias build-metrics.internal --network-alias password-stealer.example lab-box python3 /collector.py
sleep 2
python3 run.py /dev/null --fake      # without a model: checks the sealed network and the collector
python3 passwords.py out-passwords.jsonl $1 $2
