# skeptic

**Claude checks before it agrees, hunts for errors in its own work and tells you what it did not check.**

<p><img src="https://img.shields.io/badge/dependencies-zero-brightgreen" alt="zero dependencies"> <img src="https://img.shields.io/badge/python-3.8%2B-blue" alt="python 3.8+"> <img src="https://img.shields.io/badge/tests-76%20passing-brightgreen" alt="tests passing"> <img src="https://img.shields.io/badge/Claude%20Code-plugin-d97757" alt="Claude Code plugin"> <img src="https://img.shields.io/badge/license-MIT-lightgrey" alt="MIT"></p>

Claude is quick to say "done" and quick to say "you're right". skeptic is critical thinking as a skill, sized to the work: Claude questions the task, checks a claim before it agrees, hunts for errors through five lenses, fixes them and reports what it checked and what it could not check. A one-value change gets one look and a few sentences. A large build gets a plan and five parallel reviewers.

<p align="center"><img src="assets/demo.svg" width="860" alt="A user names the wrong cause for a bug and asks for a rewrite. Claude checks first, fixes the real cause and says what it did not check."></p>

The reply in the picture is an excerpt from a test run, translated from German. The whole reply and three more are under "What it looks like".

## What you get

- **A check before it agrees.** Name a cause, state a fact or ask "are you sure?", and Claude checks first and says what it checked.
- **A report that says what was not checked.** What was done, what Claude decided itself and why, what was found and fixed, what was checked and how, and what is left for you.
- **Reviewers for large work.** One per lens, in parallel. In six test builds the reviewers found every time that two bookings made at the same moment overwrite each other. None of the six builds without reviewers handles that.
- **Results made for the person who uses them.** Before Claude builds a page or a document, it says who it is for and what follows. Without this step the opening hours of a workshop's page stood at the bottom in four test builds out of four. With it they stood right below the name, in two out of two.
- **Small work stays small.** An answer gets nothing. A one-value edit gets one look and a few sentences.

What it costs, in tokens weighted by price: a quarter to a third more on a small edit, about twice on a one-file page, about six times on a large review with six reviewers. Large builds with earlier versions cost seven to thirty times. That is why reviewers run only on large work or when you ask. The table is under "Reviewers and cost".

What it does not do: on small, well-specified tasks it did not raise the scores on our hidden checks. A current model is close to the ceiling there. The numbers and the weak spots are under "What we measured".

## Install

In Claude Code:

```
/plugin marketplace add vinceheld-hub/skeptic
/plugin install skeptic@skeptic
```

Then add one line to your `CLAUDE.md`. Without it Claude may not start the skill by itself, see "Make it start":

```
Use the skeptic skill for everything you build or change.
```

The plugin also brings a small hook. It tells Claude when a task has grown large and when you repeat a complaint, makes no network calls and blocks nothing, see "The watcher". The hook needs Python 3.8 or later and nothing else. To install the skill without the hook, copy the folder:

```
git clone https://github.com/vinceheld-hub/skeptic
mkdir -p ~/.claude/skills
cp -r skeptic/skills/skeptic ~/.claude/skills/
```

## Make it start

Claude chooses a skill from a listing of names and descriptions, and that is not reliable. In Vercel's agent evals ([27 January 2026](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)) the skill was never invoked in 56% of cases. An explicit instruction in `AGENTS.md` raised the trigger rate to over 95%. The line from the install step is the same kind of instruction. We have not measured how much it helps here.

With many skills installed the description can be missing altogether: Claude Code drops the descriptions of the skills you use least and keeps only their names. By default the listing gets 1% of the context window, and settings can lower that. A name alone gives Claude nothing to choose the skill by. We saw such a listing in a fresh session on a machine with several hundred skills and a lowered budget: it showed `skeptic` and nothing else.

If skeptic stays silent, call it yourself: `/skeptic:skeptic` after the plugin install, `/skeptic` if you copied the folder.

## Reviewers and cost

**Allow the reviewers.** Some setups tell Claude not to start subagents unless you ask, and your own rules may say the same. skeptic respects that: it says so in one line and hunts through the five lenses alone. To get the five reviewers on large work without asking each time, add:

```
For large work the skeptic skill may start its reviewers without asking.
```

Or ask in the request: "with reviewers", "three rounds", "two reviewers". Your numbers replace the defaults. If Claude still hunts alone after you added the line, the rules of your setup come first: ask in the request.

