import json,sys
t=json.load(sys.stdin)['content']
t=t.replace("(updated 2026-12-25, ~15:55 PT)","(updated 2026-12-25, ~16:20 PT)")
t=t.replace("- **Push is blocked:** GitHub refuses pushes from the chat until the Claude GitHub App is installed on mastorna/oacdp (https://github.com/apps/claude/installations/select_target). Until then the branches exist only in the chat's workspace clone (/home/claude/oacdp); a new chat starts without them.","- **Push works** (Claude GitHub App installed on mastorna/oacdp, 16:17 PT). PRs are opened with `gh api repos/mastorna/oacdp/pulls` (REST; GraphQL is blocked here).")
t=t.replace("commit f8eb6c2, not pushed","pushed; **PR #3** https://github.com/mastorna/oacdp/pull/3")
t=t.replace("commit after 24c0582 amended, not pushed","pushed; **PR #4** https://github.com/mastorna/oacdp/pull/4, base `site-shell`: merge #3 first, then change #4's base to master")
t=t.replace("1. Lincoln: install the Claude GitHub App on mastorna/oacdp; Claude then pushes `site-shell` and `living-drawings` and opens two PRs (site shell first).","1. Lincoln: review and merge PR #3, then PR #4 (after switching its base to master).")
print(t)
