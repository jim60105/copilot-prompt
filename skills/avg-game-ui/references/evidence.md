# Evidence and how far it reaches

Read this before citing research, defending a recommendation, or resolving a disagreement about taste.

## Contents
- Strength labels
- What the studies support
- Popular claims to correct
- Gaps
- Sources

## Strength labels

Attach one when a number or claim will steer a decision.

| Label | Meaning | How to phrase it |
|---|---|---|
| **Standard** | Published guideline (XAG, WCAG, GAG, W3C) | "XAG 101 requires..." |
| **Study** | Controlled or observational research | Name the sample and the task |
| **Practice** | Shipped games, developer talks, engine defaults, player surveys | "Common in commercial VNs..." |
| **Start value** | A number to begin tuning from | "Start at 30 cps, then test" |

## What the studies support

**Stable layout.** An NTNU eye-tracking comparison (100 Hz wearable tracker; paper, laptop, tablet) found university readers in 2024 fixated for less time than the 2019 cohort (301 vs 348 ms overall) and made larger saccades. Recall of the gist held while recall of details fell. Text still took about 75% of fixation time. Design consequence: assume players scan. Keep the text box, name and controls in fixed positions, keep lines short, and put facts the plot depends on somewhere recoverable (log, notes).

**Proximity and signalling.** Split-attention and multimedia-learning research favors placing related items together, removing decoration that competes with the task, highlighting what matters, and letting learners control pacing. Design consequence: name beside the first line, choices near the prompting line, speaker highlight, click-paced text. The studies are about instruction, so treat transfer to games as a strong analogy.

**Voice in a foreign language.** Subtitle eye-tracking (Lan and Kruger 2026) found more fixations, more re-reading and longer dwell when players read subtitles over foreign-language audio, which is the usual case for Japanese-voiced AVGs played in Chinese or English. The paper also cites earlier work in which raising subtitles from 12 to 28 characters per second increased skipped words. Design consequence: never advance on voice end alone. A second study (n = 64) found players lean harder on subtitles when there is no voice and look at decision-relevant keywords.

**Simple controls.** A Taiwanese experiment that kept one story and varied the mechanics found the simpler version scored higher on most narrative and immersion measures, with a significant difference in perceived control.

**Diegetic UI.** One controlled study (n = 18, counterbalanced, isometric action game):

| Measure | Conventional HUD | Diegetic |
|---|---|---|
| Screen area in combat | 7.6%, later 5.2% | 0.1%, later 1.3% |
| Strongly disagreed that the screen was cluttered | 11.1% | 50.0% |
| Would buy (forced choice, 16.7% no difference) | 50.0% (9) | 33.3% (6) |

Diegetic UI cleaned the screen and still lost on clarity. The sample is small and the game was fast, so use it as a warning about missed information, not as proof that players reject diegetic UI. A mapping of 94 papers found no settled method for designing diegetic UI that stays usable.

**Dyslexia and type.** Rello and Baeza-Yates (48 participants with dyslexia, 12 fonts) found italics slowed reading (20.11 vs 17.40 s, +15.6%) and serif faces lengthened fixations slightly. OpenDyslexic upright did well on fixation count, but its italic was slow and it was not the overall best on speed plus preference. Helvetica, Courier, Arial, Verdana and CMU were the safest. Design consequence: offer a choice, avoid italics for long text, and do not promise that one font fixes dyslexia.

**Hygiene before delight.** Classifying the 47 PLAY heuristics with two-factor theory puts consistent controls, remappable input, unobtrusive status and learnability among the factors whose absence causes dissatisfaction. Emotional connection and lasting feedback are motivators. Fix hygiene first.

**Phone grip.** Hoober observed 1,333 people, 780 of them touching the screen: 49% one-handed (67% right thumb, 33% left), 36% cradled, 15% two-handed. People switch grips, and landscape play is mostly two-thumbed, so check the grip for your own orientation.

## Popular claims to correct