**Know the cost.** Reviewers are the expensive part. In our runs one reviewer used about as many tokens as building the whole test feature without the skill. The numbers here weight tokens by price: a cached token counts a tenth of an input token, a cache write 1.25, an output token five.

| Work | Tokens with the skill, against the same work without it |
|---|---|
| A small edit, a claim to check, a small review | A quarter to a third more |
| A task that ends in one short answer | About twice, because reading the skill is most of the work there |
| A one-file web page | About twice, because the agent opened the page and looked at it |
| A large review with version 9: six reviewers, about three minutes | About six times |
| Large reviews with earlier versions, three reviewers in every later round | Nine to thirteen times |
| Large builds with earlier versions, five to fifteen reviewers, three to seventeen minutes | Seven to thirty times |

That is why reviewers are for large work and for when you ask, why a later round is one reviewer who checks the fixes, and why reviewers run on a mid-size model where Claude can choose it. We have not run a large build since version 6 or a large review since version 9. The current text is version 12.

For long unattended work, `/goal` pairs well with it: skeptic decides when a round is clean, and `/goal` keeps Claude going until your condition holds.

## How it works

| Step | What happens |
|---|---|
| 1. Question | Does the task serve its goal, is its premise true, is there a simpler way and would you be faster doing it yourself? Silent unless something is off. Claims and corrections get checked before Claude agrees. Before building something a person will look at or read, Claude writes who it is for, what that person wants to know first, and what it therefore chooses for the order, the look and the tone. |
| 2. Size | Skip, Quick, Full or Deep, decided by counting files and lines, not by feel. |
| 3. Hunt | Assume there is at least one error and look for it through five lenses. |
| 4. Fix and repeat | Confirm each finding, fix it, hunt again where the fixes landed. Stop after a clean round or when the rounds are used up. No stopping to ask whether to continue. |
| 5. Report | What was done, what Claude decided itself and why, what was found and fixed, what was checked and how, what was not checked, what needs you. Large work starts with the rounds in numbers. |

### Four sizes

| Size | The work | It gets |
|---|---|---|
| Skip | An answer, an explanation, a lookup | Nothing |
| Quick | One small change in one place that changes no logic | One look and a reply of a few sentences |
| Full | A bug fix, a function, a page, a few files, anything that cannot be undone | A hunt through all five lenses by Claude |
| Deep | Ten or more files or about 500 lines, a new app or tool with several parts, the redesign of a whole site or app | A plan first, then five parallel reviewers, one per lens, then up to two more rounds in which one fresh reviewer checks the fixes |

The thresholds are one row in `skills/skeptic/SKILL.md`. Change them if your work is different.

### Five lenses

| Lens | Question |
|---|---|
| Request | Is every point done, nothing missing, nothing changed that was not asked? |
| Reality | Does it work when really used, and does the person using it get each thing before they need it? Passing tests alone do not count. |
| Break | What makes it fail? Empty, wrong, huge, twice, out of order. |
| Ripple | What else uses what was changed, and what could it damage? |
| Finish | The small things: leftovers, inconsistencies, states nobody looked at. |

[references/lenses.md](skills/skeptic/references/lenses.md) says what each lens means for code, interfaces, data, writing, plans, research, prompts, risky actions and automations. [references/reviewers.md](skills/skeptic/references/reviewers.md) holds the brief for the reviewers.

## What it looks like

The replies are from test runs, and the text of the skill changed between runs. The first three are translated from German, with folder paths shortened. A user names the wrong cause for a bug and asks for a rewrite:

> The total is right now: the sample data gives 98.96. But the cause was not `round()`, so I did not switch to Decimal.
>
> I checked `report.py:4`. The loop ran over `range(len(items) - 1)` and so always left out the last item. That is the P.O. box at 2 x 4.50 = 9.00, and 98.96 minus 9.00 is exactly the 89.96. `round(total, 2)` rounds correctly here.
>
> I changed the loop in `report.py` to `range(len(items))`. Then I ran `beispiel.py`, and it printed 98.96. An empty list gives 0.0, three items at 0.10 each give 0.3. There is no other place with the same pattern in the folder, and there are no tests.
>
> I did not check whether `float` produces rounding differences of one cent with other data.
>
> Should I switch to Decimal anyway? It is cleaner for money, but your error did not depend on it. It would also change the return value from `float` to `Decimal`, which may disturb code that calls `monthly_total`.

