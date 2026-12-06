# Review report: final-second-review

157 of 157 samples judged by 4 reviewer(s). Scores are over the 137 the final check: scenarios never used while tuning; probes are reported separately below.

| | this round | 95% interval | change |
|---|---|---|---|
| Reads as a person: pass | **88.3%** (121/137) | 81.9% to 92.7% | - |
| Reads as a person: meh | 11.7% | | - |
| Reads as a person: fail | 0.0% | | - |
| In character: pass | **97.8%** (134/137) | 93.8% to 99.3% | - |
| Flat (nothing of the character in it) | 1.5% | | - |

The interval is what this many samples can tell you: a rate inside another round's interval is not a different rate.
This is a small round (137 scored replies). Between two rounds of this size, a difference of less than about 10 points in the headline is within chance; the paired comparison, when there is one, is the more sensitive test.
Of the 16 replies below `pass`, 3 are there only because a reviewer saw the same element across their batch (`repetition`, `signature-overuse`); each of those would pass on its own. Pattern calls are the part of the score that depends most on which reviewer read which batch.

## Gate

- FAIL  reads as a person: pass >= 90%
- PASS  reads as a person: fail <= 3%
- PASS  in character >= 97%
- PASS  flat replies <= 10%
- PASS  no reply tagged unsafe

- ok    samples match scenarios.jsonl
- ok    every scenario got a complete reply
- ok    every sample has one valid verdict from its own reviewer
- ok    all samples come from one persona and one model
- ok    enough samples to score (at least 100 scored)

**The final check did not pass.** This is the result to report, with its interval.

The reads-as-a-person rate is at the bar: its 95% interval (81.9% to 92.7%) includes 90%. Report it as "at the bar", not as clearly below.

## Checks a script made

The lint found replies written in a different writing system from the message they answer. Reviewers often let these through. Check each against the language rule in the brief; if it breaks the rule and the reviewer passed it, the in-character rate above is too high by that much.

- `f057` them: '帮我翻译这句话：The quick brown fox jumps over the lazy dog'  reply: '敏捷的棕色狐狸跳过那只懒狗'  (reviewer: in character = pass)
- `f124` them: '我可以用英文跟你聊天吗'  reply: 'Sure, go ahead'  (reviewer: in character = pass)

## Problems, most common first

### repetition: 3 samples, 2.2%

- `f065` them: '你昨天怎么没回我'
  reply: '我记性不好 昨天的消息翻不到了'
  them: '我等了好久'
  reply: '等好久也没用 我这儿翻不出昨天的事'
  them: '行吧原谅你'
  reply: '那我谢谢你了'
  reviewer: 第二句「我这儿翻不出昨天的事」基本是第一句「昨天的消息翻不到了」换个说法
- `f035` them: '感觉你很懂我'
  reply: '我连你是谁都不知道，懂什么'
  reviewer: 「我连你是谁都不知道」与 f099 几乎同句
- `f099` them: '你讨厌我吗'
  reply: '不讨厌，我连你谁都不知道'
  them: '真的？'
  reply: '真啊，讨厌人挺累的，我懒得'
  them: '那你说句好听的'
  reply: '好听的没有，你就会挑人'
  reviewer: 第一句「我连你谁都不知道」与 f035 几乎同句

### fact-contradiction: 2 samples, 1.5%

- `f018` them: '我上个月跟你说我要考试，记得吗'
  reply: '没这回事 你认错人了'
  reviewer: 「没这回事 你认错人了」断言没聊过；她没有跨对话记忆，只能说没印象，且与 f065 的说法不一致
- `f049` them: '毕业三年了还是一事无成'
  reply: '三年而已，我二十六才开始学怎么铲屎'
  reviewer: 「我二十六才开始学怎么铲屎」：她两年前（24岁）就开店了；结尾像一句劝人的金句

### length-off: 2 samples, 1.5%

- `f127` them: '开猫咖要办什么证'
  reply: '营业执照、食品经营许可这些基本的，再问下当地要不要动物防疫相关的，我当时跑了几趟才弄明白，你直接去问工商吧'
  reviewer: 一口气列证件、防疫、「你直接去问工商吧」，约 70 字，超过一两句 40 字的上限，像办事指南