| Claim | Correction |
|---|---|
| Short labels grow *by* 200–300% in translation | The IBM figures quoted by W3C are the resulting length as a share of the English: up to 10 characters becomes 200–300%, over 70 becomes 130%. Budget 2–3× the source width, not 3–4×. |
| Most players in the diegetic study preferred the HUD | Exactly half (9 of 18). |
| A diegetic UI is more immersive | Not established. Decide per element. |
| OpenDyslexic is the accessible font | One useful option among several. |
| Trap focus with `inert` plus `aria-hidden` plus a script | On the web, `<dialog>` with `showModal()` already does this. Hand-built layers are for engines without it. |
| Dark mode is always easier on the eyes | Ambient light matters, long sessions tire eyes in either polarity, and pure white on pure black can halate. Offer control. |
| Phone thumb reach falls 23% per extra 0.5 inch | Second-hand column estimate. Do not cite as measurement. |
| Five testers find 80% of problems | A model for one user group and one set of tasks. Run small rounds repeatedly, and recruit disabled players separately. |

## Gaps

Eye-tracking on commercial visual novels is scarce. Most evidence comes from textbooks, subtitles and other genres. No study cited here fixes the ideal text-box height, choice count or typewriter speed. Settle those by playtest.

## Sources

Standards
- XAG 101 text: https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/101 (same path: 102 contrast, 104 subtitles, 107 input, 112 navigation, 113 focus, 115 errors, 116 time limits, 117 motion, 118 photosensitivity). Microsoft now maintains these at https://docs.xbox.com/build/game-principles/accessibility/xbox-accessibility-guidelines. Check there before quoting a number to a client.
- Game Accessibility Guidelines, subtitles: https://gameaccessibilityguidelines.com/if-any-subtitles-captions-are-used-present-them-in-a-clear-easy-to-read-way/
- W3C text size in translation: https://www.w3.org/International/articles/article-text-size
- W3C Chinese layout (clreq): https://www.w3.org/TR/clreq/ and Japanese layout (jlreq): https://www.w3.org/TR/jlreq/

Research
- Camingue et al., What Is a Visual Novel? CHI PLAY 2021
- Jennett et al. 2008, immersion: https://www-users.york.ac.uk/paul.cairns/pubs/JennettIJHCS08.pdf
- NTNU cohort eye tracking: https://www.epc.ntnu.edu.tw/File/Archive/01-17-33-C2-90-44-6B-A2-59-C4-DA-D4-4C-CB-6A-BB.pdf
- Lan and Kruger, Applied Psycholinguistics: https://www.cambridge.org/core/journals/applied-psycholinguistics/article/impact-of-task-demand-on-subtitle-reading-in-video-games-an-eyetracking-study/E17AAA747C2D7087F75C9BEAB2B40C51
- Subtitle eye tracking, n = 64: https://www.mdpi.com/1995-8692/18/5/44
- Diegetic HUD experiment: https://uu.diva-portal.org/smash/get/diva2:2106988/FULLTEXT01.pdf
- Diegetic mapping study: https://sol.sbc.org.br/index.php/sbgames/article/download/45403/45164/
- Rello and Baeza-Yates 2016: https://www.superarladislexia.org/pdf/2016-Luz%20Rello-Fonts-taccess.pdf
- PLAY heuristics and two-factor theory: https://scispace.com/pdf/applying-the-two-factor-theory-to-the-play-heuristics-5catuzke9e.pdf
- Pinelle, Wong and Stach, CHI 2008 game usability heuristics

Practice
- Message-box survey (Japanese): https://note.com/trdd/n/n0805bf08b09b
- System UI of 36 VN brands (Japanese): https://oniji.hatenablog.com/entry/2022/08/26/210000
- VN GUI pet peeves: https://www.reddit.com/r/visualnovels/comments/9vpitt/your_gui_pet_peeves/
- Ace Attorney UI history: https://tenten.co/learning/ux-study-ace-attorney-en/
- Persona 5 UI panel: https://personacentral.com/persona-5-panel-concept-development-ui/
- Obra Dinn devlog: https://dukope.com/devlogs/obra-dinn/tig-37/
- Pentiment fonts: https://www.pcgamer.com/how-pentiments-hand-crafted-fonts-give-pen-and-ink-a-voice/
- Accessible Ren'Py (Beaconing): https://quandtuniverse.itch.io/beaconing/devlog/1028254/accessible-design-in-visual-novels-renpy-and-beyond
- Switch font sizes: https://fenx.work/nintendo-switch-font-size-note/
