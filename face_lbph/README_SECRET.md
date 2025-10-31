Security / secrets guidance

This repository must not contain your Firebase service account JSON (private key).
Follow these steps to keep secrets out of Git and to remove them if they were committed.

1) Put the real key outside the repository
   - Recommended: ~/.face_lbph/firebase_key.json
   - Or any folder that is not tracked by Git.

2) Set an environment variable so the code can find it
   - Windows PowerShell (per-session):

     $env:FIREBASE_KEY_PATH = "C:\Users\<you>\\.face_lbph\\firebase_key.json"

   - Or add it permanently in System Environment Variables.

3) Ensure `.gitignore` includes the key
   - This repo already contains entries for `firebase_key.json` and related patterns.

4) If you accidentally committed the key
   - Revoke the key immediately in the Firebase Console (service accounts -> revoke / rotate key)
   - Remove the file from the repository and rewrite history (choose one):

     - Quick removal (keeps history):

       git rm --cached PATH/TO/firebase_key.json
       git commit -m "Remove secret file"
       git push origin main

     - Rewriting history (removes file from past commits). Use with caution and coordinate with collaborators.
       a) Using BFG (recommended for non-experts):

          Download BFG: https://rtyley.github.io/bfg-repo-cleaner/
          java -jar bfg.jar --delete-files firebase_key.json
          git reflog expire --expire=now --all && git gc --prune=now --aggressive
          git push --force

       b) Using git filter-repo (powerful, recommended):

          pip install git-filter-repo
          git filter-repo --path "PATH/TO/firebase_key.json" --invert-paths
          git push --force

5) Verify no secret remains
   - Use `git log --all -- PATH/TO/firebase_key.json` to check.
   - Optionally use a scanner like `git-secrets` or `truffleHog`.

If you want, I can:
 - run a small check to show whether `firebase_key.json` is currently tracked,
 - help you run BFG or git-filter-repo commands (I will not run destructive commands without your confirmation).
