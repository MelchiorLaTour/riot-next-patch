#!/bin/bash
# Cloud setup for riot-next-patch (safe to re-run). Mel runs this (needs his Google + GitHub logins).
# Creates the collector's Google service account, the public GitHub repo, the three GitHub
# secrets, then starts a collection run. Google login is keyless.
set -euo pipefail
cd "$(dirname "$0")"
PRJ=$(gcloud config get-value project 2>/dev/null)

# Local git repo (the sandbox can't create .git hooks, so this happens here).
if ! git rev-parse HEAD >/dev/null 2>&1; then
  rm -rf .git
  git init -q -b main
  git add -A
  git commit -q -m "Cloud collector: Ranked jungle data to BigQuery via GitHub Actions

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
fi
SA="riot-collector@$PRJ.iam.gserviceaccount.com"

gcloud iam service-accounts describe "$SA" --project="$PRJ" >/dev/null 2>&1 || \
  gcloud iam service-accounts create riot-collector --project="$PRJ" --display-name="riot-next-patch GitHub collector"
for role in roles/bigquery.dataEditor roles/bigquery.jobUser; do
  gcloud projects add-iam-policy-binding "$PRJ" --member="serviceAccount:$SA" --role="$role" --condition=None >/dev/null
done

gh repo view riot-next-patch >/dev/null 2>&1 || \
  gh repo create riot-next-patch --public \
    --description "Designing the next League of Legends jungle patch from Ranked Solo/Duo data"
git remote get-url origin >/dev/null 2>&1 || \
  git remote add origin "https://github.com/$(gh api user -q .login)/riot-next-patch.git"
gh auth setup-git

# Commit anything changed since the first run, then publish.
git add -A
git diff --cached --quiet || git commit -q -m "Use keyless Google login (Workload Identity Federation)

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin main

# No key file: Google trusts this repo's main branch through the "github" identity pool.
gcloud iam workload-identity-pools providers describe riot-next-patch --project="$PRJ" \
  --location=global --workload-identity-pool=github --format='value(name)' | tr -d '\n' | gh secret set GCP_WIF_PROVIDER
gh secret set GCP_PROJECT --body "$PRJ"
grep '^RIOT_API_KEY=' ~/Claude/shaco_insights/.env | cut -d= -f2- | tr -d '\n' | gh secret set RIOT_API_KEY

sleep 10  # GitHub needs a moment to register the workflow
gh workflow run collect.yml
sleep 90
gh run list --limit 3
echo "Done. Paste-back is automatic: Claude reads this output."
