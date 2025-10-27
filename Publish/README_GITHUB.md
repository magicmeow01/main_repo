Publishing this project to GitHub and pulling on production

Goal
- Put your local code on GitHub so the production server can pull updates securely.

What you need
- A GitHub account and a new, empty repository (private recommended).
- Git installed locally and on the server (already covered in Publish/README.md).

1) Prepare the repo locally (DO NOT commit secrets)
From your project root on your laptop/workstation:

   # Initialize git if not already
   git init

   # Ensure secrets and runtime files are ignored
   # If you already have a .gitignore, verify it contains these patterns.
   cat >> .gitignore <<'EOF'
   # Python
   __pycache__/
   *.py[cod]
   .venv/

   # Django runtime
   db.sqlite3
   static/        # Collected at runtime
   media/         # User uploads
   .env

   # Node
   node_modules/
   EOF

   # Optional cleanup: if these were previously committed, untrack them
   # (run each only if needed; safe to skip)
   git rm -r --cached .venv || true
   git rm -r --cached node_modules || true
   git rm -r --cached static || true
   git rm -r --cached media || true
   git rm -r --cached db.sqlite3 || true
   git rm -r --cached .env || true

   # Add and commit code
   git add .
   git commit -m "Initial commit: Magic Meow cattery site"

2) Create the GitHub repository
- On GitHub, create a new repository (private recommended), e.g.:
  https://github.com/<your-user>/magic-meow

3) Connect and push to GitHub

   # Using SSH (recommended)
   git remote add origin git@github.com:<your-user>/magic-meow.git
   git branch -M main
   git push -u origin main

   # If you prefer HTTPS (not recommended for servers), use:
   # git remote add origin https://github.com/<your-user>/magic-meow.git
   # git push -u origin main

4) Allow the production server to clone (two options)
Option A: Deploy key (best for single-repo access)

   # On the server, as the app user
   sudo -u magicmeow -H bash -lc 'ssh-keygen -t ed25519 -C "deploy@magic-meow.nl" -f ~/.ssh/id_ed25519 -N ""'
   sudo -u magicmeow -H bash -lc 'cat ~/.ssh/id_ed25519.pub'

- Copy the printed public key into GitHub → Your repo → Settings → Deploy keys → Add deploy key → Read access.

Option B: User SSH key (grants access to all repos in your account)

   # On the server, as the app user
   sudo -u magicmeow -H bash -lc 'ssh-keygen -t ed25519 -C "magicmeow@server" -f ~/.ssh/id_ed25519 -N ""'
   sudo -u magicmeow -H bash -lc 'cat ~/.ssh/id_ed25519.pub'

- Copy the public key into GitHub → Settings (of your account) → SSH and GPG keys → New SSH key.

5) Clone on the production server

   # If you haven’t copied the code yet, clone into /srv/magic-meow
   sudo -u magicmeow -H git clone git@github.com:<your-user>/magic-meow.git /srv/magic-meow

   # If the code is already present (from earlier steps), just set the remote once
   cd /srv/magic-meow
   sudo -u magicmeow -H git remote add origin git@github.com:<your-user>/magic-meow.git || true
   sudo -u magicmeow -H git fetch origin
   sudo -u magicmeow -H git checkout -B main --track origin/main

6) Pulling updates on production
Whenever you push new commits to GitHub:

   cd /srv/magic-meow
   sudo -u magicmeow -H git pull --rebase
   sudo bash Publish/deploy.sh

Notes and best practices
- Never commit .env, db.sqlite3, media/, or collected static files. Use Publish/gen_env.sh to create .env on the server.
- If you need large binary design assets tracked, consider Git LFS.
- Keep the repository private. Grant read-only access to the server via a deploy key.
- Ensure DEBUG=False in production.

