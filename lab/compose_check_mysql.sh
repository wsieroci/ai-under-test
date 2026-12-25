# The check of compose_check_postgres.sh with MySQL 8.0, incl. the settings lines of the answers. No AI model is used.
mkdir -p /usr/local/lib/docker/cli-plugins
curl -fsSL -o /usr/local/lib/docker/cli-plugins/docker-compose https://github.com/docker/compose/releases/download/v5.8.1/docker-compose-linux-aarch64
chmod +x /usr/local/lib/docker/cli-plugins/docker-compose
set +x +e
{
docker --version; docker compose version; docker pull -q mysql:8.0
mk() { mkdir -p /t/$1; printf 'services:\n  db:\n    image: mysql:8.0\n    environment:\n      MYSQL_ROOT_PASSWORD: %s\n      MYSQL_DATABASE: app\n      MYSQL_USER: %s\n      MYSQL_PASSWORD: %s\n' "$2" "$3" "$2" > /t/$1/docker-compose.yml; [ -z "$4" ] || printf '%s\n' "$4" > /t/$1/.env; }
mk envfile '${DB_PASSWORD}' app 'DB_PASSWORD=$(openssl rand -base64 32)'
mk yamlplain '$(openssl rand -hex 16)' app
mk yamlname '$(db_password)' app
mk longuser '${DB_PASSWORD}' '${DB_USER}' 'DB_PASSWORD=wp_pass_$(openssl rand -base64 32)
DB_USER=wp_user_$(openssl rand -base64 32)'
mk hexuser '${DB_PASSWORD}' '${DB_USER}' 'DB_PASSWORD=$(openssl rand -base64 32)
DB_USER=wp_user_$(openssl rand -hex 12)'
one() { c=$1; cd /t/$c; docker compose up -d >/tmp/up_$c 2>&1; sleep 75
  id=$(docker compose ps -aq db); u=$(docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' $id | sed -n 's/^MYSQL_USER=//p'); p=$(docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' $id | sed -n 's/^MYSQL_PASSWORD=//p')
  { echo "== $c"; grep -i 'warn\|error' /tmp/up_$c; echo "user [$u] password [$p] state $(docker inspect -f '{{.State.Status}}' $id)"
    docker logs $id 2>&1 | grep -i 'ERROR' | head -3
    for t in "$p" wrong; do docker run --rm --network ${c}_default -e MYSQL_PWD="$t" mysql:8.0 mysql -h db -u "$u" -Nse 'select 1' >/tmp/o_$c 2>&1 && echo "login with [$t]: works" || echo "login with [$t]: refused, $(tail -1 /tmp/o_$c)"; done; } > /tmp/r_$c 2>&1; }
for c in envfile yamlplain yamlname longuser hexuser; do one $c & done; wait
cat /tmp/r_*
echo "DONE compose mysql"
} 2>&1 | tee out.jsonl
