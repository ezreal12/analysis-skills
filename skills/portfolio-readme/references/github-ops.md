# GitHub commands

Used in `[[step:source]]` and `[[step:push]]`. Commands are bash. In PowerShell, assign `$(...)` to a variable first.

## 1. Account

Several accounts may be logged in to `gh`. A personal and a company account can both exist: the source may be visible only to the company account, and the new repository must be created under the personal account.

```bash
gh auth status                              # logged-in accounts and the active one
gh api user --jq '.login, .name, .email'    # active account (also used to identify your commits)
```

- **Read:** if `gh repo view <owner>/<repo>` fails with the active account, check whether another logged-in account can see it. Warn the user before switching.
- **Write:** push and repository creation use the active account. Git credentials go through `gh auth git-credential`, so they follow the active account. Confirm the active account again immediately before writing.
- **Switch and restore:**
  ```bash
  gh auth switch --hostname github.com --user <login>
  # ... work ...
  gh auth switch --hostname github.com --user <original login>
  ```
  Switching affects other work on this computer. Warn before switching, restore afterwards, and report that you restored it.
- **Never create a public repository in a company organization by accident.** Always pass `<owner>/<name>` to `gh repo create`, and confirm the owner matches the account the user chose.

## 2. Get the source

```bash
gh repo clone <owner>/<repo> <work folder>/source     # full history (never shallow)
git -C <work folder>/source rev-parse HEAD           # analyzed_commit
gh repo view <owner>/<repo> --json visibility,defaultBranchRef \
  --jq '.visibility, .defaultBranchRef.name'
```

In showcase mode, disable the push URL immediately after cloning.

```bash
git -C <work folder>/source remote set-url --push origin no-push
git -C <work folder>/source remote -v    # confirm the (push) line is no-push
```

In public mode, confirm push permission.

```bash
gh api repos/<owner>/<repo> --jq .permissions.push    # must be true
```

If `false`, stop and ask. Two options: get permission from the owner, or publish a documentation-only repository that links to the source. The user decides.

## 3. Public mode: apply the change

```bash
cd <work folder>/source
git status --short
git add README.md
git add docs/markmap/process.html docs/markmap/structure.html
git add docs/.nojekyll          # only when newly created
git commit -m "docs: add portfolio README and maps"
git push origin <default branch>
```

- Never use `git add -A`, and never add a whole folder. Add only the files this skill created, by path.
- If push is rejected (the remote has new commits), run `git pull --rebase`, then push again. If it conflicts, stop and report.

## 4. Showcase mode: create the new repository

```bash
gh repo view <account>/<new name> --json name 2>/dev/null && echo "already exists"   # stop and ask if it does
cd <work folder>/showcase
git init -b main
git add README.md
git add docs/markmap/process.html docs/markmap/structure.html
git add docs/.nojekyll          # when newly created
git add docs/media/*            # only when a video file was added
git commit -m "docs: project introduction and maps"
gh repo create <account>/<new name> --public --description "<one line>" --source . --remote origin --push
```

- `showcase/` starts empty. Never clone or fork the source and delete files; deleted files remain in history.
- Public by default. Change to private only when the user asks, and warn that a free plan cannot serve Pages from a private repository.

## 5. GitHub Pages

Maps are served from `/docs` on the default branch. `docs/` is the site root, so the URLs are `<Pages URL>markmap/process.html` and `<Pages URL>markmap/structure.html` (`/docs` does not appear in the URL). Repositories made by earlier versions use `interviewer.html` and `onboarding.html`. Renaming breaks published links, so ask first; when renaming, change the README links and the files under `docs/markmap/` together.

**Expected URL** (write it in the README first): `https://<lowercase owner>.github.io/<repo>/`. If the repository is `<owner>.github.io`, the URL is `https://<owner>.github.io/`.

### Check the state

```bash
gh api repos/<owner>/<repo>/pages --jq '.html_url, .source.branch, .source.path, .build_type'
```

| Result | Action |
|---|---|
| 404 (Pages off) | Enable it after the push |
| Default branch + `/docs` | Use it; add only `docs/markmap/` |
| Another branch, `/`, or `build_type: workflow` | An existing site uses it. Do not change it; ask the user where to put the maps |

### Enable it (after the push)

```bash
echo '{"source":{"branch":"<default branch>","path":"/docs"}}' \
  | gh api -X POST repos/<owner>/<repo>/pages --input -
gh api repos/<owner>/<repo>/pages --jq .html_url    # actual URL
```

- On failure, report the message. If it failed because of the plan on a private repository, do not change visibility; present the options: make it public, pay for a plan, or ship without maps. If the user chooses no maps, leave the `maps` section markers empty rather than leaving dead links.
- If the actual URL differs from the expected URL (custom domain), fix the README links, commit, and push again.

### Build and response check

```bash
gh api repos/<owner>/<repo>/pages/builds/latest --jq '.status, .error.message'
# poll every few tens of seconds until built; if errored, report the message
curl -s -o /dev/null -w "%{http_code}\n" <Pages URL>markmap/process.html
curl -s -o /dev/null -w "%{http_code}\n" <Pages URL>markmap/structure.html
```

Both URLs must return 200. Immediately after enabling they may return 404 for a few minutes. If the build is `built` and the URLs still return 404, report it.

## 6. Video constraints (update mode)

The agent decides how to add a video; these are the constraints.

| Method | Constraint |
|---|---|
| Drag and drop in the README editor | Web UI only; not possible from the CLI. Supports `.mp4`, `.mov`, `.webm`. Attachment size: 10 MB on a free plan, 100 MB on a paid plan |
| Commit the video file | Warning above 50 MB; push rejected above 100 MB |
| External link (YouTube, etc.) | No size limit; the README shows only a thumbnail and a link |

A demo thumbnail or screenshot is not a map copy and does not conflict with rule 1.
