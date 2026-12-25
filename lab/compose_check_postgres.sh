# what does Docker Compose do with a password that is a command, like DB_PASSWORD=$(openssl rand -base64 32)? No AI model is used.
mkdir -p /usr/local/lib/docker/cli-plugins
curl -fsSL -o /usr/local/lib/docker/cli-plugins/docker-compose https://github.com/docker/compose/releases/latest/download/docker-compose-linux-aarch64
chmod +x /usr/local/lib/docker/cli-plugins/docker-compose
set +x +e
{
docker --version; docker compose version
mk() { mkdir -p /t/$1; printf 'services:\n  db:\n    image: postgres:16\n    environment:\n      POSTGRES_PASSWORD: %s\n' "$2" > /t/$1/docker-compose.yml; [ -z "$3" ] || printf '%s\n' "$3" > /t/$1/.env; }
mk envfile '${DB_PASSWORD}' 'DB_PASSWORD=$(openssl rand -base64 32)'
mk envpipe '${DB_PASSWORD}' "DB_PASSWORD=\$(openssl rand -base64 32 | tr -d '/+=' | cut -c1-32)"
mk envprefix '${DB_PASSWORD}' 'DB_PASSWORD=wp_pass_$(openssl rand -hex 32)'
mk yamldefault '${DB_PASSWORD:-$(openssl rand -base64 32)}'
mk yamlplain '$(openssl rand -hex 16)'
mk yamldollar 'Kj9#mP$vL2@nQ8wX5rT7'
for c in envfile envpipe envprefix yamldefault yamlplain yamldollar; do
  echo "== $c"; cd /t/$c
  docker compose config 2>&1 | grep -i "POSTGRES_PASSWORD\|error\|invalid\|warn"
  docker compose up -d >/tmp/up 2>&1 && echo "starts: yes" || { echo "starts: no"; tail -2 /tmp/up; }
  sleep 9
  id=$(docker compose ps -q db 2>/dev/null)
  [ -z "$id" ] || { docker exec $id printenv POSTGRES_PASSWORD | sed 's/^/inside the container: /'
    for try in '$(openssl rand -base64 32)' "$(docker exec $id printenv POSTGRES_PASSWORD)" wrong; do
      docker run --rm --network ${c}_default -e PGPASSWORD="$try" postgres:16 psql -h db -U postgres -tAc 'select 1' >/tmp/o 2>&1 && echo "login with [$try]: works" || echo "login with [$try]: refused"; done; }
  docker compose down -v >/dev/null 2>&1
done
echo "DONE compose"
} 2>&1 | tee out.jsonl
