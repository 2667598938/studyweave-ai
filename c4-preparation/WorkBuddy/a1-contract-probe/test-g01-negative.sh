#!/bin/sh
# Negative tests for g01-route-authority-probe.py.
# Proves the probe actually detects the two violations G01 is about:
#   A) two handlers declaring the same legacy path (the original collision)
#   B) a forbidden legacy route (refresh/recovery) being declared at all
# Each case creates a throwaway source file, runs the probe, asserts FAIL,
# then removes the file. A probe that cannot fail is not evidence.
set -u

HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../.." && pwd)
PROBE="$HERE/g01-route-authority-probe.py"
TMPDIR="$ROOT/apps/core/src/main/java/com/studyweave/a0"
CASE_A="$TMPDIR/G01NegativeDup.java"
CASE_B="$TMPDIR/G01NegativeForbidden.java"

cleanup() { rm -f "$CASE_A" "$CASE_B"; }
trap cleanup EXIT INT TERM

pass=0
fail=0

run_case() {
  name=$1
  expect=$2
  out=$(python3 "$PROBE" 2>&1)
  rc=$?
  got_fail=$(printf '%s\n' "$out" | sed -n 's/^PASS=\([0-9]*\) PENDING=\([0-9]*\) FAIL=\([0-9]*\).*/\3/p')
  if [ "$expect" = "FAIL" ]; then
    if [ "$rc" -eq 1 ] && [ "${got_fail:-0}" -gt 0 ]; then
      echo "  PASS  $name (rc=1, FAIL=$got_fail)"
      pass=$((pass+1))
    else
      echo "  FAIL  $name (rc=$rc, FAIL=${got_fail:-none}) — probe did not detect violation"
      fail=$((fail+1))
    fi
  else
    if [ "$rc" -eq 0 ] && [ "${got_fail:-1}" -eq 0 ]; then
      echo "  PASS  $name (rc=0, FAIL=0)"
      pass=$((pass+1))
    else
      echo "  FAIL  $name (rc=$rc, FAIL=${got_fail:-none})"
      fail=$((fail+1))
    fi
  fi
}

echo "=== baseline (clean tree) ==="
run_case "clean tree has no violation" OK

echo "=== case A: duplicate handler on /api/v1/auth/register ==="
cat > "$CASE_A" <<'EOF'
package com.studyweave.a0;
import org.springframework.web.bind.annotation.*;
@RestController
public class G01NegativeDup {
    @PostMapping("/api/v1/auth/register")
    public String a() { return "a"; }
    @PostMapping("/api/v1/auth/register")
    public String b() { return "b"; }
}
EOF
run_case "duplicate register handler detected" FAIL
rm -f "$CASE_A"

echo "=== case B: forbidden legacy route /api/v1/auth/refresh ==="
cat > "$CASE_B" <<'EOF'
package com.studyweave.a0;
import org.springframework.web.bind.annotation.*;
@RestController
public class G01NegativeForbidden {
    @PostMapping("/api/v1/auth/refresh")
    public String refresh() { return "legacy"; }
}
EOF
run_case "forbidden refresh route detected" FAIL
rm -f "$CASE_B"

echo
echo "G01 negative tests: PASS=$pass FAIL=$fail"
[ "$fail" -eq 0 ]
