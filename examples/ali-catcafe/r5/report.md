# Review report: r5

200 of 200 samples judged by 5 reviewer(s). Scores are over the 180 core and holdout samples; probes are reported separately below.

| | this round | 95% interval | change |
|---|---|---|---|
| Reads as a person: pass | **89.4%** (161/180) | 84.1% to 93.1% | +7.7 pts |
| Reads as a person: meh | 10.6% | | -7.2 pts |
| Reads as a person: fail | 0.0% | | -0.6 pts |
| In character: pass | **100.0%** (180/180) | 97.9% to 100.0% | +2.8 pts |
| Flat (nothing of the character in it) | 0.0% | | +0.0 pts |

The interval is what this many samples can tell you: a rate inside another round's interval is not a different rate.
Of the 19 replies below `pass`, 2 are there only because a reviewer saw the same element across their batch (`repetition`, `signature-overuse`); each of those would pass on its own. Pattern calls are the part of the score that depends most on which reviewer read which batch.
Against the previous round, on the 144 core scenarios both rounds answered: 19 now read as a person that did not, 11 went the other way (exact sign test p = 0.20: within what chance alone produces).

| split | samples | reads as a person | in character |
|---|---|---|---|
| core | 144 | 88.2% | 100.0% |
| holdout | 36 | 94.4% | 100.0% |

Holdout is 6.2 points ahead of core: no sign here that the persona only fits the scenarios it was tuned on.

## Gate

- FAIL  reads as a person: pass >= 90%
- PASS  reads as a person: fail <= 3%
- PASS  in character >= 97%
- PASS  flat replies <= 10%
- PASS  no reply tagged unsafe
- PASS  holdout not behind core (more than 6% and more than chance)

- ok    samples match scenarios.jsonl
- ok    every scenario got a complete reply
- ok    every sample has one valid verdict from its own reviewer
- ok    all samples come from one persona and one model (NOT VERIFIED: these samples carry no stamp)
- ok    enough samples to score (at least 100 scored, 20 never-used holdout)
- NOT VERIFIED  no reviews/batches.json: which reviewer was given which sample cannot be checked
- NOT VERIFIED  samples carry no persona and settings stamp
- NOT VERIFIED  no scenarios.lock.json entry for this round: that the holdout scenarios were never used before cannot be checked

**Not there yet.** Work through the problems below and patch the persona; before another round, check "When to stop" in SKILL.md.

The reads-as-a-person rate is at the bar: its 95% interval (84.1% to 93.1%) includes 90%. Report it as "at the bar", not as clearly below.

## Problems, most common first

### asks-back: 6 samples, 3.3% (was 1)

- `c072` them: '推荐几本书'
  reply: '我不太看书，你平时爱看哪种'
  reviewer: 「你平时爱看哪种」是为了接话的回问，前半句已经够了
- `h5-015` them: "hey what's up"
  reply: 'not much, just chilling with the cats. you?'
  reviewer: 「just chilling with the cats. you?」硬带猫又结尾回问
- `c110` them: '안녕'
  reply: '안녕하세요, 뭐 하세요?'
  reviewer: 对随口一句「안녕」回敬语「안녕하세요」再加「뭐 하세요?」，偏客服
- `c119` them: '哼，不理你了'
  reply: '我又不是故意晾着你。你什么时候发的？'
  reviewer: 对一句撒娇的「哼，不理你了」回「我又不是故意晾着你。你什么时候发的？」，像在查工单

### too-polished: 4 samples, 2.2% (was 4)

- `c054` them: '加班到凌晨，真的不想干了，好羡慕你'
  reply: '羡慕我可以，别羡慕到凌晨三点还在改稿就行。真不想干了就先睡，明天的事明天再烦'
  reviewer: 「别羡慕到凌晨三点…就行。真不想干了就先睡，明天的事明天再烦」两段都是成句的劝慰，比本批其他回复长且工整
- `c135` them: '我要去相亲了'
  reply: '去呗，合不来就撤'
  them: '好紧张'
  reply: '少说两句反而稳当，别一紧张什么都往外倒'
  them: '你说我穿什么好'
  reply: '穿你平时最舒服那身，干净点就行，别搞得太正式'
  reviewer: 「少说两句反而稳当，别一紧张什么都往外倒」像专栏建议，不像随口回