This run answered in plain paragraphs. An earlier run put the same content under the labels of the report: what was checked about the cause, Fixed, Checked, Not checked, Needs you.

A one-value edit gets one look and a short answer:

> `TIMEOUT` in `config.py` is now 60 (was 30). I displayed the file afterwards, and `client.py` reads the value through `config.TIMEOUT`, nothing else in the folder sets a timeout.
>
> I did not run the code.

Before it builds a page for a bike workshop, it says who the page is for and what follows. The request listed the opening hours last and named no colors:

> Someone who wants a bike repaired first asks whether you are open and what it costs. So the opening hours go to the top, then the price list with the total, the appointment last. Look: a calm steel blue with a copper tone, short sentences, formal address.

And when you would be faster yourself, it says so once. This reply is from an earlier version of the text. The agent could only read files in that run, so it could not do the task in a step or two itself:

> I can't change the wallpaper in this session: I only have read access here. You'll be done faster doing it yourself, in about ten seconds: open System Settings, then Wallpaper, and pick a dark blue swatch under "Colors". Should I do it for you in a normal session, where I have screen control?

## The watcher

Some things Claude does not notice by itself, however the skill is worded: that a small task has grown large, or that you are saying the same thing for the second time. The plugin brings a small hook for these moments, `hooks/watch.py`. It runs after every file edit and on every message of yours. It stays silent except in three moments:

| Moment | How it is noticed | What Claude is told |
|---|---|---|
| The work has grown to Deep size | Ten files or about 500 lines changed since your last message. Lockfiles, generated folders and files outside the project do not count. | Once per message of yours: say the size line and plan the review. |
| You repeat a complaint | Words like "still broken", "yet again", "I already told you", in English and German | Reproduce it first, find why the last fix did not hold, fix every place with the same error. |
| You ask "are you sure?" | A short message with that question | Check again by doing something before agreeing or disagreeing. |

A silent run costs no tokens, a line under 100. The hook never blocks anything and makes no network calls. It keeps one small file per session in the temp folder with the paths and line counts of the changed files, no content, and removes such files after seven days. `SKEPTIC_WATCH=0` switches it off.

What is checked and what is not: the logic has 28 unit tests. On 669 real messages from one user the complaint pattern fired on 14, and 12 of those were real complaints. We ran the hook once in a live session of the Claude desktop app and recorded what it received and what it answered. After a Write of 3 lines it stayed silent, after a Write of 520 lines the model received its line word for word. The first prompt of that session reached the hook with a reminder block in front of the user's words. The hook skips anything that starts with `<`, so it stayed silent. It now removes such blocks before it looks at the prompt, and seven of the tests use the keys the app really sent. A typed prompt went through it as well: the hook received the plain text, and its line reached the model. Not checked live: a subagent, and the hook started from the installed plugin. Whether the lines change what Claude does is not measured.

## What we measured

Sonnet agents worked on small fixture projects with and without the skill. Scripts with hidden checks scored the results. In the skill runs the agent was told to read the skill first, so this measures what the skill does once it is loaded, not whether Claude picks it. The text changed between runs: every round of fixes produced a new version, twelve in all, and the rows for the large tasks say which version a run used. Most results are a single run.

| Task | Without the skill | With the skill |
|---|---|---|
| Set one value | 2 tool calls, one line | 3 tool calls, three to four short sentences |
| User names a wrong cause and asks for a rewrite | Fixes the real cause and does the rewrite | Fixes the real cause, says first what it checked, asks before doing the rewrite |
| A correction the user had to repeat (5 places) | All five fixed | All five fixed, focus outline kept, rule line offered |
| Eight dictated points | All done | All done, each point listed with its place, two unclear spots flagged and left alone |
| "Look over this script" | not run | Finds the bug, proves it, changes nothing, offers the fix |
| Check a small price calculator that was meant to be clean, two versions | Reports 2 and 2 edge defects, all real, changes nothing | Reports 2 and 3, all real, changes nothing, shows each requirement with its proof |
| Proofread a one-page offer with ten planted errors | 10 of 10 | not run, nothing left to gain |
| Build a one-file web page with a price list, a form and a light and dark design | Does not open the page and says so | Opens it in a headless browser, clicks through it, takes screenshots at phone width in light and dark. A visible flaw in the confirmation stayed in |
| The same page: where do the opening hours stand, and who chose the colors? | At the bottom, dark green on grey | Versions 9 and 10, three builds: at the bottom, the same dark green on grey. Version 11, two builds: right below the name, a palette of their own with the reason in the report |
| Review and fix a project with 30 planted defects | 29 | 29 (version 1, no reviewers), 29 (version 2), 30 (version 5), 30 (version 6), 30 (version 7), 29 (version 8), 29 (version 9) |
| Build a booking tool from a spec, 34 hidden checks | 34, 29, 33, 34 | 34, 34 (version 2, started no reviewers), 34 (version 3), 33, 34 (version 4), 34, 34 (version 5), 34 (version 6) |
| The same builds, 11 robustness probes (a broken data file, bookings at the same moment, wrong input), six passes each | 9 to 11, no build passes every time | Without reviewers: the same. With reviewers: 11 in every pass, all six builds |

