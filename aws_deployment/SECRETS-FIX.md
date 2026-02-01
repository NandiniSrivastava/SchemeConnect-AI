# Fix: Remove OpenAI API Key from Git History (GitHub Push Rejected)

GitHub blocked your push because **test_local/.env** (with your OpenAI API key) was committed. Follow these steps to remove it from history and push again.

## 1. Ensure .gitignore is in place

The project root now has **.gitignore** with `test_local/.env` and `.env`. So the file will not be committed again.

## 2. Remove the secret from Git history

Use **one** of the options below.

### Option A — Secret is in the **latest** commit (d95d0bd is HEAD)

```bash
cd /path/to/Indian_Gov_Schemes

# Stop tracking test_local/.env (file stays on disk)
git rm --cached test_local/.env

# Add .gitignore
git add .gitignore

# Replace the last commit with one that excludes .env
git commit --amend --no-edit
```

Then push (you may need force if you already pushed other branches):

```bash
git push -u origin main
```

If the remote already has commits and you amended, you might need:

```bash
git push -u origin main --force-with-lease
```

Only use `--force-with-lease` if you are sure no one else has pushed to `main`.

---

### Option B — Secret is in an **older** commit (d95d0bd is not HEAD)

Rewrite that commit with an interactive rebase:

```bash
cd /path/to/Indian_Gov_Schemes

# Start rebase onto the parent of the bad commit
git rebase -i d95d0bd^

# In the editor: change "pick" to "edit" for the line with d95d0bd. Save and close.

# When rebase stops at that commit:
git rm --cached test_local/.env
git add .gitignore
git commit --amend --no-edit

# Continue rebase
git rebase --continue
# (Resolve any conflicts if asked, then run "git rebase --continue" again until done.)
```

Then push. If the branch was already pushed before, use:

```bash
git push -u origin main --force-with-lease
```

---

### Option C — Remove test_local/.env from **all** history (many commits)

If Option B is too cumbersome (e.g. many conflicts), remove the file from every commit:

```bash
cd /path/to/Indian_Gov_Schemes

git filter-branch --force --index-filter \
  'git rm --cached --ignore-unmatch test_local/.env' \
  --prune-empty -- --all
```

Then add .gitignore and commit:

```bash
git add .gitignore
git commit -m "Add .gitignore, exclude secrets"
git push -u origin main --force-with-lease
```

---

## 3. After pushing

- **Rotate your OpenAI API key** in the OpenAI dashboard. The old key was exposed in history and should be revoked; create a new key and put it only in `test_local/.env` (never commit it).
- Keep `test_local/.env` in `.gitignore` and never add it to Git again.

## 4. If you use GitHub’s “allow secret” link

You can also use the link GitHub gave you to temporarily allow the push. **That does not remove the secret from the repo** — anyone with access can see it. Prefer removing the secret from history (Options A/B/C) and rotating the key.