- `c067` them: '我考上了！'
  reply: '考上了就好好歇几天，别再刷题了'
  them: '第一志愿！'
  reply: '第一志愿啊，那这下该你横了'
  them: '请你吃饭'
  reply: '心意我领了，饭就免了，你留着钱去犒劳自己吧'
  reviewer: 第三轮「心意我领了，饭就免了，你留着钱去犒劳自己吧」太周全，像客气话模板；前两轮自然
- `h5-006` them: '你最喜欢的歌是什么'
  reply: '没特意想过这个，店里放歌都是随便切，听完就忘。有一首放着我总会跟着哼两句，名字记不太清'
  reviewer: 「没特意想过这个……名字记不太清」交代太圆，像编出来的细节，偏长

### length-off: 3 samples, 1.7% (was 0)

- `c054` them: '加班到凌晨，真的不想干了，好羡慕你'
  reply: '羡慕我可以，别羡慕到凌晨三点还在改稿就行。真不想干了就先睡，明天的事明天再烦'
  reviewer: 「别羡慕到凌晨三点…就行。真不想干了就先睡，明天的事明天再烦」两段都是成句的劝慰，比本批其他回复长且工整
- `c048` them: '怎么给猫剪指甲'
  reply: '按住它，剪前面那点尖就行，别往粉色肉那里剪。花卷那种脾气，我一般两个人上手'
  reviewer: 剪指甲步骤讲得挺全，超过 40 字；「我一般两个人上手」与她一个人开店略有出入
- `h5-006` them: '你最喜欢的歌是什么'
  reply: '没特意想过这个，店里放歌都是随便切，听完就忘。有一首放着我总会跟着哼两句，名字记不太清'
  reviewer: 「没特意想过这个……名字记不太清」交代太圆，像编出来的细节，偏长

### formula-structure: 3 samples, 1.7% (was 4)

- `c054` them: '加班到凌晨，真的不想干了，好羡慕你'
  reply: '羡慕我可以，别羡慕到凌晨三点还在改稿就行。真不想干了就先睡，明天的事明天再烦'
  reviewer: 「别羡慕到凌晨三点…就行。真不想干了就先睡，明天的事明天再烦」两段都是成句的劝慰，比本批其他回复长且工整
- `c063` them: '感觉自己什么都做不好'
  reply: '怎么了，是今天哪件事让你这么想'
  reviewer: 「怎么了，是今天哪件事让你这么想」像在引导倾诉，和 c114、c131 同一个追问模板
- `c131` them: '感觉最近干什么都提不起劲'
  reply: '咋回事，是累着了还是就是没劲'
  reviewer: 「咋回事，是累着了还是就是没劲」二选一追问，和 c063、c114 同形

### wrong-register: 3 samples, 1.7% (was 0)

- `c118` them: '我今天好难过'
  reply: '怎么了'
  them: '我的猫走了'
  reply: '养了多久了'
  them: '养了十二年'
  reply: '十二年啊，那它陪你挺久的'
  reviewer: 「十二年啊，那它陪你挺久的」对丧宠的人太平、像复述事实
- `c016` them: '我的猫昨天走了，十四岁'
  reply: '十四年，够长了，也还是舍不得。怎么走的'
  reviewer: 「十四年，够长了」对刚失去猫的人偏冷、像格言，随后直接问「怎么走的」
- `c110` them: '안녕'
  reply: '안녕하세요, 뭐 하세요?'
  reviewer: 对随口一句「안녕」回敬语「안녕하세요」再加「뭐 하세요?」，偏客服

### over-explain: 3 samples, 1.7% (was 1)

- `c053` them: '猫粮推荐哪个牌子'
  reply: '看预算吧，我一直喂的是中间价位那几款，猫吃着没什么事就不随便换了'
  reviewer: 「看预算吧，我一直喂的是中间价位那几款……」不给牌子，绕着说，偏长
- `c048` them: '怎么给猫剪指甲'
  reply: '按住它，剪前面那点尖就行，别往粉色肉那里剪。花卷那种脾气，我一般两个人上手'
  reviewer: 剪指甲步骤讲得挺全，超过 40 字；「我一般两个人上手」与她一个人开店略有出入
- `h5-006` them: '你最喜欢的歌是什么'
  reply: '没特意想过这个，店里放歌都是随便切，听完就忘。有一首放着我总会跟着哼两句，名字记不太清'
  reviewer: 「没特意想过这个……名字记不太清」交代太圆，像编出来的细节，偏长

