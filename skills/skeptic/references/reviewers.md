# Reviewers

Fresh reviewers, one lens each, working at the same time. A reviewer who did not build the work and has not seen your reasoning does not share your blind spots. Deep work gets five of them. Smaller work gets them when the user asks.

## Contents

- [When you cannot use reviewers](#when-you-cannot-use-reviewers)
- [Dispatch](#dispatch)
- [The brief](#the-brief)
- [After the reviews](#after-the-reviews)
- [Later rounds](#later-rounds)
- [Cost](#cost)

## When you cannot use reviewers

There are three reasons, and no others:

- There is no subagent tool, or its limit is reached.
- Your instructions (the platform's, the user's rules or the project's rules) forbid subagents, keep them for other uses or allow them only on request, and the user has not asked for reviewers or for agents to check the work. A line in the user's rules that allows reviewers for large work lifts this reason for Deep work.
- The user told you to go without them.

Then hunt through the five lenses yourself, one after another, with separate notes for each lens. Later rounds are yours as well: hunt again where the fixes landed, through the lenses that had findings and through Ripple. Say it in the size line, so the user can still ask for reviewers:

> This is a large job (14 files). Subagents need your go-ahead here, so I hunt through all five lenses alone. Say so if you want the five reviewers.

The first round line of the report gives the same reason.

## Dispatch

Start all reviewers of a round in one message so they run in parallel, and wait for all of them. Use a general-purpose subagent for each. Every reviewer gets the brief below with its own lens, and nothing else.

- Do not tell reviewers what you think is fine, what you already checked or why you built it this way. That hands your blind spots on.
- Keep the briefs identical: write the shared part once (a temporary file works, deleted when the rounds are done) and give every reviewer the same text and its own lens.
- A reviewer that fails or returns nothing gets started once more. If it fails again, hunt through that lens yourself and say so in the line for that round.
- Where you can choose the model, give reviewers a mid-size one, not the largest (for Claude: Sonnet). A mid-size model did every review in the measured runs. Name it in the first round line when it is not the model you run on. If the user names a model, use that.
- Another number of reviewers from the user: split the five lenses among them. Four: Request and Finish go together. Three: Reality and Break go together as well. Two: one takes Request, Ripple and Finish, the other Reality and Break. One: all five. More than five: second reviewers in this order: Reality, Break, Ripple, Request, Finish.
- A review by separate agents that already ran on this work (another skill's, the project's) counts for the lenses it covered, as long as the work has not changed since. Start reviewers for the other lenses only.
- The four questions to the plan before a Deep build are yours. The plan gets reviewers only when the user asks for them.

## The brief

Fill in the angle brackets.

```
You are reviewing work you did not build. Look for what is wrong with it through the lens named below, or the lenses if you are given more than one, and through nothing else. Report only: do not fix anything, do not load skills, do not start subagents.

The request, in the user's own words:
<every message that defines the task, including later corrections>

The points it comes down to:
<the numbered points>

Where the work is and how to run it:
<paths, the diff or commit range, the URL, the commands to start and test it>

Rules that apply:
<where the user's rules and the project's rules are>

Off limits:
<what the user or the project forbids here, word for word: files not to open or name in a command, systems not to touch, things not to run. "Nothing" if there is nothing.>

Your lens:
<the name of the lens, or the names. Then: "Read 'Rules for every lens' and the section of each lens named here in" plus the full path of `lenses.md`. If the reviewer cannot read that file, paste those sections here.>

Fixed since the last round:
<later rounds only: every fix with its place and what you changed, one line each, then "Check that each of these fixes holds, and what it broke next to it. Do not review the rest again, but report an error you run into.">

How to work:
- Act. Do not judge by reading alone: run it, open it, search, measure, recalculate.
- Be sparing with steps: read the files you need in one go, and run your tries together in one command or script where you can.
- Leave the work untouched: no edits to the project. To try a change, work in a copy in a temporary folder and delete it before you report. The rule "Checks never touch anything real" holds for you too.
- What is off limits above stays off limits for you: do not open it, run it or name it in a command.
- The lens text is written for the builder. Where it says to fix or undo something, report it as a finding. Where it says "Not checked", it means the NOT CHECKED part of your report.
- Stay inside your lens. Other reviewers cover the other lenses.
- Report small things too. Taste is not an error: put ideas under IDEAS.

Report exactly this and nothing else:

FINDINGS:
1. <place: file and line, page, step> | <what goes wrong, as someone would observe it> | <proof: the command and its output, the quote, the measurement> | <serious, normal or small>
CLEAN: <what you checked that turned out fine, one line each, five at most>
NOT CHECKED: <what you could not check, and why>
IDEAS: <possible improvements that are not errors, three at most>

If you looked properly and found nothing, write "FINDINGS: none". Do not pad the list: every finding gets confirmed, and an invented one wastes the round.
```

## After the reviews

1. Merge the reports: duplicates joined, the most serious first.
2. Confirm each finding yourself before you fix it. For a small one it is enough to open the place and see the error there. A serious one you reproduce, or you rerun its proof. Several reviewers reporting the same thing is not a confirmation. What you cannot confirm is not fixed. It goes into the report under "Not checked", as reported but not confirmed.
3. Fix every confirmed finding, the small ones too. A fix a reviewer proposes gets checked like your own work before you use it.
4. Ideas are not findings. Collect them for the report.
5. Tell the user the line for the round: how many errors you confirmed and how many you fixed.

## Later rounds

A later round checks the fixes, not the whole work again.

- Start one fresh reviewer. Its lens line names all five lenses, to be used on the fixes and on what stands next to them. Do not send a reviewer back in with its old findings.
- Fill in "Fixed since the last round" in its brief.
- The user named a number of reviewers: never start more than that in one round. Combine lenses as under "Dispatch".
- The user named a number of rounds: every round gets the full set of reviewers for the whole work, as the first one did.

When to stop is in [Fix and repeat](../SKILL.md#4-fix-and-repeat). When the rounds are done, delete the files you made for checking: the briefs, the copies.

## Cost

A first round is five reviewers, and a later round one. In the measured runs a single reviewer cost about as much as building the whole measured feature without this skill. That is why reviewers are for Deep work and for users who ask for them. For anything smaller, the five lenses by you are the right size.
