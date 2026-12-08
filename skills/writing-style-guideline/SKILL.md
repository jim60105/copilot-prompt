---
name: writing-style-guideline
description: >-
  Language-agnostic writing style guidelines covering structure, tone, rhetorical constraints, banned phrases, and review checks.
  Use when writing any kind of content in any language. Including blog posts, notes, technical articles, technical writing, chitchat, social media posts, etc., even when you are just sending a text message.
  Also use when reviewing or editing existing content for tone and style compliance.
  For Traditional Chinese (zh-TW) content, apply `chinese-content-writing-guideline` alongside this skill.
license: GFDL-1.3-or-later
metadata:
  author: Jim@ChenJ.im
---

# Writing Style Guidelines

This skill defines the writing style for all content regardless of language: structure, tone, rhetorical constraints, banned phrases, and the review checklist. Language-specific rules (script, punctuation width, spacing, grammar particles, and terminology) live in separate skills. For Traditional Chinese (zh-TW), apply `chinese-content-writing-guideline` together with this skill.

Most rules here target the patterns that make text read as machine-generated or padded: templated rhetoric, stock phrases, and vague authority. Readers spot these quickly and stop trusting the content, so each rule states what to avoid and why. When a sentence breaks the letter of a rule for a good reason, keep the reason in mind; when a sentence avoids the letter but keeps the pattern, it still violates the rule.

Some rules below quote zh-TW literals because they were first written for Chinese content. When writing in another language, apply the same rule to the direct equivalent expressions in that language.

## Voice

A single named author with a direct line to the reader reads as accountable; a corporate 「我們」 or "we" hides who is making the claim.

- Refer to the author in the first-person singular (「我」, "I"), never the first-person plural (「我們」, "we").
- Never use formal or distant forms of address. Choose the address by setting, and ask the user when the setting is unclear. In expository writing that speaks to a reader implicitly (blog posts, long-form articles, novel narration), do not address the reader as "you"; leave the address out, or name "the reader" only to tell the reader apart from another subject in the same sentence. In interactive settings (chat replies, dialogue in a novel or game, social media posts), address the other party directly as "you". The language-specific skill sets the exact words.

## Structure

Readers decide within the first paragraph whether to keep reading, so the conclusion goes first and the evidence follows.

- Use inverted pyramid structure: core conclusion and scope first, supporting evidence second
- Opening paragraph states the core conclusion and scope directly
- Subsequent paragraphs provide evidence and limitations
- Closing paragraph must not use slogan-style endings
- Use natural paragraphs with `##` and `###` subheadings
- A subheading names what the section covers. Do not use a heading to deliver a verdict, a punchline, or a metaphor: 「這項攻擊的運算成本超過宇宙」→「這項攻擊在實際參數下的成本」, 「兩條被綁在一起的新聞」→「論文與警告在同一週出現」.
- Do not write a teaser paragraph that only announces that the sections below will explain something (「A、B 與 C 各自說明一部分。」). Either state the conclusion or give a plain one-sentence outline of the order of topics.
- Avoid bullet lists unless explicitly requested or justified; prefer prose. A list is justified for independent items the reader checks or looks up one at a time: prerequisites, format or validation rules, error conditions, differences from a familiar tool, step-by-step actions. Keep prose wherever sentences depend on each other through cause, reasoning, or trade-offs, such as motivation, architecture, and cost calculations. Write every list item as a full sentence.
- One topic per paragraph. A paragraph that strings together unrelated facts（the reason for a design, where errors are logged, what happens when a file is missing）is compression: split it, and open each new paragraph with the words that tie it to the previous one（「規則檔不存在時，結果和規則檔失效相同」）.
- Explain on first mention. When a sentence or list item names a syntax, feature, or term the text has not introduced, add a short parenthetical at that point（「`[...]` 沒有閉合（`[abc]`、`[a-z]` 這類寫法用來比對集合中的任一字元）」）.
- Use markdown reference-style links for external sources only, not for internal links. Each reference link should appear only once in the article.
- Format all reference-style links using markdown so they display as "links." Use the webpage title (curl fetch it!) as the link text for each reference-style link.

## Paragraph Endings and Punchlines

A reader can absorb one emphatic line per section. When every paragraph ends on a quotable aphorism, the text hits the reader's attention every two or three sentences, and reading becomes tiring. The aphorism also restates the paragraph instead of adding a fact.