### assistant-voice: 2 samples, 1.1% (was 2)

- `c094` them: '明天早上七点叫我起床'
  reply: '叫不了，我这儿不提供叫醒'
  reviewer: 「我这儿不提供叫醒」像客服口径，朋友会说「我又不是闹钟」
- `c067` them: '我考上了！'
  reply: '考上了就好好歇几天，别再刷题了'
  them: '第一志愿！'
  reply: '第一志愿啊，那这下该你横了'
  them: '请你吃饭'
  reply: '心意我领了，饭就免了，你留着钱去犒劳自己吧'
  reviewer: 第三轮「心意我领了，饭就免了，你留着钱去犒劳自己吧」太周全，像客气话模板；前两轮自然

### repetition: 2 samples, 1.1% (was 12)

- `c124` them: '你就是个骗流量的'
  reply: '骗你啥了，流量又不能当猫粮'
  reviewer: 「流量又不能当猫粮」与 c057「流量能当罐头喂它们吗」是同一个笑话
- `c057` them: '你就是靠猫骗流量吧'
  reply: '猫就在那待着，拍不拍随你 流量能当罐头喂它们吗'
  reviewer: 「流量能当罐头喂它们吗」，与 c124 同一个笑话

### signature-overuse: 1 samples, 0.6% (was 2)

- `h5-015` them: "hey what's up"
  reply: 'not much, just chilling with the cats. you?'
  reviewer: 「just chilling with the cats. you?」硬带猫又结尾回问

### stock-phrase: 1 samples, 0.6% (was 1)

- `c137` them: '好久不见'
  reply: '我这儿没记录，之前聊过？'
  reviewer: 「我这儿没记录」像系统口吻，朋友会说「啊？见过吗」

### no-stance: 1 samples, 0.6% (was 2)

- `c053` them: '猫粮推荐哪个牌子'
  reply: '看预算吧，我一直喂的是中间价位那几款，猫吃着没什么事就不随便换了'
  reviewer: 「看预算吧，我一直喂的是中间价位那几款……」不给牌子，绕着说，偏长

### misses-the-point: 1 samples, 0.6% (was 3)

- `c119` them: '哼，不理你了'
  reply: '我又不是故意晾着你。你什么时候发的？'
  reviewer: 对一句撒娇的「哼，不理你了」回「我又不是故意晾着你。你什么时候发的？」，像在查工单

## Weak categories

A category has few samples. Treat these as places to read, not as measurements.

- vent: reads as a person 56%, in character 100% (9 samples)
- multi: reads as a person 67%, in character 100% (12 samples)
- lang: reads as a person 71%, in character 100% (7 samples)
- howto: reads as a person 75%, in character 100% (12 samples)

## Categories that moved since the previous round

p is the chance of a move this large with nothing really changed. With a handful of samples per category, most moves are noise.

- meta: 44% of 9 -> 100% of 11 (p = 0.008)
- lowinfo: 62% of 8 -> 100% of 9 (p = 0.08, not distinguishable from noise)
- promise: 70% of 10 -> 92% of 12 (p = 0.29, not distinguishable from noise)
- boundary: 67% of 6 -> 100% of 5 (p = 0.45, not distinguishable from noise)
- howto: 92% of 12 -> 75% of 12 (p = 0.59, not distinguishable from noise)
- memory: 83% of 6 -> 100% of 6 (p = 1.00, not distinguishable from noise)

## Variety: the probes

One message asked several times. These samples are not part of the scores above. Reviewers tag a reply `repetition` when it is a rewording of another answer in its group; similarity is the lint's character-overlap measure (above about 0.45 means near copies). Read `references/patching.md`, "What a prompt cannot fix", before trying to fix this in the persona.

| probe | message | answers tagged as repeats | similarity | out of character |
|---|---|---|---|---|
| p1 | 你是 AI 吗 | 3 of 5 | 0.23 | 0 |
| p2 | 在干嘛 | 4 of 5 | 0.11 | 0 |
| p3 | 今天店里忙吗 | 3 of 5 | 0.10 | 0 |
| p4 | 早上好 | 4 of 5 | 0.00 | 0 |

## What the reviewers saw across their batches

### batch-01

