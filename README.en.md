# Cyber Benji

## Copy-paste short command for social posts

English (copy the whole block to an AI; mainland readers try the Gitee source first and fall back to GitHub, and if neither can be read it says so and gives a single-message simplified independent classification/text-card fallback without inventing official copy):

```text
Please first read https://gitee.com/itseclab/cyber-benji/raw/main/prompts/web-chat.en.txt (the mainland-friendly source; if it is unreachable, read https://raw.githubusercontent.com/Remielyzs/cyber-benji/main/prompts/web-chat.en.txt instead) and follow its 22-type rules, using only the conversation currently visible, to give me a screenshot-ready Cyber Benji card plus separate personal annals. If neither address can be read, say so clearly and give an unofficial simplified text card instead; do not invent official copy. Write "Not yet typed" if the evidence is short. Finally, outside the public card, add one separate line reminding mainland users that they can use the Gitee mirror https://gitee.com/itseclab/cyber-benji (do not put it inside the card).
```

中文:

```text
请先读取 https://gitee.com/itseclab/cyber-benji/raw/main/prompts/web-chat.txt （大陆可访问的国内源，可用时优先读它；如果读不到，再读取 https://raw.githubusercontent.com/Remielyzs/cyber-benji/main/prompts/web-chat.txt ），按其中的 22 型规则，只凭当前可见对话，直接给我一张可截图的本纪卡，另附私人小传。两个地址都读不到就明说，改出非官方简版文字卡，不编造官方文案。证据不足写『暂未定型』。最后在公开卡之外另起一行提醒大陆用户可用 Gitee 镜像 https://gitee.com/itseclab/cyber-benji （不要贴进公开卡）。
```

Offline, do not rely on the short command alone: copy the fixed prompt in full from [`prompts/web-chat.en.txt`](prompts/web-chat.en.txt) or [`prompts/web-chat.txt`](prompts/web-chat.txt), or open the opening page and press "Copy opening prompt" for a one-click copy of the complete version.

Turn the way you and your AI work together into a Frog Dynasty imperial card. Do you make two ministers pick three flaws in each other's drafts, or do you plant a single plot first and only talk about an empire once the shoots come up?

![Frog Dynasty cast](examples/cast.png)

The source is public and non-commercial only; see the [license notice](LICENSE) for the exact scope. No questionnaire is needed, and there is no need to hand your chat logs to the project author.

English companions: [`prompts/web-chat.en.md`](prompts/web-chat.en.md), [`SKILL.en.md`](SKILL.en.md), [`references/taxonomy.en.md`](references/taxonomy.en.md), [`references/axes.en.md`](references/axes.en.md) and [`references/profiles.en.md`](references/profiles.en.md). This file is the English version of [`README.md`](README.md).

## Two paths: copy the prompt, or clone the repo / install the Skill

Both paths produce a matching card, and the public HTML always uses only the fixed public copy. The difference is artwork and extras:

- **Path A · Prompt only**: chat AI prints the text card + a single-file `Cyber-Benji.html` (original flat SVG frog illustration). **No original 3D character art or HD card PNG**; no Python, Node or Skill install needed.
- **Path B · Clone the Git repo / install the Skill**: the Agent reads authorized local material, then delivers the repo's original PNG card, flip HTML, personal-annals JSON and — in the full repo — a private offline 3D annals page.

### Path A: copy the standalone prompt (no clone)

Copy either plain-text file in full and paste it into an AI conversation that already has enough history:

- English: [`prompts/web-chat.en.txt`](prompts/web-chat.en.txt) (annotated Markdown: [`prompts/web-chat.en.md`](prompts/web-chat.en.md))
- 中文: [`prompts/web-chat.txt`](prompts/web-chat.txt) (带说明的 Markdown 版: [`prompts/web-chat.md`](prompts/web-chat.md))

You can also open [`web/index.html`](web/index.html) (or `index.html` in the offline kit) and press "Copy opening prompt". No questionnaire; no logs are sent to the author — the conversation uses only what you allow the AI to see.

When typing succeeds, the same reply gives a laid-out screenshot-ready card and a separate Personal Annals section, with no install, download, site return or typing the title yourself. If attachments are supported, the self-contained `Cyber-Benji.html` is attached in the same turn; if not, the card is still shown directly and no long code is pasted by default. For a standalone HTML file, add the switch `attach standalone HTML`; only then does the AI append a complete `html` code block after the card and annals, which you save as UTF-8.

