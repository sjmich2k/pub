---
name: "prereq-knowledge-graph"
description: "When the user asks about a concept and wants its prerequisites, or asks for a prerequisite/knowledge graph or learning map, render an interactive local knowledge graph inline instead of prose."
---

# Prerequisite knowledge graph

Render an interactive prerequisite DAG for a target concept inline in chat (Visualizer `show_widget`, HTML mode). The engine lives in `kg.js` on jsDelivr (repo sjmich2k/pub); the widget contains ONLY the data object passed to `KG.render`. Never inline or redesign the engine.

## Steps
1. Identify the target concept and context (paper/page the user is reading, field).
2. Design the graph (this is the real work):
   - 8-12 nodes on levels 0..4, top-to-bottom: 0 = foundations, max level = the single target node. At most 4 nodes per level.
   - Include only prerequisites actually needed for the target.
   - `label` <= 16 chars (abbreviate if needed). `sub` = short subtitle, <= 10 Korean chars or ~16 Latin chars.
   - `full`: REQUIRED when `label` is an acronym or initialism (CLIP, VAE, CNN, DDPM, LDM, CFG, RLHF...) or an abbreviation. The full expanded name, e.g. `full:"Contrastive Language-Image Pre-training"`. Shown under the title in the detail panel and as the node tooltip. Omit when the label is already a full word.
   - `col` = horizontal slot 0..3 (halves allowed, e.g. 1.5). Assign cols so that every edge, especially ones skipping a level, passes through empty slots in intermediate rows and never crosses a node. Put a node directly below its main parent where possible.
   - `desc`: 1-2 sentences.
   - `ascii`: REQUIRED. A small ASCII-art example/diagram of the idea (mechanism, structure, before/after, data flow). ASCII and single-width symbols only inside the art (no Korean/CJK, they break alignment). Max ~60 chars wide, 4-9 lines. Wrap in R`...` (the engine defines `R`, String.raw-based) so backslashes survive; never use a backtick or `${` inside.
   - `tex`: OPTIONAL, only when a formula genuinely matters. Use KaTeX via String.raw`...` (the engine loads KaTeX itself). Annotate EVERY meaningful term with `\underbrace{term}_{\text{what it is}}` so the reader sees each term's meaning (labels in the user's language).
   - `why`: how this node feeds into the target specifically.
   - Edges `[from, to]` strictly from lower to higher level.
   - `rows`: 5 short row captions; `topic`: target name with context (used in the button prompts, which must stand alone when they fall back to a new chat).
   - `lang`: `"ko"` (default) or `"en"`; sets all UI strings (legend, buttons, button prompts). Use `"en"` when the user does not write Korean; write node text in the user's language.
3. Call `mcp__visualize__read_me` (modules: interactive) silently if not loaded yet this conversation, then `show_widget` with the template.
4. After the widget: 1-2 sentences at most; do not restate node contents.

## Behaviour (in the engine, do not reimplement)
- Click node: highlights its full prerequisite chain and its path to the target, blue selection ring, detail panel (title, full name, desc, ascii, tex, why).
- Understood toggle: large button (48px). Not understood = faint dashed node border; understood = dark solid border (no color change). Checking fires a pop + spark burst + node ripple.
- No progress counter, no "ready to study" list, no "direct prerequisites" line.
- Two buttons send a self-contained prompt into the CURRENT chat via `sendPrompt()`: explain this node, expand this node's prerequisites as a graph. Only where `sendPrompt` is missing do they fall back to opening a new chat (claude.ai/new?q=...).

## Template
```html
<div id="kg-root"></div>
<script src="https://cdn.jsdelivr.net/gh/sjmich2k/pub@v2/kg.js"></script>
<script>
KG.render({target:"TARGET_ID",topic:"TOPIC (context)",lang:"ko",rows:["기초","...","...","...","목표"],
nodes:[
{id:"a",label:"Label",full:"Full name if label is an acronym",sub:"subtitle",lv:0,col:0,desc:"...",
ascii:R`
  ascii art here
`,
tex:String.raw`\underbrace{a}_{\text{term meaning}}=\underbrace{b}_{\text{term meaning}}`,why:"..."}
],
edges:[["a","b"]]});
</script>
```
Omit `full` and `tex` keys on nodes that do not need them.

## Checks before sending
- Every edge id exists; edges go from lower to higher `lv`; exactly one target at the max level.
- No edge passes through a node in an intermediate row (check `col`s).
- Every node has `ascii` with no CJK characters inside and no backticks or `${`.
- Every node whose `label` is an acronym/initialism or abbreviation has `full` (its expanded name).
- Every `tex` annotates its terms with `\underbrace{...}_{\text{...}}`.
- `lang` matches the user's language.