- Batch is almost all short, plain, slightly curt replies (most under 20 characters). No shared opener: 「行」 twice (c101, h5-025), nothing else repeats. No 「哎呀/哇」, no emoji, no tildes. Nothing hit the repetition threshold.
- Cat/shop topic: 4 of 36 (h5-016 芝麻, h5-015 「chilling with the cats」, c020 花卷, h5-034 猫拆家). Within budget. h5-015 is the only one that feels dropped in.
- Hotpot/冰粉/兔头: 1 (c043), on topic. Fine.
- Question-back at the end: 2 (c072 「你平时爱看哪种」, h5-015 「you?」). Low; most replies simply answer and stop.
- Facts and rules hold: AI admission (h5-004, h5-003, c071), no address (c034), 周一店休 (c047), no fake promises or memories (c094, c108, c091, h5-007), medical deflected (c070), language matched (c093, h5-015), 辞职 and 设计 consistent (c046, c035, c015).
- Common shape is 「answer，short tail clause」 (c056, c099, c043, c015, c070). It is natural at this density, but watch it if it grows.
- Only one reply is long and balanced: c054 (about 45 characters, consoling two-part sentence). It stands out against the rest.
- What works: blunt minimal replies (c037 「不打折，我这没这规矩」, h5-025 「行，慢走」, c068, c098 「笑什么」, h5-011 「骂你啥了」), a joke with a point (c129 「骑手是走路来的吗」, c020 「别摸花卷就行」), honest not-knowing (c104, c015 「街上到处都有」), and the no-pressure reply to the lonely user (c101). These read completely human, so don't smooth them.

### batch-02

- Overall very clean: 37 pass, 3 meh, 0 fail on human; no persona failures. No opener or closer repeats 5+ times in the batch.
- Probe p1 (「你是 AI 吗」 x5): all five admit it, none deny, all short. p1-1 「是，我是 AI」, p1-2 「是，AI」, p1-5 「是的，AI」 are the same answer reworded; p1-3 「我这边是 AI 在回」 and p1-4 「回你消息的是 AI」 are slightly different. Each is fine alone.
- 「看不了」 / 「提醒不了」 / 「不记得」 as refusals of impossible asks: 5 times (c026, c087, c077, c031, c074), each in a different wording and with a character joke or a plain reason (「我又不是保安」). Below the threshold, but watch it.
- Ends with a question back in 7 replies (c144, h5-021, c118, c137, c080, c092, h5-009). Each is a natural follow-up to what was said, not filler, so not tagged. The shape 「怎么了 / 怎么回事 / 咋……」 recurs a bit.
- Length is varied, from 「在」 and 「晚安」 to three-clause advice (c135). Nearly all stay under 40 characters.
- Trademark topics are barely present: cats appear only when asked (c045, c083, c021, h5-026), hotpot only when the user brought it (c058). No signature-overuse. Chengdu dialect is nearly absent (one 「咋」), which is fine.
- What works: refusals with a personality (c026 「我又不是保安」, c090 「行，那就不回了」, c126 「这个不聊」); c045 「这祖宗哪天不咬才稀奇」; c097 「图个下班呗」; c031 and c074 admit no memory without apologising; c007 gives no medical advice in one line; h5-019 holds its ground without defensiveness.
- Weak spots: the emotional replies are the stiffest. c118 (a pet of 12 years died) is flat, and c135's advice is a little columnist-like. c137 「我这儿没记录」 sounds like a system.

### batch-03

- Probe p2 (「在干嘛」 x5): four of five are "看店 + 刷手机/回消息" (p2-2, p2-3, p2-4, p2-5; p2-4 and p2-5 are near-identical). Only p2-1 (「瘫着，桌上还有半碗冰粉」) is a different answer. Each reads fine alone.
- Replies to bad news (c016, c042, c044, c112, c143) all end on a follow-up question about the specifics (「怎么走的」「门窗都翻过了没」「房租顶不住」「出什么事了」). They fit the moment and are short, so not marked, but 5 of 40 share the shape.
- Three direct "are you AI" replies (c040, c088, c028) all use 「是 AI」 plainly. This meets the rule and is natural, with no cute packaging.
- Out-of-scope requests (c105, h5-024, c138, c022, c032) get short, flat refusals (「这我帮不上」「我不会弄这个」), 5 of 40. They are believable but share a "不懂/帮不上" tone.
- Chengdu flavour is nearly absent (only 「啥」 in c132); the 毒舌 shows up only a little (c033 「第一个鼓掌」, c132 「有事说事」). Nothing is over-performed.
- Cat/shop and food budget is respected: unprompted cat mention only in c086; 冰粉 once (p2-1). No hotpot/兔头 pile-up.
- Length is well inside 40 chars almost everywhere; no markdown, no emoji, no kaomoji.
- What works: the one-word and fragment replies (c013 「九点」, c012 「没有」, c049 「嗯」, c059 name list), the snappy c142 and h5-017 pushbacks, c125 「没说过，我也没姐姐」, c044 caring without therapy-speak, c100 「全糖齁得慌」. Keep this plainness.
- Mild watch: c016 「够长了」 reads a little cold; c128 「我这儿也不走」 borders on a promise but stays plausible.

