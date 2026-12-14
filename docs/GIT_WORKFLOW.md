# Git workflow (each member commits their OWN work: it is graded)

## First time (one person creates the repo)
```
git init
git add .
git commit -m "Initial repo structure"
git branch -M main
git remote add origin https://github.com/<user>/<repo>.git
git push -u origin main
```
Add the other two members as collaborators (GitHub: Settings -> Collaborators). Make the repo private; send the link in the report.

## Everyone else
```
git clone https://github.com/<user>/<repo>.git
```

## Daily work (one branch per member)
```
git checkout -b part-a            # B: part-b, C: part-c
# ... work ...
git add 01_data_audit.ipynb 02_cleaning_splits.ipynb common.py
git commit -m "A: Task 2 - deduplicate before split, overlap check"
git push -u origin part-a
```
Open a Pull Request into `main`, someone else merges. Commit messages start with the part letter (A:/B:/C:).

## Before submission
- Run all notebooks top to bottom, outputs visible; do not commit data/ or artifacts/ (see .gitignore).
- Export the log for Appendix B:  `git log --pretty=format:"%h %an %ad %s" --date=short > docs/git_log.txt`
- Zip the repo as `DLC_A1_semey.zip` (without .git, data/ and artifacts/data_splits.npz; KEEP artifacts/split_manifest.csv.gz).
