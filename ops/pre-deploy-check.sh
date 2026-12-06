#!/bin/bash
# Pre-deploy gate for edinaboysgolf.com.
#
# Every check below is REQUIRED. A missing check script, a missing Python
# package, or a missing interpreter fails the gate. Nothing is skipped.
# Runs automatically before any push to main (.githooks/pre-push).

set -u

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OPS="$REPO_ROOT/ops"
IMAGE_DIR="$REPO_ROOT/public/images"
DIST_DIR="$REPO_ROOT/dist"
MAX_IMAGE_KB=500
MAX_DIST_MB=25
ERRORS=0

fail() { echo "❌ $1"; ERRORS=$((ERRORS + 1)); }

echo "🔍 Pre-deploy check..."

if [ -x "$REPO_ROOT/.venv/bin/python" ]; then
    PY="$REPO_ROOT/.venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
    PY="python3"
    echo "⚠️  No .venv found. Using system python3. Run: bash ops/setup.sh"
else
    PY=""
    fail "No Python interpreter found. Run: bash ops/setup.sh"
fi

# run_required "<label>" <script> [args...]
run_required() {
    local label="$1"; shift
    local script="$1"; shift
    echo ""
    echo "=== $label ==="
    if [ -z "$PY" ]; then
        fail "$label: cannot run without Python"
        return
    fi
    if [ ! -f "$script" ]; then
        fail "$label: REQUIRED CHECK MISSING ($(basename "$script")). The gate does not skip checks."
        return
    fi
    local out
    if out="$("$PY" "$script" "$@" 2>&1)"; then
        echo "$out" | tail -4
        echo "✅ $label passed"
    else
        echo "$out" | tail -25
        fail "$label FAILED"
    fi
}

[ -d "$IMAGE_DIR" ] || fail "public/images not found at $IMAGE_DIR"

# 1. Image quality: aspect, resolution, sharpness, format, size
run_required "Image Quality Gate" "$OPS/image-quality-gate.py" --repo "$REPO_ROOT"

# 2. Non-WebP images (SVG is fine)
echo ""
echo "=== Image Format Check ==="
NON_WEBP=$(find "$IMAGE_DIR" -type f \( -iname "*.jpg" -o -iname "*.jpeg" -o -iname "*.png" -o -iname "*.gif" -o -iname "*.heic" \) 2>/dev/null)
if [ -n "$NON_WEBP" ]; then
    echo "$NON_WEBP" | while read -r f; do echo "   $(basename "$f") ($(du -h "$f" | cut -f1))"; done
    fail "Non-WebP images found (convert to .webp first)"
else
    echo "✅ All images are WebP or SVG"
fi

# 3. Oversized images (warning only: some heroes are legitimately larger)
echo ""
echo "=== Image Size Check (max ${MAX_IMAGE_KB}KB) ==="
OVERSIZED=$(find "$IMAGE_DIR" -type f \( -name "*.webp" -o -name "*.svg" \) -size +${MAX_IMAGE_KB}k 2>/dev/null)
if [ -n "$OVERSIZED" ]; then
    echo "⚠️  Oversized images (>${MAX_IMAGE_KB}KB), warning only:"
    echo "$OVERSIZED" | while read -r f; do echo "   $(basename "$f") ($(du -h "$f" | cut -f1))"; done
else
    echo "✅ All images under ${MAX_IMAGE_KB}KB"
fi

# 4. Build output, when a local build exists
if [ -d "$DIST_DIR" ]; then
    echo ""
    echo "=== Dist Size Check (max ${MAX_DIST_MB}MB) ==="
    DIST_SIZE_MB=$(( $(du -sk "$DIST_DIR" | cut -f1) / 1024 ))
    if [ "$DIST_SIZE_MB" -gt "$MAX_DIST_MB" ]; then
        find "$DIST_DIR" -type f -exec du -h {} \; | sort -rh | head -5
        fail "Dist is ${DIST_SIZE_MB}MB (max ${MAX_DIST_MB}MB)"
    else
        echo "✅ Dist is ${DIST_SIZE_MB}MB"
    fi
    BACKUPS=$(find "$DIST_DIR" \( -name "*.original" -o -name "*.bak" -o -name "*.bak-*" \) 2>/dev/null)
    if [ -n "$BACKUPS" ]; then
        echo "$BACKUPS"
        fail "Backup files found in dist"
    fi
    if [ -d "$DIST_DIR/assets" ]; then
        LARGE_JS=$(find "$DIST_DIR/assets" -name "*.js" -size +600k 2>/dev/null)
        if [ -n "$LARGE_JS" ]; then
            echo "⚠️  Large JS bundles (>600KB), warning only:"
            echo "$LARGE_JS" | while read -r f; do echo "   $(basename "$f") ($(du -h "$f" | cut -f1))"; done
        fi
    fi
fi

# 5. Schedule.jsx rows agree with golfData.json results
run_required "Schedule Consistency Check" "$OPS/schedule-consistency-check.py" --repo "$REPO_ROOT"

# 6. Data shapes and cross-array consistency
run_required "Smoke Test" "$OPS/smoke-test.py"

# 7. The pages agree with each other: same rounds and averages on Home, Stats
#    and Roster, every scored event in the score matrix, date labels match dates
run_required "Page Comparison Check" "$OPS/page-comparison-check.py" --repo "$REPO_ROOT"

# 8. Nothing private in the files that are about to be public
run_required "Secret Scan" "$OPS/secret-scan.py" --all

echo ""
if [ "$ERRORS" -gt 0 ]; then
    echo "❌ PRE-DEPLOY CHECK FAILED ($ERRORS error(s))"
    echo "Fix the issues above before anything goes to main."
    exit 1
fi
echo "✅ PRE-DEPLOY CHECK PASSED"
exit 0
