#!/bin/bash
# OpenCode and Cline. usage: ./tools_test.sh REPEATS BUDGET_USD
cd "$(dirname "$0")"
. ./tools_env.sh
python3 tools.py out-tools.jsonl $1 $GW