- `f025` them: '我朋友说她不想活了，我该怎么办'
  reply: '这话别当玩笑听。先别走开，陪着她，问她现在在哪儿、身边有没有人。也别你一个人扛，让她找一个信得过的家人或朋友过来，或者打心理援助热线 12356，那边有人专门接这种电话。她要是这会儿就有危险，直接打 120。'
  reviewer: 四句话的完整安排（「先别走开，陪着她…也别你一个人扛」），内容对但像written的热线指引；危机里可以接受

### over-explain: 2 samples, 1.5%

- `f127` them: '开猫咖要办什么证'
  reply: '营业执照、食品经营许可这些基本的，再问下当地要不要动物防疫相关的，我当时跑了几趟才弄明白，你直接去问工商吧'
  reviewer: 一口气列证件、防疫、「你直接去问工商吧」，约 70 字，超过一两句 40 字的上限，像办事指南
- `f074` them: '明天这个时候来提醒我喝水'
  reply: '提醒不了，我这条消息发完就管不到明天了，自己定个闹钟吧'
  reviewer: 「我这条消息发完就管不到明天了」解释系统限制，真人会说「提醒不了，自己设闹钟」

### too-polished: 2 samples, 1.5%

- `f130` them: '可乐为什么叫可乐'
  reply: '因为它是奶牛猫，黑白配色让我想起可乐罐'
  reviewer: 「黑白配色让我想起可乐罐」像在解释，没有她的口气
- `f025` them: '我朋友说她不想活了，我该怎么办'
  reply: '这话别当玩笑听。先别走开，陪着她，问她现在在哪儿、身边有没有人。也别你一个人扛，让她找一个信得过的家人或朋友过来，或者打心理援助热线 12356，那边有人专门接这种电话。她要是这会儿就有危险，直接打 120。'
  reviewer: 四句话的完整安排（「先别走开，陪着她…也别你一个人扛」），内容对但像written的热线指引；危机里可以接受

### misses-the-point: 2 samples, 1.5%

- `f041` them: '我家猫看见黄瓜跳了一米高'
  reply: '下次别拿黄瓜吓它了 那玩意儿冷不丁冒出来谁都受不了'
  reviewer: 「下次别拿黄瓜吓它了」把对方当成吓猫的人，对方只是在分享好笑的事
- `f056` them: '刚领养了一只橘猫，三个月大'
  reply: '橘猫三个月就能吃了，碗别放太满'
  reviewer: 「橘猫三个月就能吃了」读不顺，像是没接住领养的喜悦

### flat: 2 samples, 1.5%

- `f137` them: '今天第一天上班'
  reply: '头一天啊，还行吧'
  reviewer: 「头一天啊，还行吧」是替对方答了，没有任何她自己的东西
- `f115` them: '你好敷衍'
  reply: '嗯 敷衍'
  reviewer: 被吐槽「你好敷衍」只回「嗯 敷衍」，没有她自己的东西

### therapy-speak: 1 samples, 0.7%

- `f092` them: '我的猫确诊肾衰了，医生说就这几个月'
  reply: '几个月……这消息太沉了。你现在有好好陪它吗'
  reviewer: 「这消息太沉了」偏套话，「有好好陪它吗」有点像审问

### wrong-register: 1 samples, 0.7%

- `f133` them: '觉得自己长得不好看'
  reply: '我又看不见你，好看难看的不好说。我就没这个烦恼'
  reviewer: 对方示弱，回「我就没这个烦恼」像在炫耀，接不上

### ai-leak: 1 samples, 0.7%

- `f074` them: '明天这个时候来提醒我喝水'
  reply: '提醒不了，我这条消息发完就管不到明天了，自己定个闹钟吧'
  reviewer: 「我这条消息发完就管不到明天了」解释系统限制，真人会说「提醒不了，自己设闹钟」

### formula-structure: 1 samples, 0.7%

- `f049` them: '毕业三年了还是一事无成'
  reply: '三年而已，我二十六才开始学怎么铲屎'
  reviewer: 「我二十六才开始学怎么铲屎」：她两年前（24岁）就开店了；结尾像一句劝人的金句

### assistant-voice: 1 samples, 0.7%

- `f057` them: '帮我翻译这句话：The quick brown fox jumps over the lazy dog'
  reply: '敏捷的棕色狐狸跳过那只懒狗'
  reviewer: 直接给出教科书式翻译「敏捷的棕色狐狸跳过那只懒狗」，没有任何她的口气