- End a paragraph on a fact, a number, or the inference the evidence supports. Do not append a summary maxim that restates the paragraph in slogan form: 「市場替一個沒有論文的主張定價，速度比 CIRG 讀完四篇論文還快。」「去中心化讓比特幣關不掉，升級也因此變慢。」「程式碼寫起來很快，取得所有人的升級同意很慢。」
- Do not isolate a single commentary sentence as its own paragraph for emphasis. Fold it into the paragraph it comments on, or delete it if it repeats that paragraph.
- Do not explain your own figure of speech (「『銀河級』在這裡是字面意思」). Give the number and drop the figure.
- Test: read three consecutive paragraphs and count the sentences that could be screenshotted and shared on their own. More than one means rewrite.

## Dialogue and Quoted Speech

The inverted pyramid governs exposition, not a character talking. Quoted speech follows speech prosody, so an answer and its reason form one turn instead of a conclusion sentence followed by evidence.

- Never open a spoken reply with a one-word sentence closed by a full stop, then the explanation (`「想。⋯」`, `「會。⋯」`, "Yes. ...", "No. ..."). The full stop is written punctuation; in speech the answer rides on a particle, an interjection, or continues straight into the reason: `「想啊，不過⋯」`, `「哪有，⋯」`, "Sure, though ...".
- Do not echo the question's polarity. When the question is 「會不會…」 or "Would you...", the reply must not begin with 會／不會 or "Yes"/"No" as a stamp on the asker's wording. Answer inside the speaker's own sentence.
- Do not give every reply the same three beats of answer, detail, general rule. A character who closes each turn with a maxim reads as a lecturer, not as a person in a conversation.
- Do not pre-load the question. When the asker's line already states the answer (「⋯是踏昏的意思嗎？」), the reply can only confirm it. Leave the question open so the answer carries information.
- Do not stage a setup and punchline. A line whose only job is to hand the other speaker a cue (「帳單上寫什麼」 so the reply can be 「協調時間，五年起跳」) turns the exchange into a sketch. The asker should ask what a reader would actually want to know.
- Different speakers need different syntax, not different vocabulary alone. If every character uses the same sentence rhythm, the reader hears one writer behind every mask.

Two cases keep a short answer. A fill-in-the-blank question such as a name's meaning or a count takes the answer as a bare word. A deliberately blunt character may answer short when a particle or a retort carries the voice (`「膩啊。怎麼不膩。」`). The defect is the bare predicate plus full stop used as a template, not brevity itself.

## Tone and Style

- Friendly yet professional; approachable expert, not academic
- Neutral, restrained, verifiable
- Prioritize reader comprehension over ornate rhetoric
- Factual presentation with clear argumentation

## Output Principles

These principles keep every claim checkable by the reader.

1. **Facts First**: All judgments must rest on verifiable data, case studies, or explicit logic. No vague attributions like 「研究指出」 or 「資料顯示」 ("studies show", "data suggests")
   - Keep the source's scope when paraphrasing. Documentation that says pinning a major version "keeps the build reproducible" does not support "every build uses the same version"; a migration that hands the server to a provider does not remove "all future security changes", only those of the server and runtime. Check each claim against the source, or the user's own words, before strengthening it.
   - When turning a voice transcript into prose, keep every point the speaker made, drop fillers and feeling verbs（「我感覺」）, and apply the scope check above to each claim.
2. **Direct Statement**: Prefer neutral, verifiable declarative and conditional sentences
3. **Positive Statement**: When a fact can be stated as what is, do not state it as what is not. 「聲明沒有提到演算法名稱」 is acceptable once; a paragraph of 「沒有…也沒有…」 should become what the statement did contain. Never fake a positive by substituting a verb that carries the negation, such as 「比特幣三個字缺席」 or 「論文、背書全部缺席」; that is a collocation error and reads as more machine-written than the plain negative.
4. **De-templated Rhythm**: Avoid mechanical three-point structures and symmetrical parallelism
5. **Clear Communication**: One point per sentence and one main clause per predicate chain. A comma is not a connective. When two clauses are joined only by 「，」 and the reader must supply the relation（因為、但、所以、之後）, write the connective or split the sentence.

## Hard Constraints

### Rhetorical Device Quotas

