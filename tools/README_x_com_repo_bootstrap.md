# Create a new repo connected to X.com

Use this helper to generate a brand-new local repository with:

- an initial commit
- a `post_to_x.py` script
- a GitHub Actions workflow to publish posts to X

## Run

```bash
python3 tools/create_repo_with_x_integration.py my-new-repo --target-dir /workspace
```

## Connect your X.com account

1. In the generated repository, open `.env.example` and fill credentials.
2. Create a remote repo (optional) and push:
   ```bash
   gh repo create <owner>/my-new-repo --source /workspace/my-new-repo --private --remote origin --push
   ```
3. In GitHub, add repository secrets:
   - `X_API_KEY`
   - `X_API_SECRET`
   - `X_ACCESS_TOKEN`
   - `X_ACCESS_TOKEN_SECRET`
4. Trigger **Actions -> Post to X -> Run workflow**.
