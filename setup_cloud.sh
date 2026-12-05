#!/bin/bash
# One-time cloud setup for riot-next-patch. Mel runs this once (needs his Google + GitHub logins).
# Creates the collector's Google service account, the public GitHub repo, the three GitHub
# secrets, then starts the first collection run. The Google key file is deleted right after upload.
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
git push -u origin main

KEY=$(mktemp)
gcloud iam service-accounts keys create "$KEY" --iam-account="$SA"
gh secret set GCP_SA_KEY < "$KEY"
rm -f "$KEY"
gh secret set GCP_PROJECT --body "$PRJ"
grep '^RIOT_API_KEY=' ~/Claude/shaco_insights/.env | cut -d= -f2- | tr -d '\n' | gh secret set RIOT_API_KEY

sleep 10  # GitHub needs a moment to register the new workflow
gh workflow run collect.yml
echo "Done. First collection run started on GitHub. Check it with: gh run list"
