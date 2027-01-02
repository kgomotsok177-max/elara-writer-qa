#!/usr/bin/env bash
# Elara Shakespeare QA: after Claude edits a prose file, list the facts that the edit changed.
# Runs scripts/changed_facts.py on this computer. No network, no account. Silent without Python 3.
[ "${ELARA_WRITER_HOOK:-on}" = "off" ] && exit 0
check="$(dirname "${BASH_SOURCE[0]}")/../scripts/changed_facts.py"
for py in python3 python; do
  "$py" -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1 && exec "$py" "$check" --hook
done
exit 0
