# 🕹️ Alobase Arcade · Tiệm game Alobase

Four bilingual browser games from Hà Nội. No install, no ads, no tracking. The ogre has been asked to behave.

*Bốn game song ngữ Việt – Anh, chơi ngay trên trình duyệt. Chằn Tinh đã được nhắc nhở.*

![Viet Nam Fighter 2027](img/viet-nam-fighter.webp)

| Game | What it is | Là gì |
|---|---|---|
| 🥋 **[Viet Nam Fighter 2027](viet-nam-fighter/)**<br>[▶ Play · Chơi](https://claude.ai/artifact/8BMD63kP5UdN9akBCezuEs) | 2D fighter with 8 heroes of Vietnamese legend, 5 stages, local 2-player and a 7-gate roguelite mode with 12 treasures | Đối kháng 2D: 8 nhân vật truyền thuyết, 5 sân, 2 người chơi, chế độ Vượt Ải |
| 🏎️ **[Tuệ's Math Race](tue-dua-xe-toan/)**<br>[▶ Play · Chơi](https://claude.ai/artifact/Cr2iDJKx7zXqs2a3FMMqbB) | Drive through the right answer | Lái xe vào làn có đáp án đúng |
| 🚀 **[Tuệ Flies to Space](tue-bay-vao-vu-tru/)**<br>[▶ Play · Chơi](https://claude.ai/artifact/CPFozn32CD4wPSbWNbUKEf) | Tour all 8 planets, dodge asteroids, learn facts | Bay qua 8 hành tinh, học thiên văn |
| 🐪 **[Tít Mít's Word Quest](tit-mit-tieng-anh/)**<br>[▶ Play · Chơi](https://claude.ai/artifact/6asPbw3wyM2M11XyZWcadu) | 547 English words across 6 worlds, 3 levels | 547 từ tiếng Anh, 6 thế giới, 3 mức |

Every game has an **English / Tiếng Việt** switch. It follows your browser on the first visit, remembers your choice, and accepts `?lang=en` or `?lang=vi`.

## Play · Chơi

Click ▶ above to play online. To run it yourself, from this folder:

```sh
python3 -m http.server 8000      # then open http://localhost:8000
```

The three small games also open by double-clicking their `index.html`.

## Under the hood

- Plain HTML, Canvas 2D and Web Audio. Zero runtime dependencies.
- *Viet Nam Fighter* runs a deterministic simulation at 60 ticks per second, separate from rendering, so thousands of matches can be played headless to balance the roster. With the CPU playing both sides, each fighter wins 44–55% of matches overall.
- Its fighters are rendered to pixel art by a custom Python pipeline (body mesh, keyframes and IK, cloth simulation, palette rasteriser) in `viet-nam-fighter/source/pipeline`.
- Vietnamese is the source language. `src/i18n.js` swaps in English for the DOM, the canvas and the speech voices.

```sh
python3 tools/build.py                                  # small games + menu
cd viet-nam-fighter/source && python3 build.py split    # the fighter (needs fonttools, brotli, pillow)
node viet-nam-fighter/source/tests/sim-test.js          # 233 combat and balance checks
```

## Safety

No accounts, no servers, no analytics, no third-party requests. See [SECURITY.md](SECURITY.md).

## Credits

Concept and direction: **Nguyễn Minh Cường**, [Alobase](https://alobase.vn), Hà Nội. Built with Claude.
Body mesh: MakeHuman (CC0). Fonts: Baloo 2, Bungee, Be Vietnam Pro (SIL OFL). Stage backdrops, treasure icons and three effect sprites were generated with Canva AI. Music and sound are synthesised in code.

© 2026 Alobase. The code is here to read and learn from; please ask before reusing it. Third-party parts keep their own licences.
