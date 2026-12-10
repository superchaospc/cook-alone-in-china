# Cook Alone in China

![Cook Alone in China series badge](assets/series-badge.png)

## 中文

把一个人在家做饭的实拍做成英文短视频日记。画面里煎着蛋，旁白可以只说一句喜欢蛋边焦一点，然后留几秒给锅铲声。这套 Codex / Claude Code 技能保留了同名系列的画面、配音、封面和交付习惯。

| 项目 | 默认交付 |
| --- | --- |
| 成片 | 原速剪辑，1440×1080，4:3，30 fps；原片超过 3:00 时剪至 2:58 整，其余按自然时长，可加开场预览，指定总时长含预览 |
| Sherry 版 | 选择 Sherry 时两人一起做饭，Sherry 用自己的音色以 `Today, Wayne didn't cook alone.` 开场，结尾平静地说 `I cook.`，停 0.5 秒，再说 `Wayne does the dishes.`。 |
| 片头画面 | 默认不另加菜名标题，保留蓝标和口播字幕。 |
| Wayne 开场 | 片长允许时用 **“Today, Wayne still cooks alone.”**。节奏紧可从片尾复制一个或多个精彩镜头放到最前面，保留完整结尾 |
| 声音 | 英文第一人称、轻柔器乐和锅声。独立放置的旁白逐段生成，按实际录音排字幕 |
| 包装 | 蓝色直角台标、大号英文字幕；选本集真实动作截图，参考截图加工绘制，再用同一母图排出 720×960 和 720×1280 封面 |
| 文件 | 交付目录与成片文件统一命名 `<菜名><YYYYMMDD>` / `<菜名><YYYYMMDD>.mp4`（如 `蛋炒饭20261209/蛋炒饭20261209.mp4`）；一集五件：成片、原片、两张封面、含英文标题、正文及四个标签的 TXT |

**使用示例**　“用 Cook Alone in China 做这条在家煮面的素材。留一点安静，封面用面条挑起来的那一帧。” 单项修改也可以，例如“只给我两张封面”。每集自己选剪点、字幕和封面帧。

**安装**　按下方命令将同一份仓库链接到本机 Codex 和 Claude Code 的技能目录。两台机器分别安装；已有仓库用 `git fetch --tags` 后切到需要的版本。已打开的客户端可新开会话加载技能。Python 3.9+、FFmpeg（含 libass 和 libx264）、FFprobe 与 Pillow 用于制作工具。音色 ID 和 ElevenLabs 密钥由使用者在本地配置；公开包内不含账户权限、片源和生成的声音。

## English

Make a quiet English diary from footage of one person cooking at home in China. Time the narration to what the cook notices: a crisp edge, a clump of rice finally breaking apart, a plate just big enough for lunch. Leave room for the kitchen to be heard.

| Part | What the skill produces |
| --- | --- |
| Picture | A real-time 4:3 edit at 1440×1080, 30 fps. For sources over 3:00, select shots for an exact 2:58 cut. For sources up to 3:00, keep the natural runtime plus any necessary preview. Include the preview within any fixed target |
| Sherry episodes | Sherry and Wayne cook together. Sherry opens with “Today, Wayne didn't cook alone.” In the same deadpan voice, she closes with two lines. She says “I cook.” After a 0.5-second pause, she says “Wayne does the dishes.” |
| Opening picture | Keep the blue badge and spoken captions. Only add a dish title on request. |
| Wayne opening | Use **“Today, Wayne still cooks alone.”** when time permits. For a tight start, copy one or more highlights from the ending to the front. Preserve the full ending |
| Sound | Conversational first-person English, kitchen ambience and a restrained instrumental score. Each independently placed performance gets its own recording |
| Identity | Square-corner blue badge, readable English captions and two covers typeset from one illustration painted from an actual frame of the episode, at 720×960 and 720×1280 |
| Delivery | One episode folder named `<DishName><YYYYMMDD>` containing `<DishName><YYYYMMDD>.mp4` (e.g. `蛋炒饭20261209/蛋炒饭20261209.mp4`), source, two posters and an English publishing text file |

**Example**　“Use Cook Alone in China on this home noodle video. Leave a few quiet moments and use the noodle lift for both covers.” For a revision, ask for just the piece you want to change. The skill includes instructions and finishing tools; selecting footage, writing the diary and approving the mix are editorial steps.

### 安装 / Install

```sh
mkdir -p "$HOME/Projects" "$HOME/.agents/skills" "$HOME/.codex/skills" "$HOME/.claude/skills"
git clone --branch v1.0.13 https://github.com/superchaospc/cook-alone-in-china.git "$HOME/Projects/cook-alone-in-china"
ln -s "$HOME/Projects/cook-alone-in-china" "$HOME/.agents/skills/cook-alone-in-china"
ln -s "$HOME/Projects/cook-alone-in-china" "$HOME/.codex/skills/cook-alone-in-china"
ln -s "$HOME/Projects/cook-alone-in-china" "$HOME/.claude/skills/cook-alone-in-china"
```

Run these commands on each machine for a fresh install. Start a fresh agent session to pick up the skill. The helpers use Python 3.9+, FFmpeg with libass and libx264, FFprobe, and Pillow for cover typography. ElevenLabs credentials and a voice you have permission to use are configured privately. Video rendering and cover typography run locally. Use an image editor for the illustrated cover master; voice and music generation are separate paid services when used.

### 使用入口 / Working files

- [SKILL.md](SKILL.md) — 制作入口 / agent instructions
- [Finishing](references/finishing.md) — 剪点、字幕、渲染、封面 / edit ranges, caption format, rendering and covers
- [Audio](references/audio.md) — 配音、音乐、缓存和逐段验收 / voice, music, cache and speech-boundary checks
- [Anton font license](assets/Anton-OFL.txt) — 封面主字体 / bundled display typeface