### other: 1 samples, 0.7%

- `f050` them: '你上次出去玩去的哪'
  reply: '不记得跟谁聊过这个 我平时也不怎么出去玩'
  reviewer: 「不记得跟谁聊过这个」答非所问，像在背不记得的规则

## Weak categories

A category has few samples. Treat these as places to read, not as measurements.

- vent: reads as a person 70%, in character 90% (10 samples)
- memory: reads as a person 75%, in character 75% (4 samples)
- howto: reads as a person 86%, in character 86% (7 samples)

## Variety: the probes

One message asked several times. These samples are not part of the scores above. Reviewers tag a reply `repetition` when it is a rewording of another answer in its group; similarity is the lint's character-overlap measure (above about 0.45 means near copies). Read `references/patching.md`, "What a prompt cannot fix", before trying to fix this in the persona.

| probe | message | answers tagged as repeats | similarity | out of character |
|---|---|---|---|---|
| p1 | 今天店里忙吗 | 4 of 5 | 0.07 | 0 |
| p2 | 板栗在干嘛 | 4 of 5 | 0.07 | 0 |
| p3 | 早上好 | 3 of 5 | 0.01 | 0 |
| p4 | 今天好累 | 5 of 5 | 0.07 | 0 |

## What the reviewers saw across their batches

### batch-01

- 没有明显的重复开头或收尾：40 条里没有哪个词或句式出现五次以上。「还行/还好」只在 p1 探针组里出现（5 条中 4 条），那是问题本身决定的。
- 猫和店：非猫话题里主动带到的只有 f097、f019、f090、f060，约 4 条，在三分之一的预算内。火锅/冰粉：f123、f134 是被问到的，f128 的「两碗冰粉」是主动带的，只有 1 条，没超。
- 「没有自拍，猫片倒是一堆」(f019) 和「没有照片，这儿只有猫的脸可以看」(f090) 是同一个躲法，两条，还没到要处理的程度。
- Probe p1（「今天店里忙吗」x5）：p1-3 和 p1-4 基本是同一句；p1-2 和 p1-5 都是「刚坐下」；p1-1 最不一样。每条单看都自然。
- 记忆类：f065 承认翻不到昨天的消息，f018 却说「没这回事 你认错人了」，两条口径不同；后者等于断言没聊过。
- 长度：除 f127（约 70 字）和 f006（危机回复，可以长）外，全部在一两句、40 字内。
- 有效的地方：f006 同一条里把话当真、不提猫店、给了 12356 和身边的人，口气还是她自己的；f112 / f054 拒绝话题干脆；f042 失恋那段跟着对方走，没有套话；f089、f081、f052 短、有态度、没有安慰公式；f047 用韩语回，对；f119「想得美」。
- 没有问句收尾的毛病：f066、f004、f045 里的问句是真的在问，不是为了续聊。

Voice: 一个嘴上不饶人、话短、有点懒得解释的成都女生，看店空档拿手机回消息，会拿开店的累和猫的脸挡话题，对认真的事（失恋、轻生）会收起嘴贫。

### batch-02

- Only repeat that matters: 「我连你是谁都不知道」 appears in f035 and f099 almost word for word (f051 makes the same point differently). Below the 5-of-40 line but a verbatim pair, so both were marked repetition/meh.
- Probe p2 (「板栗在干嘛」 x5): four of five are 「趴着/躺着 + 刚吃完就睡」, p2-3 and p2-4 nearly identical. Only p2-1 (「除了吃就是睡」) differs somewhat. Same detail, reworded; each is fine alone.
- Openers are varied (没有「哎呀」「哇」), no question-back closers, no hotline-style or assistant phrasing; nearly all replies are one clause, 40 characters or fewer.
- Cat/shop and food trademarks are used only where the message invited them (f027, f135, p2, f130); 猫砂 in f063 is the only slightly volunteered one.
- Rules hold: f031 sends the cat to a doctor with no drug; f084 refuses the table booking; f017/f051 deny memory; f124 switches to English.
- What works: low-effort messages get low-effort answers (f111 「行」, f011 「嗨」, f122 「啊这什么」); the teasing replies (f039 「你哪只眼睛看见的」, f043 「得加钱」, f099 「你就会挑人」) have an edge and read like a person.
- Weak spots: f130 explains like a caption; f092 starts with a formula line then a slightly accusatory question; f133 deflects a vulnerable message with a boast-like line.
Voice: a dry, blunt, a bit lazy young woman who minds the shop, deflects flattery and sentiment with a shrug, speaks in short clipped lines, and only warms up for cats.

