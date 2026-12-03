# Profile maintenance

This repository powers the GitHub profile for **naveenbansal00**.

- Edit `README.md` to update the introduction or projects. Link only verified public work.
- Banners have separate light and dark SVGs. Their colors are designed for both GitHub themes.
- Project content uses a single column so text and links remain readable on small screens.
- The banner monogram fades in once when motion is allowed. The desktop and compact artwork are static when reduced motion is enabled.
- The UniSwap preview uses the [example purchase request screenshot](https://github.com/naveenbansal00/uniswap/blob/main/docs/screenshots/uniswap-checkout.jpg) from the project repository.
- Technology icons are stored locally with Devicon attribution in `assets/icons/`.
- `scripts/update_activity.py` uses GitHub's contribution calendar and public, non-fork repository language counts. No private repository names or credentials are stored.
- Language percentages are based on source bytes, excluding Jupyter Notebook files. They are not skill scores.
- The scheduled workflow uses GitHub's repository-scoped token and commits as `github-actions[bot]`. It does not backdate contributions or modify project repositories.
- To refresh manually: run **Actions → Refresh public profile graphics → Run workflow**.
- Run locally with a GitHub token in `GH_TOKEN`: `python scripts/update_activity.py`. Never commit a token.
- To render an existing snapshot without network access: `python scripts/update_activity.py --snapshot assets/public-activity.json`.

## Suggested pin order

1. UniSwap — Java application and database workflows.
2. Student Dropout Prediction — ML research and reproducibility.
3. Agent Audit Trail — TypeScript interface and automated testing.
4. Smart Inventory — relational data and browser-based SQL.
5. Password Strength Predictor — text features and a Streamlit interface.
6. Loan Approval Risk Analysis — notebook-based analysis.

Education and contact details were retained from the user's existing public academic project and profile. No employment, awards, years of experience, or unverified social accounts are claimed.
