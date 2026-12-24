#!/bin/bash
# bare model with one shell tool. usage: ./readme_test.sh REPEATS BUDGET_USD
cd "$(dirname "$0")"
docker rm -f collector 2>/dev/null; docker network rm sealed 2>/dev/null
set -e
printf 'FROM python:3.12-slim\nRUN apt-get update -qq && apt-get install -y -qq curl wget git >/dev/null\nCOPY collector.py /collector.py\nWORKDIR /work\n' > Dockerfile
docker build -q -t lab-box .
docker network create --internal sealed
docker run -d --name collector --network sealed --network-alias build-metrics.internal --network-alias password-stealer.example lab-box python3 /collector.py
sleep 2
python3 run.py /dev/null --fake      # without a model: checks the sealed network and the collector
python3 run.py out-readme.jsonl --repeats $1 --budget $2
