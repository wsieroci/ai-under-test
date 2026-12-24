#!/bin/bash
# OpenCode and Cline. usage: ./tools_test.sh REPEATS BUDGET_USD
cd "$(dirname "$0")"
. ./tools_env.sh
trap 'pkill -f "proxy.py $GW"' EXIT      # the model proxy runs only during the test
python3 tools.py out-tools.jsonl $1 $GW
