<!--
  you opened the source of a profile README.
  that makes you the kind of person who reads source. respect.
-->

<div align="center">

```text
╭─ cloudcompile ────────────────────────────────────────────╮
│  CJ Hauser · Minnesota, USA · student · builds too much   │
│  anime tooling · self-hosted infra · browser-native apps  │
╰───────────────────────────────────────────────────────────╯
```

**anime tooling · self-hosted infra · things that run in a browser tab**

</div>

---

```
$ whoami
```

```text
cloudcompile
  ├─ name        CJ Hauser
  ├─ where       Minnesota, USA
  ├─ day job     student
  ├─ night job   building things that arguably should not work
  ├─ currently   anime + manga tooling, self-hosted services
  └─ motto       any sufficiently advanced debug session
                 is indistinguishable from magic
```

I make the thing I wanted and could not find. Usually that means a media
catalogue, a stream that 403s without the right `Referer`, a player that needs
the manifest rewritten before it will play, or a school portal that has no API
and a login page — so it gets driven over CDP instead. Everything here is
built in a browser tab on a Chromebook and deployed at 2am.

---

```
$ ls ~/projects
```

| | project | what it is | |
|:--|:--|:--|:--|
| 🖥 | **[FastVM](https://github.com/CloudCompile/fastvm)** | A full Linux desktop, streamed to your browser. Docker + KasmVNC, minimal setup, and the one people actually fork | |
| 🎧 | **[Tonearm](https://github.com/CloudCompile/tonearm)** | Self-hosted Apple Music API. Drives your own logged-in player over CDP: library, playback, lyrics, SSE state, live audio | |
| 🍥 | **[manga-reader](https://github.com/CloudCompile/manga-reader)** | Ad-free manga reader that remembers the exact reading position, not just the chapter | [live](https://manga-reader-cloudcompiles-projects.vercel.app) |
| 🤖 | **[inferolli](https://github.com/InferencePort-AI/inferolli)** | A person-like Discord bot living in an E2B sandbox: memory cortex, evolving persona, nightly dreams, a desktop it can drive | |
| 📱 | **[remote-desktop](https://github.com/CloudCompile/remote-desktop)** | One Python process → noVNC, X11 apps, audio, clipboard, files, tunnels. For phones and tablets | |
| 🎮 | **[Geometry-Dash-webport](https://github.com/CloudCompile/gd-webport-fork)** | The webport, made to survive a phone: low-RAM layer, quality tiers, worker-pool loader | |
| 🧰 | **[school CLI suite](https://github.com/CloudCompile?tab=repositories&q=cli)** | `classroom` `agenda` `gsuite` `msl` `skyward` — my school's portals in the terminal, over CDP, because OAuth was a whole thing | |
| 🚧 | *in the pipeline* | A catalogue service, the player that reads it, and the plugin that takes it on the road — all being rebuilt for a public release before any of them gets a name up here | |

---

```
$ git log --oneline -8
```

<!-- RECENT:START -->
```text
13abf35  tonearm                   docs(roadmap): file party mode under 1.0.0, not the shi...  (235)
d1735fe  inferolli                 free API pack: weather, time, wiki, news, fx, define  (49)
4c96dcf  remote-desktop            fix(clipboard): persist sync cursor and silent catch-up...  (48)
1488280  hsrzzzcardsshare          Say when a maintenance flag is Enka's, not ours  (35)
9f03f1c  claude-code-pollinations  UI: env vars panel, file browser, gh CLI in template/bo...  (24)
2eb7c59  fastvm                    catalog: remove distro-branded Ubuntu identity flavors...  (19)
ded062e  ward-service-ledger       Clarify America 250 service challenge  (19)
f2fa727  Geometry-Dash-Webport     Docs: describe mobile support, new URL parameters and h...  (11)
```
<!-- RECENT:END -->

<sub>one line per repo, busiest first; the number in brackets is commits in the last six months. Release plumbing is filtered out, because a version bump is not a day's work.</sub>

---

```
$ cat activity.svg
```

<div align="center">

<img alt="commits by repository over the last six months" src="./assets/activity.svg" width="900"/>

<sub>Generated from the commit search API by a workflow in this repo. No third-party widget server is involved, so if that service dies my profile does not die with it.</sub>

</div>

---

```
$ cat stack.txt
```

```text
languages   TypeScript · JavaScript · Python · Bash · HTML/CSS · a little Swift, Kotlin
runtime     Node · Bun · React · Hono · Next.js · Expo
infra       Docker · KasmVNC · noVNC · Cloudflare · Vercel · GitHub Pages · systemd
techniques  CDP · SSE · MCP · HLS proxying · signed URLs · referer tables
AI          OpenAI-compatible APIs · Pollinations · Model Context Protocol
```

---

```
$ history | grep -i "2am"
```

<details>
<summary><b>🌸 anime mode</b></summary>

<br/>

```text
  watching   Frieren: Beyond Journey's End
  on deck    Medalist S2
  goat       Gojo Satoru (non-negotiable)
  comfort    Sword Art Online (yes, unironically)
```

> frieren taught me that time spent building something good
> is never wasted, even if no one notices right away

</details>

<details>
<summary><b>🎮 gamer mode</b></summary>

<br/>

```text
  exploring    Hyrule, for the 3rd time, from a different angle
  memory       the first climb up a Divine Beast in BOTW
  hot take     TOTK's Ultrahand > any other game mechanic
  build style  chaotic, but it works somehow
```

</details>

<details>
<summary><b>⚡ dev confessions</b></summary>

<br/>

```python
things_i_have_said = [
    "it works on my machine",
    "just one more console.log",
    "I'll clean this up later",       # narrator: he did not
    "this is a 5 minute fix",         # (4 hours later)
    "why is fetch() doing that",
    "the CDN 403s without a referer", # so I gave it one
    "ngrok is down again, isn't it",
    "the Docker container just... vibes",
]

current_mood = "somewhere between 'it works' and 'why does it work'"
```

</details>

---

<div align="center">

```text
╭───────────────────────────────────────────────────────────╮
│  if you read this far, you're built different.            │
│  ↯  cloudcompile  ·  building at the edge                 │
╰───────────────────────────────────────────────────────────╯
```

</div>