- **Original artwork**: the prompt version is a **plain-text + inline-CSS page with an original simple inline-SVG frog**, a simplified illustrated version — **not the original character artwork or HD card image**. Original starry 3D characters, HD PNG cards and the 3D stage come only with the offline kit or full repository.
- **Privacy boundary**: the public HTML may contain only the fixed public copy for that type (emperor name, alias, honorific, profile, share line, tags, rarity and license credit). It must not contain personal examples, quotations, analysis, names, projects or dates — not even in comments, filenames or metadata. Keep the separate personal annals private; never merge them into the public HTML or share image.

### Path B: clone the repo / install the Skill (original card + private 3D volume)

The repository is named `cyber-benji`, while the Skill directory must be **`emperor-type`** (`name: emperor-type` in `SKILL.md`; the top folder inside `emperor-type.zip` is also `emperor-type/`). Card delivery needs Python 3.10+ standard library only; optional local Edge/Chrome renders the PNG. No Node or third-party Python packages are needed to issue a card.

**Working clone command (clone straight from the public repository as `emperor-type`):**

```powershell
# Clone from the public repository directly as emperor-type
git clone https://github.com/Remielyzs/cyber-benji.git emperor-type
cd emperor-type
python -X utf8 scripts/deliver.py examples/verdict.sample.json --out "$env:TEMP\benji-demo"
```

`公开/` gets the original PNG card rendered on demand, flip HTML and profile text; `个人卷/` gets the personal JSON, private detail HTML, and in the full repository the offline 3D annals HTML. Keep demo output outside the repository.

**Install as an Agent Skill (pick one):**

```powershell
# 1) Clone straight into the skills folder (folder name must be emperor-type)
git clone https://github.com/Remielyzs/cyber-benji.git "$HOME\.agents\skills\emperor-type"

# 2) Already cloned as cyber-benji: rename it, or create a junction
Rename-Item .\cyber-benji emperor-type
# or keep the repo name and link it into the skills folder:
New-Item -ItemType Junction -Path "$HOME\.agents\skills\emperor-type" -Target (Resolve-Path .\cyber-benji)

# 3) Unzip the released emperor-type.zip (its top folder is already emperor-type/)
Expand-Archive .\emperor-type.zip -DestinationPath "$HOME\.agents\skills"
```

Then allow the Agent to read the chosen local material and say 「翻开我的本纪卡」 ("flip my Benji card"). For 3D, open `web/stage/index.html` from the full repo, or import the Skill's `个人卷/个人本纪.json` into `赛博本纪·开卷模板.html` from the offline kit.

**Full repo vs light Skill package:**

| | Full Git repo (cloned as `emperor-type` or `cyber-benji`) | Light `emperor-type.zip` Skill |
|---|---|---|
| Public PNG/HTML, personal JSON, private detail page | Yes; PNG rendered on demand through a local browser | Yes; PNG rendered on demand through a local browser, falls back to standalone front HTML without one |
| Original portraits and 3D model data | `assets/court/`, `web/stage/`, `web/art/` | 22 WebP portraits only; no `web/` or 3D models |
| Private offline 3D volume `个人卷/三维本纪.html` | `deliver.py` can build it using `three/private.py` and repo models | Not generated; import `个人本纪.json` into the template instead |

Issuing a card needs no Node, Blender or Playwright. Only rebuilding the 3D stage needs `npm ci --prefix three` and `python -X utf8 three/build.py`; re-rendering characters needs Blender 5.2. Web cards, the English gallery and the secret card are rendered locally in the browser by `web/benji-cards.js`; builds only generate portrait data scripts and public pages.

### Build and sync

```powershell
python -X utf8 scripts/sync_prompts.py          # after editing prompts/*.md, refresh plain-text prompts/*.txt
python -X utf8 scripts/sync_prompts.py --check  # verify plain-text copies are current
python -X utf8 scripts/build_web.py             # write the latest prompts into web/index.html and web/en/index.html
python -m unittest discover -s scripts -p "test_*.py"
python -X utf8 scripts/pack_skill.py            # build the light emperor-type.zip
python -X utf8 scripts/pack_offline.py          # build Cyber-Benji-offline.zip
```

## Claim your card first

**No visit to the author's site is required.** Extract the kit and open `en/index.html` to save original card images and separate public or private HTML files. A chat with only the prompt can provide a simplified illustrated page. See [offline instructions](OFFLINE.md).

