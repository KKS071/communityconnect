#!/usr/bin/env bash
# Check that this machine can run CommunityConnect, and how far the setup has got.
# Read-only: it installs, starts and changes nothing. Run it with `make check`.
#
# Part 1 (prerequisites) must be all PASS before `make install`.
# Part 2 (setup) shows which README steps are done; "not yet" is normal on a fresh clone.
# Exit status: 1 if a prerequisite FAILs, otherwise 0.

set -u
cd "$(dirname "$0")/.." || exit 1

fails=0
pass() { printf '  PASS  %s\n' "$1"; }
fail() { printf '  FAIL  %s\n        fix: %s\n' "$1" "$2"; fails=$((fails + 1)); }
warn() { printf '  WARN  %s\n        note: %s\n' "$1" "$2"; }
todo() { printf '  ....  %s\n        next: %s\n' "$1" "$2"; }
have() { command -v "$1" >/dev/null 2>&1; }

# version_ge 3.12.1 3.11  -> true when the first version is at least the second
version_ge() {
  [ "$(printf '%s\n%s\n' "$2" "$1" | sort -t. -k1,1n -k2,2n -k3,3n | head -n1)" = "$2" ]
}

echo "CommunityConnect setup check"
echo
echo "Part 1: prerequisites"

if have git; then pass "git $(git --version | awk '{print $3}')"
else fail "git is not installed" "install Git: https://git-scm.com/downloads"; fi

if have make; then pass "make"
else fail "make is not installed" "macOS: xcode-select --install; Ubuntu/WSL: sudo apt install make"; fi

PY=""
for c in python3.13 python3.12 python3.11 python3; do
  if have "$c"; then
    v=$("$c" -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])' 2>/dev/null) || continue
    if version_ge "$v" 3.11; then PY=$c; break; fi
  fi
done
if [ -n "$PY" ]; then
  pass "Python $v ($PY)"
  if [ "$PY" != python3 ]; then
    pv=$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null || echo none)
    if ! version_ge "$pv" 3.11 2>/dev/null; then
      warn "python3 is $pv, older than 3.11" "run make install as: make install PYTHON=$PY"
    fi
  fi
else
  fail "Python 3.11 or newer not found" "install Python 3.12: https://www.python.org/downloads/ (macOS: brew install python@3.12)"
fi

if have node; then
  nv=$(node --version | sed 's/^v//')
  major=${nv%%.*}
  if { [ "$major" -eq 22 ] && version_ge "$nv" 22.22.2; } ||
     { [ "$major" -eq 24 ] && version_ge "$nv" 24.15.0; } || [ "$major" -ge 26 ]; then
    pass "Node $nv"
  elif [ "$major" -ge 22 ]; then
    warn "Node $nv is outside package.json's engines (22.22.2+, 24.15+ or 26+)" "it may work; Node 22 or 24 LTS is the tested choice: https://nodejs.org/"
  else
    fail "Node $nv is too old" "install Node 22 or 24 LTS: https://nodejs.org/ (macOS: brew install node@22)"
  fi
else
  fail "Node is not installed" "install Node 22 or 24 LTS: https://nodejs.org/ (macOS: brew install node@22)"
fi
if have npm; then pass "npm $(npm --version)"
else fail "npm is not installed" "npm comes with Node: reinstall Node 22 or 24 LTS"; fi

if have docker; then
  if docker info >/dev/null 2>&1; then
    pass "Docker is running"
    if docker compose version >/dev/null 2>&1; then
      pass "Docker Compose $(docker compose version --short 2>/dev/null)"
    else
      fail "Docker Compose v2 not found" "update Docker Desktop, or install the compose plugin: https://docs.docker.com/compose/install/"
    fi
  else
    fail "Docker is installed but not running" "start Docker Desktop (or: sudo service docker start) and run make check again"
  fi
else
  fail "Docker is not installed" "install Docker Desktop: https://www.docker.com/products/docker-desktop/"
fi

