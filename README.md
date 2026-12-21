# wahyunugroho-lab.github.io

Source of https://wahyunugroho-lab.github.io

- `index.html` is the whole site. Edit it, push to `main`, and it deploys.
- `og.png` is the image shown when the link is shared.
- Every day, GitHub Actions reads the Medium RSS feed and adds new stories to the Write-ups section. To run it now: **Actions > Sync Medium and deploy > Run workflow**.

Stories are grouped by title:

| Title contains | Group | Label |
|---|---|---|
| `Proving Grounds` | Proving Grounds | text before the first dash |
| `Hack The Box` | Hack The Box | text before the first dash |
| anything else | Other | full title |

Example: `Jacko — Walkthrough (OffSec Proving Grounds)` is added as "Jacko" under Proving Grounds.

The sync only adds links. To rename one, edit its text in `index.html`. Run `git pull` before editing, because the sync commits to `main`.

To hide a story, do not just delete its link: the sync would add it again while it is still in the feed. Replace the link with a comment that holds the last part of its URL, such as `<!-- 998ad9fdeba9 -->`.