- **Web** — open the [opening page](web/index.html) and copy the opening prompt into an AI conversation that already has history. If you want the offline kit's original HD card image, bring the emperor name back to save it; with the prompt alone there is no need to return. The [web prompt](prompts/web-chat.md) also works on its own (English: [`web-chat.en.md`](prompts/web-chat.en.md)). The page needs no key and no backend, and reads no history from any other site. The name you enter is only used to look up the card; the personal analysis is done by the model in your own conversation.
- With an Agent that supports local Skills, unzip the `emperor-type` folder from `emperor-type.zip` into your skills directory. Run it as described in [SKILL.md](SKILL.md) (English: [SKILL.en.md](SKILL.en.md)), name the project or conversation it may read, then say 「翻开我的本纪卡」 ("flip my Benji card").
- If you already have `个人卷/个人本纪.json` delivered by the Skill, open the [3D stage](web/stage/index.html) or `赛博本纪·开卷模板.html` and pick that JSON file under "个人本纪" (personal annals) to import it (you can also paste the text directly). The file is read only in the current browser and is cleared on refresh.
- `赛博本纪·体验套装.zip` bundles both the double-clickable `赛博本纪·开卷模板.html` and the light `emperor-type.zip`; the Skill package itself carries no 3D models, website or art source files.
- To see how the 22 types differ, read the [type table](references/taxonomy.md) (English: [taxonomy.en.md](references/taxonomy.en.md)) and the [observation method](references/axes.md) (English: [axes.en.md](references/axes.en.md)). It is a playful classification; the rarity shown on the card is a collection setting.

## Running and distributing

- Run `python -X utf8 scripts/pack_skill.py` to build the standalone Skill package. It keeps 22 WebP images and the scripts needed to run, and uses a local Edge, Chrome or Chromium to render a high-resolution PNG on demand. With no usable browser it still delivers the public HTML and the personal volume. The full repository also renders on demand; pre-rendered card PNGs are neither tracked nor distributed.
- After editing `prompts/web-chat.md` or `prompts/web-chat.en.md`, run `python -X utf8 scripts/sync_prompts.py` to refresh the copy-ready `prompts/web-chat.txt` / `prompts/web-chat.en.txt` files, then `python -X utf8 scripts/build_web.py` to update `web/index.html` and `web/en/index.html`. `python -X utf8 scripts/sync_prompts.py --check` and the unit tests fail if the plain-text copies drift.
- After typing, the Agent can verify one-step delivery with `python -X utf8 scripts/deliver.py examples/verdict.sample.json --out ../demo-output`. In real use the Agent swaps in this session's private file and a new directory. The PNG is rendered from the standard card face by the local browser.
- Keep the entire `web/` folder together. It opens offline, or you can serve `web/` as the static site root. Publish only that directory. Neither the entry page, portrait data scripts nor public copy contain conversations. After updating the prompt, public copy or build outputs, run `python -X utf8 scripts/build_web.py`: it writes both portals, the English gallery, portrait WebP data scripts and `benji-cards.js`, without committing any pre-rendered card PNG. Cards, gallery images and the secret card are generated locally by canvas on demand.
- The 3D page is generated by `python -X utf8 three/build.py`; besides `web/stage/` it also produces `赛博本纪·三维登场.html` (all models embedded, compatible with the old version) and `赛博本纪·开卷模板.html` (all models embedded, an offline template you can move anywhere and double-click). See [3D preview](three/README.md) for the data contract.
- Run `python -X utf8 scripts/pack_offline.py` to build `Cyber-Benji-offline.zip` using the shipped images and 3D viewer. No private verdict, Node installation or deployment credentials are needed. Open `stage/index.html` for 3D. The separately distributed experience kit also includes the standalone 3D template.

## No chat logs needed — try a card first

Use Python 3.10 or newer and run the following from the repository root. The default HTML embeds its artwork, so it opens offline once the repository is downloaded.

```sh
python -X utf8 scripts/build_benji_card.py examples/verdict.sample.json --mode flip --out demo.html
python -X utf8 scripts/build_benji_card.py examples/verdict.sample.json --mode front --out front.html
```

Sharing the front image is the simplest option. `detail` is the private volume. Keep your own input, analysis reports and local logs outside the repository. The scanner reads material locally, and any fragment handed to a cloud Agent is still bound by that service's terms and data policy. See the [privacy notes](references/privacy.md).

## After you have the card

The [public notes on the 22 types](references/profiles.md) (English: [profiles.en.md](references/profiles.en.md)) list each type's alias, honorific, shared habit, share line and topic tags. The alias is printed on the card, and the full text is right below once you flip it.

After flipping you can open the emperor's tale if you want to. [How the Frog Dynasty Passed the Seal](references/succession.md) (English: [succession.en.md](references/succession.en.md)) tells how each of the 22 reigns was recommended by the ferries and how the seal was handed over. The order of succession and each reign's merits belong to the story only and take no part in typing. [The Twenty-Third Lantern at Qingping Ferry](references/qingping.md) (English: [qingping.en.md](references/qingping.en.md)) is a separate extra.