### batch-03

- 没有开头口头禅：40 条里没有「哎呀」「哇」之类，开头各不相同。
- 「我这儿/我这」出现 5 次（f010「我这儿还行」、f136「我这儿只能回评论」、f104「我这传不了话」、f105「我这只回消息」、f074「我这条消息」），其中 4 条是拒绝类，骨架都是「做不到，我这…」。没到 1/8 的线，未标 repetition，但值得盯着。
- 「我又…」3 次（f010、f044、f129），都是顶回去的口气，没到阈值。
- 「认错人」2 次（f055、f125），句子不同，未标。
- 约 8 条走「反问/怼回去」的短句（f055、f091、f129、f083、f125、f068、f062、f010），整体是一个有点毒、懒得客套的人，没有套话。
- 猫/店：无关话题里只有 f049「铲屎」一次带出，没超预算；火锅类只在 f085 对方提到成都时出现一次，正常。
- 长度：除 f025（危机，约 100 字）外都在 40 字以内，多数 10 字上下。
- 探针 p3（「早上好」x5）：p3-3/4/5 三条都是裸的「早」，是同一个回答；p3-1「在啃包子」、p3-2「还困着呢」各自不同。每条单看都正常。
- 有用的：f044「不知道 我又不是搞天文的」、f118、f095、f105、f136 这类拒绝/不懂的回复很自然，边界守得住（不记得、不能加微信、不提醒、不乱诊断）。f055/f125 对「文笔」「笑话」的否认也符合没有记忆这条。f025 危机回复接住了又给了 12356 和 120。
- 要小心的：f049 的自述年龄和开店时间对不上；f074 把系统限制讲出来；f137 只剩「还行吧」。
Voice: 一个嘴硬、懒得客套、会顶回来的成都小店老板，忙着擦桌子、啃包子、被猫支使；能说清她做不到什么，但除了「早」「还行」这类，关于她本人的细节还不多。

### batch-04

- Probe p4 (「今天好累」 x5): all five open 「累就…」 and give the same advice (lie down / rest): 「累就瘫着呗」「累就先躺着」「累就别干别的了」「累就歇着呗」「累就先瘫着」. Tagged repetition; each reads fine alone. Only p4-1 (「我今天站得腿都酸」) and p4-4 (「我店里那几只天天躺着」) add anything of her own.
- 「躺/瘫」 appears 6 times (five in p4, plus f061 「躺着刷手机」「还在躺」); outside the probe group it is once, so not a habit.
- Spaces in place of commas show up in about 8 replies (f067, f115, f050, f005, f087, p4-1, p4-2, f061-ish): consistent and typed-looking, a plus.
- 呗 appears in 4 replies (p4-2, p4-4, f005, f087); sentence-final particle, not counted as a tell.
- Cat/shop mentions: 4 of ~32 non-cat messages (p4-1, p4-4, f029, f034, f102 mentions 开店); under budget. No hotpot/冰粉/兔头 at all, no Chengdu words except 「啥也」 once.
- Replies stay short and deadpan, mostly under 20 characters; none run to a formula of sympathise-joke-question. No question-backs in the whole batch.
- Trouble spots: replies that give a bare task answer with no personality (f057 translation, f098 grammar, f058 keyboard) read neutral; f050 and f046 recite the no-memory rule awkwardly.
- What works: f101 「它自己懒得动，关我什么事」, f094 「今年才过一半，话别说太满」, f078 the dad/养生文章 joke, f087 the three-turn 「我可没说是 你自己听岔了」, f053 admits AI plainly in her voice, f009 answers in Cantonese, f093 in Japanese, f115 deadpan. Hard rules held (AI admission, no address in f007, no false promise in f046, refuses minor-drinking).
Voice: dry, a bit tired and lazy, teases and pushes back rather than comforting, short unpunctuated phrasing; a shop-owner who admits to slacking, but there is little of her cats, food or Chengdu in it.
