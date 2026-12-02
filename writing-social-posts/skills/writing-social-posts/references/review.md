# Reviewing the log

The log at `.agents/social-log.md` shows what worked. Review it when the author asks
how their posts are doing, and before planning a week once it holds ten rows or more.

## Steps

1. Run the summary script on the log. It needs Python 3 and nothing else:

   ```bash
   python3 <skill-dir>/scripts/log_review.py .agents/social-log.md
   ```

   It prints the mix by job against the 40/30/20/10 target, and the median
   impressions and out-of-network share per job and per format.
2. Read the numbers against the jobs. Growth posts are judged by out-of-network
   share: they exist to reach strangers. Authority posts by comments and profile
   visits, conversion posts by calls or sign-ups the author reports.
3. Name at most three changes for the next weeks, each tied to a number in the
   summary: more of a format that reached strangers, less of one that did not, a
   job the mix is short of.

## Cautions

- Fewer than five posts in a group says nothing. Say that instead of a trend.
- Reach depends on the day, the image, and luck. One viral post does not make a
  format; two or three that beat the median do.
- Rows without numbers are skipped; ask the author to paste the numbers from the
  post's analytics page.