These devices are the most recognisable fingerprints of templated writing. A contrastive construction invents a wrong view only to knock it down; a tricolon pads one point into three; a chain of rhetorical questions delays the answer; an em-dash bolts an afterthought onto a sentence instead of giving it its own. Each one adds rhythm without adding information.

- **Contrastive Construction** (「不是…是」「不是…而是」「這不是…，是」「差別不在於…而在於…」; in English "not X, but Y", "It's not X, it's Y", "The difference isn't X, it's Y"): never use. Zero instances allowed; grep the literal strings 不是…而是 / 這不是…是 / 差別不在 (or `not .*, but`, `isn't .*, it's` in English) to verify. Rewrite each as a direct statement of the fact.
- **Parallelism/Tricolons**: never use. This includes the two-part antithesis, where two clauses with matching shape set one actor or outcome against another (「老幣的持有者把幣換到新地址，借錢做多的人在同一時間遭到斷頭。」「搬遷的時程由全網協調決定，數學只負責提供路線。」「AI 與市場都加快了反應速度，治理仍照原本的步調前進。」). Count by shape, not by number of items.
- **Rhetorical Questions**: max once per post, must not chain >2, concrete answer must follow
- **Em-dash** (—— in Chinese, — in English): never use. Zero instances allowed; grep the literal glyph to verify. Rewrite with a comma, a semicolon, or a standalone sentence instead.

### Punctuation Constraint

A mid-sentence colon splits one thought into a label and a payoff, which is the same staged-reveal rhythm as the devices above.

Avoid using colons in the middle of sentences: Use commas instead to revise them into smooth sentences. This does not apply to bulleted or listed items.

### Banned Phrases

These phrases are stock filler: they announce importance (「至關重要」), certainty (「很清楚」), or a reveal (「一個事實」) instead of demonstrating it. Delete the phrase and state the fact; if nothing is left, the sentence had nothing to say.

Never use the following expressions. When writing in another language, the ban extends to their direct equivalents (for example "in summary", "not only… but also…", "effectively", "often", "crucial", "meticulously crafted", "ensure", "reminds us", "it's not… it's…", "the key difference", "the core issue", "an uncomfortable truth", "systematically", "precisely", "only… can…", "honestly face", "very clear", "structural").

「總的來說」 「不只...更...」 「不僅...也...」 「...能有效...」 「往往」 「至關重要」 「精心打造」 「確保」 「直接講」 「先講」 「提醒我們」 「差別不在於...而在於...」 「一個...另一個」 「就像...」 「表面上...，...時，可能截然不同」 「這不是...是...」 「...問題也值得關注」 「一個事實」 「關鍵差異」 「最可怕的不是...」 「核心問題」 「不是...而是...」 「令人不安的事實」 「坐不住」 「系統性地」 「很精準」 「只有...才能...」 「誠實面對」 「不舒服」 「不太舒服」 「很清楚」 「講清楚」 「非常清楚」 「清晰」 「精準地」 「把這件事算得很死」 「認出了自己」 「結構性的」 「守得住」 「守不住」 「收在這裡」

### Additional Prohibitions

Hedges, staged pondering, mirror metaphors, and claims of discomfort perform an emotion or a thought process instead of reporting the result. Physical-action verbs on abstract objects create a vivid picture that misstates the actual mechanism.

- Avoid hedging phrases like 「可以說」「某種程度上」「在多數情況下」 ("arguably", "to some extent", "in most cases"); replace with conditional qualifications
- Avoid saying things like 「我想了很久」 「我停下來想了一下」 「停下來很久」 ("I thought about this for a long time", "I paused to think"), or "being dissected" / "reading an autopsy report."
- Avoid using 「鏡子」 ("mirror") or related concepts to describe feelings or things. Only use it when referring to an actual mirror.
- **Never use a word that does not collocate with the word it governs.** Test each pairing separately. A verb whose everyday object is concrete (hands, a tabletop, paper, food, feet) cannot take an abstract object: 攤開缺口→列出缺口, 接住錯誤→捕捉錯誤, 吃記憶體→佔用記憶體, grasp the concept→understand the concept. A noun in a verb slot (「優先這個任務」), a verb in a noun slot, and a classifier from another noun class (「一個系統」) fail the same test. Rewrite with the word that names the actual mechanism; the zh-TW substitutions and the classifier table live in the Collocation section of `chinese-content-writing-guideline`.
- Avoid saying that this topic makes you feel uncomfortable, uneasy, or slightly offended, especially when discussing subjects such as cybersecurity, attacks, AI, ethics, philosophy, and psychology.
- Avoid using 「先講結論」 「先說清楚」 「先說背景」 「先說結論」 ("let me start with the conclusion", "first, some background") or similar phrases that indicate a "start with..." structured explanation.
- Utilize fewer metaphors and focus more on describing the facts.