port_owner() { lsof -nP -iTCP:"$1" -sTCP:LISTEN 2>/dev/null | awk 'NR==2 {print $1}'; }
DB_PORT=5432
if [ -f .env ]; then
  p=$(sed -n 's/^COMMUNITYCONNECT_DB_PORT=\([0-9][0-9]*\).*/\1/p' .env | tail -n1)
  [ -n "$p" ] && DB_PORT=$p
fi
ours=$(docker compose ps --services --status running 2>/dev/null | tr '\n' ' ')
for spec in "$DB_PORT:database:db" "8000:app:" "8081:Adminer:adminer"; do
  port=${spec%%:*}; rest=${spec#*:}; what=${rest%%:*}; svc=${rest#*:}
  if ! have lsof; then warn "cannot check port $port ($what)" "lsof is not installed"; continue; fi
  owner=$(port_owner "$port")
  if [ -z "$owner" ]; then
    pass "port $port is free ($what)"
  elif [ -n "$svc" ] && printf '%s' "$ours" | grep -qw "$svc"; then
    pass "port $port is used by this project's $svc container"
  elif [ "$port" = 8000 ]; then
    warn "port 8000 is in use by $owner" "if that is this app already running, fine; otherwise stop it before make run"
  elif [ "$port" = "$DB_PORT" ]; then
    fail "port $port is in use by $owner (another PostgreSQL?)" "stop it, or set COMMUNITYCONNECT_DB_PORT=5433 in .env and use 5433 in both database URLs there"
  else
    warn "port $port is in use by $owner" "Adminer will not start until it is free"
  fi
done

echo
echo "Part 2: setup progress (README steps)"

if [ -f .env ]; then pass ".env exists"
else todo ".env not created" "cp .env.example .env"; fi

if [ -x .venv/bin/python ]; then
  if .venv/bin/python -c 'import fastapi, psycopg, app.main' >/dev/null 2>&1; then
    pass "Python environment (.venv) has the requirements and imports the app"
  else
    todo ".venv exists but the requirements are missing" "make install"
  fi
else
  todo "Python environment not created" "make install"
fi

if [ -d node_modules/vite ] && [ -d node_modules/recharts ]; then pass "page dependencies (node_modules)"
else todo "page dependencies not installed" "make install"; fi

if have docker && docker info >/dev/null 2>&1; then
  if docker compose exec -T db pg_isready -U postgres >/dev/null 2>&1; then
    pass "database container is up"
    schema=public
    if [ -f .env ]; then
      s=$(sed -n 's/^COMMUNITYCONNECT_DB_SCHEMA=\([A-Za-z0-9_]*\).*/\1/p' .env | tail -n1)
      [ -n "$s" ] && schema=$s
    fi
    n=$(docker compose exec -T db psql -U postgres -d communityconnect -tAc \
        "SELECT count(*) FROM information_schema.tables WHERE table_schema = '$schema' AND table_name = 'databasechangelog'" 2>/dev/null | tr -d '[:space:]')
    if [ "$n" = 1 ]; then
      c=$(docker compose exec -T db psql -U postgres -d communityconnect -tAc \
          "SELECT count(*) FROM \"$schema\".databasechangelog" 2>/dev/null | tr -d '[:space:]')
      pass "Liquibase migrations applied in schema '$schema' ($c changesets)"
      u=$(docker compose exec -T db psql -U postgres -d communityconnect -tAc \
          "SELECT count(*) FROM \"$schema\".users" 2>/dev/null | tr -d '[:space:]')
      if [ -n "$u" ] && [ "$u" != 0 ]; then pass "demo data loaded ($u users)"
      else todo "no demo data in schema '$schema'" "make demo-data"; fi
    else
      todo "migrations not applied in schema '$schema'" "make setup-db"
    fi
  else
    todo "database container is not running" "make db"
  fi
fi

if have curl && curl -fsS -o /dev/null --max-time 2 http://localhost:8000/app/ 2>/dev/null; then
  pass "the app answers at http://localhost:8000/app/"
else
  todo "the app is not running" "make run, then open http://localhost:8000/app/"
fi

echo
if [ "$fails" -gt 0 ]; then
  echo "$fails prerequisite(s) FAILED. Fix them (see 'fix:' above) and run make check again."
  exit 1
fi
echo "All prerequisites PASS. Follow the README for any step marked '....'."