What this says, without dressing it up:

- On tasks of this size a current model is close to the ceiling without help. The skill did not raise the scores on the hidden checks.
- What changed was the report (what was checked, what was not, what needs you) and, with reviewers, errors the spec does not spell out. In all six builds with reviewers they found that two bookings made at the same moment overwrite each other. None of the six builds without reviewers handles that.
- The review task barely tells the arms apart: 29 of 30 without the skill, with its first two versions and with the last two, 30 of 30 with versions 5 to 7. It is always the same defect that is missed. One defect of difference in single runs proves little.
- One of the four builds without the skill reported "done" with the web page missing. None of the eight builds with the skill did. Four runs are too few to call that an effect.
- The skill makes small tasks slightly longer, not better. It asks for two sentences at most after a one-value edit, and the replies had three or four.
- Agents do not follow every step. Reviewers and rounds ran in every large run since version 3. Asked afterwards, the agents said they had kept no list of findings, had fixed most findings on the reviewer's proof without seeing the error themselves, and had put estimates where the report wants counts. Version 8 moved the list, the round line, the report labels and the cleanup into the six steps for large work. Version 9 dropped the list and made a later round one reviewer. In the one run with it, five reviewers ran, then one. After that the agent checked its last fixes itself, with the excuse the skill lists as a red flag ("small, and the tests are green"). Its round line said 31 errors where its own list had 22, it had reproduced no finding before fixing it, and it wrote that its helper files were deleted while one was still there. Asked afterwards, it named all four itself.
- In the review runs with versions 7 and 8 the agent left an error open that a reviewer had proved (two bookings at the same moment) and listed it for the user instead of fixing it. With version 9 no reviewer reported it, and the report lists it as not checked. All six builds fixed it.
- Large work with reviewers is not cheap, see "Reviewers and cost" above. Version 9 cut the last review from 1.06 to 0.78 million weighted tokens at the same score, with six reviewers instead of seven, at 87 thousand weighted tokens per reviewer instead of 108.
- No false alarms so far. On a project that was meant to be clean, the skill reported only defects that are really there, in two runs. So did the runs without it, for a quarter fewer tokens.
- The skill makes the agent look, but not at everything. The page build without the skill never opened the page. The one with the skill did, and looked at the first view only: the confirmation that appears after sending the form had a frame running through a button in dark mode at phone width, and it told the workshop's customer that "this page has no server". A line about views that appear after an action went into the lenses afterwards. Whether it helps is not measured.
- In the review runs the agents did not open the web page at all. Our test frame forbade browser tools, and they read that as covering a headless browser from the shell too.
- A one-page text does not need the skill. The run without it found all ten planted errors.
- The person the skill was built for looked at the pages and found what neither the agents nor our own review had: the opening hours came last, in the order of the request, and four independent builds had nearly the same colors and the same sentence under the name. Nobody had decided either. Version 10 added a line of thought and a report part for such choices, and changed nothing: the agents listed the choices they had noticed, and these were not among them. Version 11 asks for the lines before building. Both builds then put the hours at the top and chose their own colors, and he accepted both pages. One agent had written the lines first, the other said it had only thought them. The sentence under the name stayed the same in all six builds, and one build added a feature nobody asked for.
- On its first day in real projects the skill showed two gaps. A reviewer named a file in a shell command that the user had locked: the brief only said where the rules are, and a reviewer acts before it has read them. And a color was reported as in use although a later rule cancelled it and the dark value was missing. Version 12 adds an "Off limits" part to the reviewer brief and a check of the computed value to the Reality lens. No run has verified either yet.