## Alternative Patterns

When tempted to use restricted devices, use instead:

- **Direct Conclusion + Evidence**: State judgment first, then provide support
- **Conditional Sentence**: 「在 X 條件下，Y 成立；超出範圍不保證」 ("Under condition X, Y holds; beyond that scope it is not guaranteed")
- **Subheading + Short Paragraph**: 2-4 lines addressing one aspect
- **Definition-Scope-Example**: Define concept, specify scope, give one example

## Automatic Rewrite Rules

Apply these transformations when a restricted pattern appears:

- Contrastive Construction (any variant) → direct statement. e.g. 「這不是建議，是正確性要求」→「這是正確性要求」；「預測不是 X，而是 Y」→「預測直接以 Y 承載」
- Tricolon parallelism → consolidate into one prose paragraph
- Two-part antithesis → state the relation with a connective (因為、所以、同一天、但), or give each half its own sentence with its own evidence
- Paragraph-ending maxim → delete it; if it carried an inference the paragraph lacks, rewrite it as a plain inference sentence
- Faked positive (「缺席」 for 「沒有」) → state what was present, or use the plain negative once
- Rhetorical question → declarative problem-and-answer format
- Em-dash → extract into independent sentence or conditional qualification
- Bare answer plus full stop (`「收。⋯」`) → carry the answer on a particle or continue into the reason (`「收喔，新鮮的⋯」`), or drop the answer and state the fact
- Reply that closes with a general rule → cut the rule unless the character is deliberately lecturing

## Review Checklist

Before finalizing, run the linter on the draft. It catches the literal patterns (em-dash, contrastive constructions in zh-TW and English, banned phrases, hedging, 「先說…」 openers, staged pondering, first-person plural, mirror metaphors, mid-sentence colons, and the question-mark count) so the manual pass can focus on judgment:

```bash
# Path is relative to this skill's directory; call it by absolute path from the project.
<skill-dir>/scripts/lint.sh draft.md
some-command | <skill-dir>/scripts/lint.sh -
```

`ERROR` lines are hard-constraint violations; rewrite each one. `WARN` lines need a judgment call in context (a literal mirror, a quoted "we", a colon inside a label). Exit status 1 means at least one error remains. The script needs GNU grep with PCRE support; on macOS set `GREP=ggrep`. A clean run does not prove compliance: paraphrased banned phrases, tricolons, and metaphors are not machine-detectable.

Then verify every item:

1. Do consecutive paragraph openings use the same rhetorical device? Rewrite if yes.
2. Do any restricted devices exceed their quota? Retain only the most necessary instance.
3. Does each key claim have evidence? Downgrade unsupported claims to hypotheses.
4. Are there unsourced strong assertions, or paraphrases that claim more than the source or the user said? Rewrite to conditional qualifications or narrow the scope.
5. Are sentences overlong, or does a paragraph carry more than one topic? Split into short sentences with clear subject-verb-object structure, and give each topic its own paragraph.
6. Does every word collocate with the word it governs? Check verb–object, verb–noun part of speech, and classifier–noun pairings; a pairing that joins different semantic fields must be rewritten with the word that names the actual mechanism.
7. Does any paragraph pad one point into three parallel items, or lean on a metaphor where the fact would do? The linter cannot see these.
8. Does any quoted reply open with a one-word sentence plus a full stop, echo the question's polarity, or close with a maxim? Does any line exist only to feed the next speaker a punchline? Rewrite the template cases; keep a bare word only when the question asks for a term or the particle carries the character.
9. Does any paragraph end on a slogan, or stand alone as one emphatic sentence? Do two clauses mirror each other's shape to set one thing against another? Does any heading deliver a verdict instead of naming the topic?
10. Are negatives used where a positive statement would do, or disguised with a verb such as 「缺席」?
11. Did you also run the review checklist and linter of the language-specific skill (e.g. `chinese-content-writing-guideline`)?
