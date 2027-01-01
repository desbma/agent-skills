---
name: backlog
description: Maintain a backlog in the handoff dir, a list of items worked through one at a time, like fixes or improvements. Load before reading or editing a backlog file, and when the user asks to start a backlog, take up its next item, record new items or close one.
argument-hint: "[REQUEST]"
---

# Backlog

## Layout

For a backlog named `<name>`, in the handoff dir:

- `<name>.md`, the index: a title, the line "Maintained with the `backlog` skill.", a counter of closed items over all items, the checklist of open items in work order, then the one of closed items under `## Closed`, with one line per item, its title linking to the item's file.
- `<name>/context.md`: what every item needs, like the scope, how an item gets implemented and tested, and the facts all items rely on. At most 60 lines and 8 KB.
- `<name>/<topic>.md`, reference files: material only some items need, like the setup of a test harness, each listed in `context.md` with when to read it.
- Subdirectories of `<name>/`: the material items cite, like scripts and experiment outputs.
- `<name>/<NNNN>-<slug>.md`, one file per item: `<NNNN>` is the item's ID zero-padded to 4 digits, `<slug>` a few kebab-case words naming it, like `0004-reject-unknown-keys.md` for item 4. IDs are written unpadded everywhere else.

An index:

```markdown
# Config handling fixes

Maintained with the `backlog` skill.

3/5 items closed

- [ ] 2 [Config parser errors](config-fixes/0002-config-parser-errors.md)
  - [x] 7 [Line numbers off by one after a comment](config-fixes/0007-line-numbers-after-comment.md): `wrnllmks`, `yzkptsxp`
  - [ ] 4 🟠 📋 [Unknown keys accepted silently](config-fixes/0004-reject-unknown-keys.md)
- [ ] 5 🔵 [Watch the config file for changes](config-fixes/0005-watch-config-file.md)

## Closed

- [x] 1 [Crash on an empty config file](config-fixes/0001-empty-config-crash.md): `qzvlmnop`
- [x] 3 [Config reload on SIGHUP](config-fixes/0003-reload-on-sighup.md): declined, superseded by 5
```

After its ID, the line of an open item carries its priority, set by what leaving the item open costs:

- 🔴 critical: serious harm, like a security hole or lost data, or a main purpose defeated
- 🟠 high: a problem or a missed benefit in ordinary use
- 🔵 low: anything else, like a rare case or a cosmetic detail

📋 after the priority marks a settled path: the item's file holds a single change with no open point.

An item with nested items, like 2, is a group: its file holds the context its items share, it carries no icon and no jj revision, it is closed once all its items are, and the counter leaves it out.

## Rules

- An item's ID and file name are set when it is created and never change, and an ID is never reused: a new one follows the highest ID of all the backlogs of the handoff dir. Reorder items by moving their lines in the index.
- Set an item's priority when you create it, then change it only with the user's agreement.
- Re-read the index right before each edit, and change only the lines your edit concerns: other agents may be editing it at the same time.
- The shared files grow by one index line per item, and nothing else. Rewrite `context.md` and the reference files in place when what they hold changes; what concerns a single item goes in its file, never in the index, `context.md` or a reference file.
- An item file opens with `# <id> <title>`, then a `Related:` line naming the few items whose files an agent working on it needs, each with why in a few words; the group of an item is one of them. The rest is a snapshot of where the item stands: what it is about with its evidence, the change it calls for, the tests that prove it, then its open points. Rewrite it in place, with no history of how it got there and no record of routine edits.
- The change is the settled path once the user, or an agent they asked to settle it, has settled one, otherwise the options and what is undecided. Record each decision as soon as the user settles it, and never write any other proposal as settled.
- Add 📋 to an item's line as soon as its path is settled, and remove it when a finding or the user reopens the path, even when told to edit only the item's file.
- Write as fact only what you checked, with its source: file and line along with the jj revision or upstream version they were read at, test or experiment output. Mark anything else as unverified, and never state what the user ran, will run or knows.
- Reference what the code, the jj revisions and the project docs hold instead of copying it.

## Tasks

When the handoff dir holds several backlogs and the request does not say which, ask.

### Start a backlog

Build the backlog from the conversation, or from the document the user names. Name it as the user does, otherwise with a few kebab-case words naming the list. Number the items from the next unused ID, and rewrite cross-references to the new IDs. Close the items the source marks as done, as in [Close an item](#close-an-item). When the source sits at the path of the new index, read it in full before writing over it.

Then give the user the absolute path of the index, and its counter.

### Take up an item

The item is the one the user names, otherwise the first unchecked item of the index that is not a group.

1. Read the index, `context.md`, the reference files it lists for the item, the item's file and the files on its `Related:` line.
2. Check the facts the item file leaves unverified or that the code may have changed since: run tests and experiments, read the code and the upstream sources, search. Correct the item file with what you find.
3. Recap to the user: a short paragraph describing what the item is about, then the change, as the settled path or as the options with your recommendation first, then the open points.

### Record new items

While working on an item or reviewing it, you may find something else to fix. If it belongs in the same change as an open item, add it to that item's file. Otherwise, create a new item yourself, even when told to edit only the current item's file, unless a closed item already covers it. To choose its backlog, read the scope in the `context.md` of every backlog of the handoff dir, and weigh the item against each: the backlog you are working in is not a default. Give it the next unused ID and a priority. Insert its line where the user says, otherwise right before the first open item that depends on it or has a lower priority, or after the last open item; nest it only in a group whose context it shares. Write its file with what is known, update the counter, and tell the user its ID, title and priority. A review finding the user defers is recorded the same way.

### Close an item

When you finish implementing an item, close it without being asked: check its line, remove its icons, end it with the change IDs of the jj revisions holding the change, move it to the end of `## Closed`, and update the counter. When the user declines an item, do the same with "declined" and the reason in a few words in place of the change IDs. A nested item stays in its group; once every item of the group is closed, check the group and move it with its items. When the change later moves to another jj revision, like after a squash, update the line.

Then trim its file to what the code and the jj revisions cannot show: cases checked and left out, accepted limitations, exceptions the user approved, conventions later items must follow. A later item bound by such a convention names this item on its `Related:` line. Never delete an item file.
