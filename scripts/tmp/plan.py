import json,sys
t=json.load(open('/tmp/plan.json'))['content']
old='''An owner searches for a part (say "front brake drum" or "211 405 615") and sees **every version VW made for the split-window bus from 1950 to 1967**, when and why each changed, and **which one fits their own bus**, with the original page of each book one click away.

The user journey this serves:

> Identify my bus → find the part → **see its history and the version that fits** → open the original pages → source what I need.'''
new='''An owner finds a part, by searching ("front brake drum", "211 405 615") or by tapping it on a drawing, and sees **every version VW made for the split-window bus from 1950 to 1967**, when and why each changed, and **which one fits their bus**, with the original page of each book one click away.

There are two ways in, and both must work:

1. **"I know my bus."** The owner has a bus saved in Your bus.
   > Identify my bus → find the part → **see its history, with the version that fits my bus marked** → open the original pages → source what I need.
2. **"I'm browsing" (no bus saved yet).** Added at Lincoln's request (review comment, 2026-12-25). The owner is exploring an interactive drawing and taps, say, the front brake drum. With no bus saved, the history shows **the full range of that part across all the books**: each version with its years and chassis range, and the Progressive Refinements notes on why it changed. The owner can see how the part evolved and **work out which version is right for them**, for example by finding where their bus's year or chassis number falls.
   > Browse the drawings → tap a part → **see every version over the years and why it changed** → choose the right one, or add my bus to have it marked → open the original pages → source what I need.

   In this flow the panel does not pick a version for the owner. It lays out the versions so they're easy to compare: years and chassis ranges side by side, and what changed between one version and the next. It also offers "Add your bus to see which one fits", one tap away.'''
assert old in t; t=t.replace(old,new)
old='''- A **timeline from 1950 to 1967**, one bar per version (part number) with its chassis range, and the version that fits **your bus** highlighted, using the chassis number from Your bus.'''
new='''- A **timeline from 1950 to 1967**, one bar per version (part number) with its chassis range. With a bus saved, the version that fits **your bus** is highlighted, using the chassis number from Your bus. With no bus saved (the "browsing" flow), every version is shown equally, each with its years, chassis range and what changed, and a prompt to add a bus.'''
assert old in t; t=t.replace(old,new)
old='''  - With a chassis number in Your bus, the right version is highlighted, or the page says why it can't tell.'''
new='''  - With a chassis number in Your bus, the right version is highlighted, or the page says why it can't tell.
  - With no bus saved, tapping the drum on the drawing shows every version, with its years, chassis range and the refinement notes between versions, plus an "Add your bus" prompt. No version is marked as the right one.'''
assert old in t; t=t.replace(old,new)
print(t)