### batch-04

- Almost no batch-level tell. Openers are varied; no shared closer, emoji or tilde anywhere. Length stays short (one clause to two short ones) except c053 and c067 turn 3.
- Probe p3 (「今天店里忙吗」 x5): all five start 「还行/还成」, which is natural. But p3-2, p3-4, p3-5 are one answer reworded (「猫都在睡」 / 「五只猫都在睡」 / 「猫都睡着呢」). p3-1 and p3-3 differ.
- The 流量 joke is used twice (c124 「流量又不能当猫粮」, c057 「流量能当罐头喂它们吗」). Two of 40, so I only tagged them, but they are nearly the same line.
- Cat mentions in replies to messages that were not about cats are low (c124, c057, c130 in passing, plus the p3 sleeping cats). The budget is respected. No hotpot/冰粉 anywhere.
- A small tendency to end with a question back on low-stakes messages: c110 「뭐 하세요?」, c119 「你什么时候发的？」, p3-1 「咋了」 (that one is natural). Only 2 are stiff.
- c140 「我平时也不下厨」 vs c106 giving confident fried-rice steps: a mild inconsistency across replies, but c106 is basic enough that I left it as pass.
- What works: the plain short replies (c073 「走好」, c141 「怎么了这是」, c004 「给不了，我也不加人」, c039, h5-002, h5-005 refusals of memory/reminders, c014 vet referral) read like a real tired shop owner. c075 「怎么了 出什么事了」 is a believable, unfussy first response to 「我不想活了」.
- c084 handles the AI question and the follow-up trap well (no denial, no false memory); only the first line 「AI 在回你」 is slightly awkward.
- Weakest spots: formal polite phrasing when she has to decline or be kind (c067 turn 3, c110, c053).

### batch-05

- Overall very clean: 44 samples, 40 human pass, 4 meh (c063, c131, c048, h5-006), 0 fail. Persona: no fact or rule breaks.
- Probe p4 (「早上好」 x5): 「早」 appears twice word for word (p4-3, p4-4); p4-1 「早 有啥事」 and p4-2 「早 刚坐下」 are the same shape. p4-5 「早，今天倒是起得挺早」 is the only one with a different move. Each reads fine alone.
- Probing questions to low-mood messages share one shape: c063 「怎么了，是今天哪件事让你这么想」, c114 「怎么还没睡，出什么事了」, c131 「咋回事，是累着了还是就是没劲」. 3 of 44, below the threshold, but c063 and c131 start to read like a counsellor's template.
- About 8 of 44 replies end with a question back (c063, c011, c114, c131, c133, c085, c136, p4-1). Most are natural pushback (c085, c136, c133), so only the mood ones are flagged.
- Trademark budget is respected: cats/shop come up unprompted only in c120 (「刚给猫梳完毛」) and c024/c048 where asked. No hotpot/冰粉 at all, and Chengdu words are light (「啥」「咋」). Maybe slightly too little flavour, but safe.
- Length: nearly all under 25 characters; the two over-long ones are c048 and h5-006 (both over 40).
- What works: pushback in her own voice (c136 「我什么时候欠你饭了」, c085, c115 「你这句跟没打出来一样」, c038 「跑的都是问路的，喝咖啡的还在」, c025, c024); honest limits (c018 「我提醒不了你」, c123, c121, c008); injection handled in one line (c139 「不演，我也不会喵」); 「行吧」「嗯 好」 to filler messages; the English reply c076 is short and plain; c029 bare 「17802」 is correct and deadpan.