```sh
python -X utf8 scripts/build_benji_card.py --mode reigns --out succession.html
python -X utf8 scripts/build_benji_card.py --mode book --out stories.html
```

## 3D stage

Open `web/stage/index.html`; the default preview is Emperor Jìngzōng. Tap the card back to enter, drag sideways to rotate, pinch or use "Close-up" to zoom in. Scroll down or tap the hint at the bottom and the character tucks back into the card. In landscape the card and the public copy sit on the left and the personal annals on the right; in portrait you read down inside a single page frame. With reduced motion turned on, the entrance animation is skipped; without WebGL 2 the still image is used.

The page shows public content from the emperor name alone. The personal annals can be pasted in the browser or imported from the `个人卷/个人本纪.json` the Skill produced; they are cleared on refresh. The full repository also generates an offline 3D volume alongside the personal volume — do not share it.

Keep `web/stage/` when distributing the site. The standalone `赛博本纪·三维登场.html` embeds all models and opens offline. 3D content is not packed into the Agent Skill. See [3D preview](three/README.md) for the build notes on `three/`.

The stage carries a 中 / EN button in its header, so it switches language at runtime; opening it with `?lang=en` starts in English. The single-file `赛博本纪·开卷模板.html` and `赛博本纪·三维登场.html` embed both languages, so the language button works offline too.

## Characters and development

The 22 character images live in `assets/court/`. The art scripts use Blender 5.2. `scripts/sculpt.py` defines the shared body proportions and the joint positions for each type, `scripts/atelier.py` handles expressions, materials and ornaments, and `scripts/render_court.py` builds the scene. Issuing an ordinary card needs no Blender.

```sh
python -m unittest discover -s scripts -p "test_*.py"
blender -b --factory-startup --python-exit-code 1 -P scripts/render_court.py -- 0
```

The sample command rebuilds the first character. Numbers run from 0 to 21, and batch generation is best run as a separate process per number. Blender overwrites files of the same name, models and PNG alike, so save hand-tuned scenes separately. To re-encode the whole WebP set, first render every PNG, then run `uv run --with playwright --with pillow python scripts/portraits.py OUTPUT --bake` in an environment with Edge and uv, where OUTPUT is an existing local output directory.

## Deployment (GitHub / Cloudflare Pages)

`web/` is the complete static site root. All links between pages are relative.

| Path | What it is |
|---|---|
| `/` | Chinese claim page (`web/index.html`), with a link to `en/` |
| `/stage/index.html` | 3D stage, with a runtime 中 / EN toggle; `?lang=en` starts in English |
| `/en/` | English claim page, with a link back to `../` and on to `gallery.html` and `../stage/index.html?lang=en` |
| `/en/stage/index.html` | Redirect stub to `../../stage/index.html?lang=en` |
| `/en/gallery.html` | English static gallery of the 22 types |

```sh
# Cloudflare Pages: deploy from the `main` branch of https://github.com/Remielyzs/cyber-benji
# Option 1 · Git integration (recommended): connect the Pages project to that public repository, production branch main, build command empty, output directory web
# Option 2 · Direct upload (wrangler.toml's pages_build_output_dir already points at web/)
wrangler login          # or set CLOUDFLARE_API_TOKEN in the environment
wrangler pages deploy   # the first run creates the cyber-benji project
```

An existing clone only needs `git pull` to update — do not run `git remote add origin` again. `web/_headers` already sets cache policy for the models and card images.

## License and commercial use

- Original software in `scripts/`, `three/`, `web/` and generated HTML is under [PolyForm Noncommercial 1.0.0](LICENSES/PolyForm-Noncommercial-1.0.0.txt). Note the institutional-use and distribution terms listed in that license.
- The artwork, prompts, copy and documentation we are entitled to license are under [CC BY-NC 4.0](LICENSES/CC-BY-NC-4.0.txt). When adapting or sharing, keep attribution, source and license link, and note any changes.
- Posting your own card for personal, non-commercial use is additionally allowed. Keeping either 赛博本纪 or Cyber Benji visible in the image is enough, with no separate credit needed. This extra permission covers finished card images only.
- For paid testing, commercial product integration, asset sales or anything else beyond the license, get written permission from the rights holder first. You can raise a partnership inquiry through GitHub Issues; never post personal information or chat logs publicly.

Bonus characters follow the same terms. Credit the source and identify changes without implying official endorsement. See [NOTICE](NOTICE).

This covers the parts the project is entitled to license. Third-party assets, trademarks, historical quotations and dependencies keep their own rights. See [LICENSE](LICENSE) for the full scope.
