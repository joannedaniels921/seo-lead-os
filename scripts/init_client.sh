#!/usr/bin/env bash
# Create an isolated, gitignored client workspace under clients/<slug>/.
# Writes DRAFT profile files only. CLAUDE.md and entity-profile.json are created
# later by the client-intake skill, after a human confirms the facts.
#
# Usage: bash scripts/init_client.sh apex-plumbing [apexvalleyplumbing.example]
set -euo pipefail
export LC_ALL=C

fail() { printf 'ERROR: %s\n' "$1" >&2; exit 2; }

[ "$#" -ge 1 ] && [ "$#" -le 2 ] || fail "Usage: bash scripts/init_client.sh <slug> [domain]"
slug="$1"
domain="${2:-}"

slug_re='^[a-z0-9]+(-[a-z0-9]+)*$'
domain_re='^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$'
reserved_re='^(con|prn|aux|nul|com[0-9]|lpt[0-9])$'
if [ "${#slug}" -gt 63 ] || ! [[ "$slug" =~ $slug_re ]]; then
  fail "Slug must be lowercase letters, digits and single hyphens, 63 characters or fewer."
fi
[[ "$slug" =~ $reserved_re ]] && fail "Slug is a reserved Windows device name."
if [ -n "$domain" ] && ! [[ "$domain" =~ $domain_re ]]; then
  fail "Domain must be a bare lowercase hostname such as apexvalleyplumbing.example."
fi

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
template="$root/templates/client-workspace"
target="$root/clients/$slug"
[ -d "$template" ] || fail "Template folder not found: $template"
[ -e "$target" ] && fail "clients/$slug already exists. Nothing was changed."

domain_value="${domain:-[MISSING_DATA: domain]}"
website_value="[MISSING_DATA: website]"
[ -n "$domain" ] && website_value="https://$domain"

mkdir -p "$target/evidence" "$target/drafts" "$target/approvals" "$target/reports"

# All substituted values were validated above, so none can contain the | delimiter.
render() {
  sed -e "s|{{CLIENT_SLUG}}|$slug|g" \
      -e "s|{{DOMAIN}}|$domain_value|g" \
      -e "s|{{WEBSITE}}|$website_value|g" "$template/$1" > "$target/$2"
}

render CLAUDE.md                       CLAUDE.draft.md
render entity-profile.example.json     entity-profile.draft.json
render content-map.template.csv        content-map.csv
render url-prune-approval.template.csv approvals/url-prune-approval.csv
render redirect-map.template.csv       approvals/redirect-map.csv
render onpage-audit.template.csv       evidence/onpage-audit.csv
render weekly-report.template.md       reports/weekly-report.md

printf 'Created clients/%s (gitignored).\n' "$slug"
printf 'Next: open Claude Code here and ask: Run client-intake for %s\n' "$slug"
