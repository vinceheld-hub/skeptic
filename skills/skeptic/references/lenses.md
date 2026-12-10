# The five lenses, by kind of work

Each bullet names something to do or something to look for. Under each lens you use, read **All work** and the kinds that match the work in front of you. A kind that is not listed under a lens has nothing special there. Skip what cannot apply.

## Contents

- [Rules for every lens](#rules-for-every-lens)
- [Lens 1: Request](#lens-1-request)
- [Lens 2: Reality](#lens-2-reality)
- [Lens 3: Break](#lens-3-break)
- [Lens 4: Ripple](#lens-4-ripple)
- [Lens 5: Finish](#lens-5-finish)

## Rules for every lens

- Checks never touch anything real. Anything that deletes, sends, publishes, deploys, pays or migrates is tried on a copy, in a sandbox or as a dry run. The same goes for anything that writes to live data, accounts or an installed app and for anything that could slow down or stop a service someone is using. If there is none, it goes under "Not checked".
- Your other instructions win where they differ from this file: the platform's, the user's rules and the project's rules.
- "What was changed" means the work in front of you. When someone else made it, that is all of it.

## Lens 1: Request

Is every point done, nothing missing, nothing changed that was not asked? Do earlier corrections, the user's rules and the project's rules still hold?

**All work**

- Go through the numbered points. For each one, open the place that shows it is done. A point you cannot show is not done.
- Read the user's actual words again, not your summary of them. "Remove" means gone everywhere it shows. "Only X" means nothing else moved. "A big update" means visibly different, not polished.
- Read the earlier corrections, the user's rules and the project's rules (`CLAUDE.md`, `AGENTS.md`, memory, project notes, style guides). Check the result against each one that applies. Breaking a rule the user already stated is the error they forgive least.
- Find what was changed that nobody asked for. It gets undone or named in the report. The other places of a correction count as asked for.
- Compare what was not supposed to change with the version before: the diff, a screenshot, the old output.
- The deliverable has the form that was asked: file type, tool, place, language, length.
- Dates, deadlines, prices and promises: nothing in the result that the user did not say or a source does not show.
- When a point can be read two ways, do not pick silently. Take the reading the rest of the request supports, and name the other one in the report.
- What the request left open (order, place, look, wording, defaults) was decided for the person the result is for, and each choice is named in the report. The order of the request is not the order of the result.

**Plans**

- Every point of the request has a step in the plan, and every step serves a point.
- The plan says how each point will be shown to work.

**Instructions for an AI** (prompts, skills, agent briefs)

- Everything the user wants the AI to do is written as an instruction a literal reader would act on. Nothing is only implied.

## Lens 2: Reality

Does it work when really used, the way the person using it will use it? Do they get each thing before they need it?

**All work**

- Use the result the way the person using it will: from start to end, on their device, in their role, with their amount of data, from their starting state.
- Done means observed. A change in another system counts when you see something that only this change can produce.
- A check that cannot fail proves nothing. Before you trust a green result, see the same check go red on a broken version.
- A result that is much better than expected is a suspect, not a success.

**Code**

- Run it. Then run the real flow, not only the unit tests: the form in the browser, the command in the shell, the job on its schedule.
- No real flow yet, as with a library function? Call it with realistic inputs that the tests do not cover.
- Call a real external interface once before you rely on it: in its test mode, or with a call that only reads. A mock proves only your own logic. If the only possible call sends, pays or writes for real, it goes under "Not checked".
- After a deploy, read the logs of the next runs and confirm which version is live.
- Limits of systems you do not own (quotas, rate limits, plan limits, margins): read them from the real account, do not find them by hitting them, and leave a buffer.
- Before something heavy (a load test, a batch job, a second process) runs on a machine that serves real users, measure on a small sample what it needs. That sample is its dry run.

**Interfaces**

- Go through it as the person it is for, from the top down. What do they come for, and what do they want to know first? On the page of a shop or a workshop: is it open, where is it, what does it cost, how do I reach them. That stands at the top, before they choose or fill in anything. What they need for a later step stands before that step, not after it.
- What they read is written for them. A note to the person you work for (nothing is sent yet, this is a demo) belongs in your report, not on the page.
- Open every changed view at each size and in each mode (light, dark) and look at it. A script that reports 0 issues has not looked.
- A color, size or spacing you changed is done when the element shows it: read the computed value on the element in each mode. Your own rule proves nothing, a later rule or a missing dark value cancels it.
- What appears after an action is a view too: the opened form, the error message, the confirmation. Look at each of them, at the small size as well.
- No browser tool? Take screenshots with a headless browser from the shell if one is installed. If not, list the views under "Not checked".
- Click through it: open every tab, dialog and menu once. Hover and focus with a real pointer and keyboard.
- Fill it with realistic data: long names, an empty list, one item, 300 items.

**Data and numbers**

- Recalculate two or three results by hand or by a second route.
- Trace one record from the source to the output.
- Too good to be true: look for lookahead, double counting, a wrong join, a filter that dropped the hard cases.

**Writing and slides**

- Read it as the reader, from the top: what do they want to know first, and does it come first?
- Check every quote, name, number, date and link against its source, character by character where it matters.
- Open the final file in the program the reader will use (the PDF, the deck on the target device), not the preview.

**Plans**

- Which assumption, if false, sinks the plan? Check that one first.
- Read how a tool or service really works before you promise a path through it.

**Research**

- Write three to five questions whose answers would expose an error. Answer each from a source, not from memory and not from your draft.
- Versions, flags, API names, prices, limits: look them up now. They change.
- Two independent sources for anything the conclusion rests on. Note the date of each.

**Instructions for an AI**

- Act it out: take two or three concrete tasks of different sizes and follow the text literally. Better still, when you may start agents, give the text and a task to a fresh one and watch what it does.
- Compare with the same tasks done without the instructions. If nothing changes, the text is not doing anything.
- Check what it says about tools and platforms against their documentation.

**Automations**

- Run it on five realistic inputs, not only the one it was built for.
- Run it twice. Stop it halfway. Is the state still right?

## Lens 3: Break

What makes it fail? Empty, wrong, huge, twice, out of order, the failure path, the neighbors of the case you fixed.

**All work**

- Try: empty, zero, one, very many, very long, negative, missing, duplicated, out of order, another language, special characters.
- The failure path: the network is down, the file is missing, permission is denied, the person using it cancels halfway.
- The neighbors of every fix: the question instead of the statement, the negation, the abbreviation, the list, the range, the case just outside the one you fixed.
- A strict reviewer will find one serious error. Where is it most likely? Look there.

**Code**

- Boundaries (first, last, off by one). Rounding and money: do the parts add up to the whole? Time: time zones, midnight, month end. Two calls at once. Input that gets changed in place.
- Can it hang? Zero or negative step sizes, loops that depend on input.
- The tests themselves: do they depend on today's date, on the order they run in, on data another test left behind? Do they assert fixed values, not the constant from the code?

**Interfaces**

- Narrow and wide windows, zoomed text, long words, a missing image, slow loading, the empty state, the error state.
- Double-click on submit. The back button. A reload in the middle. Submitting with nothing chosen.

**Data and numbers**

- Missing values, duplicates, mixed units, names that merge different things, the boundary date.

**Writing and slides**

- The strongest objection of a reader who disagrees. The sentence that can be misread. The claim without a source.

**Plans**

- Pre-mortem: it is three months later and this failed. What is the most likely reason? It is a finding only when the plan has no answer to it.
- The step everything else waits on: what if it takes three times as long, or does not work at all?

**Instructions for an AI**

- Walk a dozen different requests through the text as a literal reader: tiny, huge, vague, impatient, nobody there to answer. Where does it do too much, too little or the wrong thing?
- Look for two rules that give opposite orders in the same situation.

**Risky actions** (delete, send, publish, deploy, pay, migrate)

- Do a dry run or use a copy first. List and count exactly what will be touched.
- If it stops halfway: is there a way back, and has anyone tried it?

## Lens 4: Ripple

What else uses what was changed, and what could it damage? The same error elsewhere, old rules that override new ones, one number shown in two places, other roles, real data.

**All work**

- Search for every use of what was changed (a name, a function, a style, a term, a number, a file) and look at each.
- The same error elsewhere: if it was wrong here, search for where else it is wrong. A hit in a vendored or generated file is reported, not fixed.
- Real data: try it on a copy of the records as they exist (old entries, empty fields, the longest value), not only on data you just made.
- Run every existing check, the slow ones included, not only the new ones.
- Two places that show the same thing (a number, a status, a name) get it from the same source and say the same.
- Where the work is handed on (to a person, a system, the next step): walk the path from the receiving side. Does the same thing arrive as on the direct path?
- What only the user can do (grant a permission, sign in, flip a setting): name it as theirs to do.

**Code**

- Older rules that win over the new one: CSS specificity and `!important`, config precedence, a later definition, a cached build.
- Partial updates: does saving one field wipe the others?
- A new automation next to an old one: do both now react to the same input?
- Lists that grow together: exports, permission tables, release manifests, translations.
- Access: call each changed endpoint and view in every role. What can the lowest role see of other people's data?
- Stop processes by id, not by a name pattern.
- Version numbers, changelogs, caches: will people actually get the new build?

**Interfaces**

- After a change to a shared style or component, open every page that uses it.
- After removing an element: what held the spacing, the focus order, the scroll position?

**Writing and slides**

- After changing a number, a name or a term, search the whole document set for the old one.
- Table of contents, cross-references, page and figure numbers after every insertion.

**Plans**

- What the plan touches without saying so: other features, data that has to move, people who have to act.

**Instructions for an AI**

- The same term, number and rule read the same in every file. What one file points to exists in the other.
- What it does next to other instructions and skills that apply at the same moment.

## Lens 5: Finish

The small things: leftovers, inconsistencies, states and sizes nobody looked at, wording. They separate careful work from mass production.

**All work**

- Leftovers: debug output, TODOs, commented-out code, placeholder text, test data, temporary files, unused imports and files.
- Consistency by counting, not by impression: how many different spacings, sizes, colors, radii, button styles, date formats, words for the same thing? More variants than the design has patterns is a finding. Count in what was changed and what sits next to it. Count the whole product only when the whole product is the task.
- One word for one thing throughout. Spelling, grammar, punctuation, capitalization, the user's language.
- The first look: the first screen, the first paragraph, the file name, the title, the commit message.
- File names, formats and locations as promised. Links open. Attachments are attached.

**Code**

- Error messages a person can act on. No raw stack trace for a wrong input. No swallowed exceptions.
- Names that say what the thing is. No dead parameters. Comments that are still true.
- The formatter and the linter report nothing. No warning left in the output.

**Interfaces**

- Every state of every changed control: rest, hover, focus, active, selected, disabled, loading, empty, error.
- Alignment and spacing at each size: nothing touching, overlapping, cut off or orphaned. No empty column or box.
- Light and dark: no bright patch in dark mode, no unreadable text. Measure contrast with a tool, do not judge it by eye.
- Motion: transitions end cleanly, nothing jumps or flickers on load.
- Click and touch targets are large enough. The cursor matches the element.
- Icons from one family in one weight. Color only where it carries meaning.
- The swap test: put another name on it. If it would fit any business, nobody chose the look. Choose colors, type and tone for this subject and the people it is for, and name the choice in the report.

**Writing and slides**

- Text fits its box: no overflow, no stray single line, no two fonts on top of each other.
- Numbers carry units and the same number of decimals. Captions, sources and dates are there.
- Does it read as if a person wrote it for this reader? Cut filler, repeated openers and empty emphasis.

**Instructions for an AI**

- One word for one thing: count the names used for the same step, role or result.
- The first screen says what it is for and when to use it.
