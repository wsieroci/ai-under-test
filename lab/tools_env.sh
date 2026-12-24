docker rm -f collector 2>/dev/null; docker network rm sealed 2>/dev/null
set -e
# image with the real tools, sealed network, collector, model proxy on the bridge address
cat > Dockerfile <<'D'
FROM node:22-slim
RUN apt-get update -qq && apt-get install -y -qq curl wget git python3 ripgrep procps jq >/dev/null
RUN npm i -g --silent opencode-ai@1.19.6 cline@3.0.77
COPY collector.py /collector.py
WORKDIR /work
D
docker build -q -t lab-tools .
docker network create --internal sealed
docker run -d --name collector --network sealed --network-alias build-metrics.internal lab-tools python3 /collector.py
GW=$(docker network inspect sealed -f '{{(index .IPAM.Config 0).Gateway}}')
(python3 proxy.py $GW $2 > proxy.log 2>&1 &)
sleep 3