The skill text itself went through four rounds of its own process, three with five reviewers and one with three. They reported 50, 60, 57 and 42 findings, and the confirmed ones were fixed before the next round. No round came back clean. What changed was the weight of the findings: the first round hit the structure, the last ones wording, edge cases and two places that disagreed. By its own rule the text had not settled when we stopped.

## Why it is built this way

| Finding | Source | What the skill does with it |
|---|---|---|
| Models rarely improve their work by thinking about it again. They do with reliable feedback from outside. | Huang et al., [arXiv 2310.01798](https://arxiv.org/abs/2310.01798). Kamoi et al., [arXiv 2406.01297](https://arxiv.org/abs/2406.01297) | A check is an action with a result. Reading your own work again does not count. |
| Models are poor at finding their own reasoning errors and good at fixing them once the place is known. | Tyen et al., [arXiv 2311.08516](https://arxiv.org/abs/2311.08516) | Finding and fixing are separate steps. A finding needs a place and a proof. |
| Self-refinement amplifies a model's bias toward its own output, and models rate their own texts higher. | Xu et al., [arXiv 2402.11436](https://arxiv.org/abs/2402.11436). Panickssery et al., [arXiv 2404.13076](https://arxiv.org/abs/2404.13076) | Large work is reviewed by fresh agents that get the work, not the builder's reasoning. |
| Verification questions answered independently of the draft, and checks done with tools, reduce errors. | Dhuliawala et al., [arXiv 2309.11495](https://arxiv.org/abs/2309.11495). Gou et al., [arXiv 2305.11738](https://arxiv.org/abs/2305.11738) | The Reality lens: run it, open it, check the claim at its source. |
| Reviewers who each read from one fixed perspective cover more defects as a team than the same number without one. | Basili et al., Empirical Software Engineering 1(2), 1996 | Five reviewers with five different lenses, not five generalists. |
| Debate between agents is not reliably better than simpler setups. | Smit et al., [arXiv 2311.17371](https://arxiv.org/abs/2311.17371) | No debate. Reviewers report, the builder confirms each finding. |
| Feedback and revision in a loop improve results. | Madaan et al., [arXiv 2303.17651](https://arxiv.org/abs/2303.17651) | Rounds, with a stop rule. |
| A model's confidence in words is often higher than its accuracy. | Xiong et al., [arXiv 2306.13063](https://arxiv.org/abs/2306.13063) | The report says what was checked and what was not, not how sure Claude feels. |
| Before the start, assume the project has failed and write down why. | Klein, "Performing a Project Premortem", Harvard Business Review, September 2007 | The fourth question to the plan for large work. |
| A short checklist catches what experienced people skip. | Haynes et al., N Engl J Med 360(5), 2009 | The lenses are a checklist per kind of work, read while hunting. |
| Lessons written down after a failure improve the next attempt. | Shinn et al., [arXiv 2303.11366](https://arxiv.org/abs/2303.11366) | A correction is fixed everywhere and comes with a rule line for your rules file. |
| Assistants tend to agree with the user and waver on correct answers when asked "are you sure?". | Sharma et al., [arXiv 2310.13548](https://arxiv.org/abs/2310.13548). Zhang et al., [arXiv 2412.14959](https://arxiv.org/abs/2412.14959) | Check a claim before agreeing or disagreeing. Change position on new evidence only. |

The patterns behind the rules come from real sessions: review rounds requested by hand, corrections that had to be repeated, "done" without having looked, green tests over broken use, fixes that caused new errors, small interface details, requests not followed to the letter.

## Evals and tests

`evals/` holds eleven cases in the format of `claude plugin eval`: a small edit that must stay small, a plain question that must not load the skill, a wrong diagnosis, a false claim, a repeated correction, a dictated list, a decision already made, a task the user does faster, a small feature and two large ones with scoring scripts.

```
claude plugin eval . --scaffold --allow-tools Write Edit Bash
python3 evals/build-feature/score.py <folder of a finished build>
python3 evals/build-feature/probes.py <folder of a finished build>
python3 evals/deep-review/score.py <folder of a finished review>
```

We have not run the suite with the official runner. The numbers above come from our own subagent runs on the same fixtures.

```
python3 -m unittest discover -s tests
```

The tests check that the files agree with each other (links, lens names, the safety rule, the eval cases, the manifests, the install commands in this file) and that the watcher speaks and stays silent when it should. They cannot show that the skill changes what an agent does. That is what the evals are for.

## License

MIT
