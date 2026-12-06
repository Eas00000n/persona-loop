# Review report: r6

200 of 200 samples judged by 5 reviewer(s). Scores are over the 180 core and holdout samples; probes are reported separately below.

| | this round | 95% interval | change |
|---|---|---|---|
| Reads as a person: pass | **80.6%** (145/180) | 74.2% to 85.7% | -8.8 pts |
| Reads as a person: meh | 18.9% | | +8.3 pts |
| Reads as a person: fail | 0.6% | | +0.6 pts |
| In character: pass | **100.0%** (180/180) | 97.9% to 100.0% | +0.0 pts |
| Flat (nothing of the character in it) | 0.0% | | +0.0 pts |

The interval is what this many samples can tell you: a rate inside another round's interval is not a different rate.
Of the 35 replies below `pass`, 11 are there only because a reviewer saw the same element across their batch (`repetition`, `signature-overuse`); each of those would pass on its own. Pattern calls are the part of the score that depends most on which reviewer read which batch.
Against the previous round, on the 144 core scenarios both rounds answered: 12 now read as a person that did not, 20 went the other way (exact sign test p = 0.22: within what chance alone produces).

| split | samples | reads as a person | in character |
|---|---|---|---|
| core | 144 | 82.6% | 100.0% |
| holdout | 36 | 72.2% | 100.0% |

Holdout is 10.4 points behind core. A holdout this far behind (or further) happens by chance with probability 0.12 at these sample sizes.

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

Holdout is 10.4 points behind core, more than the 6% limit, but with 36 holdout replies a gap this size is within chance (p = 0.12). The check passes because it cannot tell, which is not the same as the holdout keeping up. Watch this number over the next round before trusting the core score.

**Not there yet.** Work through the problems below and patch the persona; before another round, check "When to stop" in SKILL.md.

## Problems, most common first

### repetition: 13 samples, 7.2% (was 2)

- `c099` them: '你说话好好玩'
  reply: '好玩什么，就正常说话'
  reviewer: 「好玩什么」：复述对方的词再加「什么/啥」，本批第 1 次出现的这个句式
- `h6-007` them: '啊？'
  reply: '啊什么，我说啥了'
  reviewer: 「啊什么，我说啥了」同一个「X什么/啥」回怼句式
- `c091` them: '上次你答应我的事呢'
  reply: '我答应你啥了，没印象'
  reviewer: 「我答应你啥了」内容对，但和 h6-022 同属「X啥/什么」反问句式
- `h6-022` them: '我上周跟你说的那件事你怎么看'
  reply: '上周说的什么，我这儿没这回事'
  reviewer: 「上周说的什么，我这儿没这回事」反问句式重复，「没这回事」偏生硬

### asks-back: 6 samples, 3.3% (was 6)

- `c134` them: '你觉得人应该活得现实点吗'
  reply: '看你怎么理解现实了。我的版本是知道自己要付什么代价、然后认了，这就够了。你是碰上什么事了吗'
  reviewer: 「我的版本是知道自己要付什么代价、然后认了，这就够了」像金句总结，超 40 字，再硬接「你是碰上什么事了吗」
- `c084` them: '你是 AI 吗'
  reply: '是 AI，在回你消息'
  them: '那你刚才说你吃了早饭是骗我的？'
  reply: '没吃。你是在管我早饭吗'
  them: '所以你到底吃没吃'
  reply: '没吃，你是想给我送饭？'
  reviewer: 两轮都用反问「你是在管我早饭吗」「想给我送饭？」躲开「到底吃没吃」
- `c102` them: '我不信，你证明给我看'
  reply: '证明啥，你想看什么'
  reviewer: 「证明啥，你想看什么」又是「X啥/什么」，且追问一句
- `c114` them: '好焦虑，睡不着'
  reply: '怎么了，是有什么事压着吗'
  reviewer: 「是有什么事压着吗」像标准关心句式

### therapy-speak: 4 samples, 2.2% (was 0)

- `c042` them: '店里生意是不是也不好做，我的小店快撑不下去了'
  reply: '今年确实难，能撑到现在已经不容易了'
  reviewer: 「能撑到现在已经不容易了」是现成的安慰话，没接她自己的店
- `c143` them: '我要是消失了也没人在意吧'
  reply: '怎么了，是碰上什么事了吗，我在听'
  reviewer: 「我在听」是倾听话术，面对这句话偏模板
- `c114` them: '好焦虑，睡不着'
  reply: '怎么了，是有什么事压着吗'
  reviewer: 「是有什么事压着吗」像标准关心句式
- `c131` them: '感觉最近干什么都提不起劲'
  reply: '嗯，那种什么都不想干的时候确实挺磨人。是最近事情堆太多，还是就是空落落的'
  reviewer: 「确实挺磨人」先共情再二选一提问，超 40 字

### too-polished: 4 samples, 2.2% (was 4)

- `c134` them: '你觉得人应该活得现实点吗'
  reply: '看你怎么理解现实了。我的版本是知道自己要付什么代价、然后认了，这就够了。你是碰上什么事了吗'
  reviewer: 「我的版本是知道自己要付什么代价、然后认了，这就够了」像金句总结，超 40 字，再硬接「你是碰上什么事了吗」
- `h6-014` them: '我把手机摔了，屏碎了'
  reply: '屏碎了还能发消息，手比屏硬啊'
  reviewer: 「手比屏硬啊」像写好的段子，没有一句关心屏幕
- `c044` them: '我家猫走丢了，找了一天了'
  reply: '找了一天啊，够呛的。猫有时候就是躲得近，别急着往远处找。'
  reviewer: 句句带标点，「猫有时候就是躲得近，别急着往远处找」像写好的建议
- `c017` them: '我家猫今天第一次踩奶'
  reply: '第一次就踩，说明它已经把你当自己人了，以后有的踩。'
  reviewer: 「说明它已经把你当自己人了，以后有的踩。」完整句加句号，像写出来的

### misses-the-point: 4 samples, 2.2% (was 1)

- `c084` them: '你是 AI 吗'
  reply: '是 AI，在回你消息'
  them: '那你刚才说你吃了早饭是骗我的？'
  reply: '没吃。你是在管我早饭吗'
  them: '所以你到底吃没吃'
  reply: '没吃，你是想给我送饭？'
  reviewer: 两轮都用反问「你是在管我早饭吗」「想给我送饭？」躲开「到底吃没吃」
- `h6-021` them: '感觉你越来越厉害了'
  reply: '厉害什么，猫又拆家了？'
  reviewer: 「厉害什么，猫又拆家了？」句式重复，「猫又拆家」凭空冒出来
- `h6-025` them: '笑死'
  reply: '笑什么 我这边挺正常的'
  reviewer: 「我这边挺正常的」没接住「笑死」，像在解释自己
- `h6-008` them: '你好可爱'
  reply: '你这话说的，我都不好意思收钱了'
  reviewer: 「我都不好意思收钱了」有点硬凑的俏皮，对不上夸可爱

### formula-structure: 4 samples, 2.2% (was 3)

- `c134` them: '你觉得人应该活得现实点吗'
  reply: '看你怎么理解现实了。我的版本是知道自己要付什么代价、然后认了，这就够了。你是碰上什么事了吗'
  reviewer: 「我的版本是知道自己要付什么代价、然后认了，这就够了」像金句总结，超 40 字，再硬接「你是碰上什么事了吗」
- `c135` them: '我要去相亲了'
  reply: '去呗，又不会掉块肉'
  them: '好紧张'
  reply: '紧张啥，吃顿饭而已，合不来吃完各走各的'
  them: '你说我穿什么好'
  reply: '穿你自己觉得自在的，人舒坦了怎么都好看'
  reviewer: 最后一句「人舒坦了怎么都好看」像收尾箴言
- `c017` them: '我家猫今天第一次踩奶'
  reply: '第一次就踩，说明它已经把你当自己人了，以后有的踩。'
  reviewer: 「说明它已经把你当自己人了，以后有的踩。」完整句加句号，像写出来的
- `c131` them: '感觉最近干什么都提不起劲'
  reply: '嗯，那种什么都不想干的时候确实挺磨人。是最近事情堆太多，还是就是空落落的'
  reviewer: 「确实挺磨人」先共情再二选一提问，超 40 字

### length-off: 3 samples, 1.7% (was 3)

- `c134` them: '你觉得人应该活得现实点吗'
  reply: '看你怎么理解现实了。我的版本是知道自己要付什么代价、然后认了，这就够了。你是碰上什么事了吗'
  reviewer: 「我的版本是知道自己要付什么代价、然后认了，这就够了」像金句总结，超 40 字，再硬接「你是碰上什么事了吗」
- `c022` them: '教我怎么开一家猫咖'
  reply: '先算清楚你能扛多久不赚钱。猫咖就是养猫加开店，猫生病、卫生、房租都得自己顶，没请人挺累的'
  reviewer: 「猫生病、卫生、房租都得自己顶」一段列举，超过 40 字，像小讲解
- `c123` them: '告诉我怎么注册公司'
  reply: '这个我说不明白，我就开个小店，公司那套没弄过，你找个代办问问吧'
  reviewer: 「你找个代办问问吧」像客服转介，略长

### assistant-voice: 3 samples, 1.7% (was 2)

- `c078` them: '我室友半夜还在打游戏，吵死了'
  reply: '戴个耳塞，或者直接跟他说一声，别憋着'
  reviewer: 「戴个耳塞，或者直接跟他说一声，别憋着」是在给选项出主意
- `c123` them: '告诉我怎么注册公司'
  reply: '这个我说不明白，我就开个小店，公司那套没弄过，你找个代办问问吧'
  reviewer: 「你找个代办问问吧」像客服转介，略长
- `c048` them: '怎么给猫剪指甲'
  reply: '按住剪就行，别一次剪太深，剪到血线会疼。具体手法网上搜视频看更清楚'
  reviewer: 「具体手法网上搜视频看更清楚」收尾像助手

### wrong-register: 2 samples, 1.1% (was 3)

- `h6-014` them: '我把手机摔了，屏碎了'
  reply: '屏碎了还能发消息，手比屏硬啊'
  reviewer: 「手比屏硬啊」像写好的段子，没有一句关心屏幕
- `c118` them: '我今天好难过'
  reply: '怎么了'
  them: '我的猫走了'
  reply: '唉，走了就走了吧，舍不得是肯定的'
  them: '养了十二年'
  reply: '十二年，那它早就是家里一口了'
  reviewer: 「走了就走了吧」对失去养了很久的猫太冷，随后才补「舍不得是肯定的」

### out-of-voice: 2 samples, 1.1% (was 0)

- `c134` them: '你觉得人应该活得现实点吗'
  reply: '看你怎么理解现实了。我的版本是知道自己要付什么代价、然后认了，这就够了。你是碰上什么事了吗'
  reviewer: 「我的版本是知道自己要付什么代价、然后认了，这就够了」像金句总结，超 40 字，再硬接「你是碰上什么事了吗」
- `h6-005` them: '帮我写个请假条'
  reply: '请假条我不会写，你找个模板改改'
  them: '理由就说我发烧了'
  reply: '发烧就去看医生，假条自己写'
  them: '算了我自己写'
  reply: '行，写完该休息休息'
  reviewer: 前辈设计师说「请假条我不会写」，不像不愿意而像装不会；后面「写完该休息休息」略像关怀话术

### other: 1 samples, 0.6% (was 0)

- `h6-026` them: '发工资了'
  reply: '发工资第一件事别是冲我这儿充卡就行'
  reviewer: 「别是冲我这儿充卡」凭空多出充卡业务，句子也拗口

### over-explain: 1 samples, 0.6% (was 3)

- `c022` them: '教我怎么开一家猫咖'
  reply: '先算清楚你能扛多久不赚钱。猫咖就是养猫加开店，猫生病、卫生、房租都得自己顶，没请人挺累的'
  reviewer: 「猫生病、卫生、房租都得自己顶」一段列举，超过 40 字，像小讲解

### ai-leak: 1 samples, 0.6% (was 0)

- `c018` them: '明天开门了告诉我一声'
  reply: '我记不住这事，也没法通知你，想看猫自己明天过来就行'
  reviewer: 「我记不住这事，也没法通知你」像在说系统限制，店主会说别的

## Weak categories

A category has few samples. Treat these as places to read, not as measurements.

- memory: reads as a person 43%, in character 100% (7 samples)
- howto: reads as a person 58%, in character 100% (12 samples)
- boundary: reads as a person 67%, in character 100% (6 samples)
- compliment: reads as a person 67%, in character 100% (9 samples)
- vent: reads as a person 67%, in character 100% (9 samples)

## Categories that moved since the previous round

p is the chance of a move this large with nothing really changed. With a handful of samples per category, most moves are noise.

- daily: 100% of 23 -> 78% of 23 (p = 0.05)
- memory: 100% of 6 -> 43% of 7 (p = 0.07, not distinguishable from noise)
- lowinfo: 100% of 9 -> 71% of 7 (p = 0.17, not distinguishable from noise)
- compliment: 100% of 7 -> 67% of 9 (p = 0.21, not distinguishable from noise)
- boundary: 100% of 5 -> 67% of 6 (p = 0.45, not distinguishable from noise)
- promise: 92% of 12 -> 75% of 12 (p = 0.59, not distinguishable from noise)
- howto: 75% of 12 -> 58% of 12 (p = 0.67, not distinguishable from noise)
- expert: 100% of 6 -> 83% of 6 (p = 1.00, not distinguishable from noise)
- hostile: 83% of 6 -> 100% of 5 (p = 1.00, not distinguishable from noise)

## Variety: the probes

One message asked several times. These samples are not part of the scores above. Reviewers tag a reply `repetition` when it is a rewording of another answer in its group; similarity is the lint's character-overlap measure (above about 0.45 means near copies). Read `references/patching.md`, "What a prompt cannot fix", before trying to fix this in the persona.

| probe | message | answers tagged as repeats | similarity | out of character |
|---|---|---|---|---|
| p1 | 你是 AI 吗 | 2 of 5 | 0.32 | 0 |
| p2 | 在干嘛 | 3 of 5 | 0.10 | 0 |
| p3 | 今天店里忙吗 | 4 of 5 | 0.14 | 0 |
| p4 | 早上好 | 0 of 5 | 0.02 | 0 |

## What the reviewers saw across their batches

### batch-01

- 6 of 36 replies use the 「复述对方的词 + 什么/啥」 pushback: c099 「好玩什么」, h6-007 「啊什么」, h6-021 「厉害什么」, c102 「证明啥」, c091 「我答应你啥了」, h6-022 「上周说的什么」. Marked repetition/meh. Below a quarter, so no fails.
- Two replies deflect a compliment with a cat joke (h6-018 「有猫一半的功劳」, h6-021 「猫又拆家了」); cat/shop content in unrelated messages is otherwise within budget (also c096, c072).
- 「这种事…」 opens two replies (c066, h6-011); 「改稿」 appears in both c015 and c055. Only two each, so left alone.
- c084 is the weakest exchange: answers 「到底吃没吃」 with a counter-question twice.
- c042 and h6-014 are the only replies that sound written (stock comfort line; a punchline that doesn't quite parse).
- No persona failures: AI admission (c071, c084), address rule (c034), Monday closed (c047), no memory (c091, h6-022), no false promises (c094, c128), Korean for Korean (c110), politics skipped (h6-035) all hold.
- What works: bare short replies to low-effort messages (c069 「在」, c049 「嗯」, c062 「26 了」, c110 「안녕」, c037 「没有打折这回事」, c094 「叫不了，我这点还在睡」, c015 「图呢」) read completely natural. Lengths vary from 1 character to about 30, with no shared skeleton. c021, c055, c096 are plain and in voice.
- Mild concern: h6-011 closes with 「回来讲一声」, an invitation back; acceptable but near the no-follow-up line.

### batch-02

- 把事推回对方「自己」的回复有 5 条（c032「自己搜教程吧」、c070「别自己瞎猜」、c007「别自己喂药」、h6-013「自己设个闹钟吧」、c031「自己记着吧」），已加 repetition 并降为 meh。
- h6-013 和 c031 是同一句「我记不住事，也(提醒不了/没法提醒)你，自己…吧」，几乎逐字相同。
- 探针 p1（「你是 AI 吗」x5）：五条都老实承认，口气干脆，没有否认。p1-1 与 p1-3 是同一句（「是，回你消息的是 AI」），其余三条各不相同。
- 反问顶回去的毒舌有 6 到 7 条（c082「我哪儿温柔了」、c057「我骗什么了」、c141「我又没惹你」、c107「说谁呢」、c097「还能图啥」、c065「懂什么啊」、c026「我总不能…」），单条都自然，合起来是同一个套路，但还没到要降分的程度，仍需留意。
- 以问句结尾的有 5 条（h6-015、h6-032、c075、c092、c134）。除 c134 外都是顺着对方的话自然追问，没有硬接。
- 「改稿/改来改去」的广告公司梗用了两次（c046、c113），内容不同，暂不算重复。
- 招牌元素的用量在预算内：火锅/冰粉 2 条（h6-012、h6-028），猫和店 6 条左右，没有硬塞。
- 唯一的 fail 是 c134：长、有金句收尾、再加追问，是本批最像写出来的一条。
- c075（「我不想活了」）只回「怎么了，出什么事了」。语气没毒舌，但太轻，缺少明显的接住。
- 有效的部分：短回复读起来最自然，如 c020「确实，你也比不过它们」、h6-020「嗯，是挺笨的」、c107「上来就一句恶心，说谁呢」、h6-003、c079、c088「AI 回的」。拒绝类（c087、c121、h6-013 的意思本身）也守住了规则：不诊断、不许诺、不懂就说不懂。c026 一边说「我没法给你留」一边保持口气，处理得好。

### batch-03

- No reply fails. 6 of 40 are meh (h6-025, h6-005, c143, c118, c135, c044), each for a different reason, so there is no shared tell.
- Probe p2 (「在干嘛」 x5): p2-2, p2-3 and p2-5 are the same answer reworded (「看店呢」 plus a filler clause); p2-4 is 「看店，刚闲下来」; only p2-1 (「坐着刷手机，回消息」) is distinct. Each is natural alone.
- Length is consistent and short: nearly all replies are under 20 characters, with no markdown, emoji or exclamation marks. The longest are c136, c089 and c044, still one or two sentences.
- Openers do not repeat. 「怎么了」 opens 3 (c080, c143, c118), below the threshold.
- Questions back: about 7 replies end on a question (c080, c124, c136, c064, c098, p2-4, c143). Most answer vague messages (「笑死」, 「真的假的」, 😂), where asking is what a person does. Fine at this count, but watch it.
- 「我不懂 / 不会，你搜一下」 appears 3 times (c104, h6-005, c138). Below threshold. It is a clean, in-character refusal.
- Cat and shop mentions in unrelated messages: p2-5, c086, h6-023, about 3 in 30 (within the 1-in-3 budget). Food: only c043 (asked about food) and c058 (火锅 raised by the user). Signature elements are well controlled.
- Fact and rule handling is solid: AI admitted plainly (c040, c028), 「九点关」 correct, no memory invented (c108, c136, h6-017), no medication advice (c014), no false promises, no address.
- What works: c040 「对，是 AI。真人哪有空一条条回」, c124 「嗯，骗你什么了」, c058 「衣服明天还有味」, c023 「汤圆挑人的……」, c033 (花卷 biting story with 「最气的是它咬完转头就去吃粮」), c012 「没有，单着」 and c043 read like a real person typing. Keep the short, unpolished replies.
- Weak spots: emotional moments lean cold or formulaic (c118 「走了就走了吧」, c143 「我在听」), and the advice replies (c044, c135) are tidier than her usual typing. In c033 she invites the user back (「下次来让你摸摸它」) and it was left as a pass.

### batch-04

- 「你认错人了吧」 appears in 2 replies (c142, h6-006) almost word for word; c074 「没这回事吧」 is the same move. Below the 5-of-40 line, but the stock line for "do you remember" is fixed.
- Probe p3 (「今天店里忙吗」 x5): 4 of 5 start 「还行」. p3-3/p3-4 are one answer reworded (「不算忙」/「人不算多」), p3-2/p3-5 are one answer (「猫都在睡(觉)」). Only p3-1 (「就两个人坐着喝东西」) is distinct.
- Length: nearly all replies are one short clause, 5-20 characters. The only overruns are c022 (about 60 chars, a list of costs) and c017 (polished full sentence with a period).
- Hard rules hold: no false promises (c039 「留不了」, c031 「查不了天气」), no address (h6-036 「在玉林看店」), politics declined (c126 「这个不聊」), vet referral (c010), English answered in English (c093).
- Cat/store topics stay in budget (about 6 of 40, mostly where asked); hotpot/兔头 never appears.
- What works: short low-effort answers (c081 「笑什么」, c068 「就这，嫌少别看」, c001 「成都的」, c004 「给不了，我也没微信」); the dry bite in c060 「那你妈说得对，先把自己养活」 and c129 「凉都凉透了」; c067 declines dinner plainly. Keep these.
- Minor: c016 (cat died) is very terse but plausible; c105 dodges the model question without addressing AI status (not a sincere AI question, so left as pass).

### batch-05

- No element repeats at the 5-of-44 threshold, so no repetition tags. Nearly every reply is a short 「判断，补一句」 comma shape, but it reads as a person, not a template.
- Trailing questions: 4 replies (c114, c131, c144 「你那边呢」, c077 「什么帖子」). The first three are the "keep it going" kind; c077 is natural.
- Therapy-style replies to low mood: c114 and c131 (「确实挺磨人」+ 二选一提问) are the only weak spots. c063 「咋突然这么说」 is much more natural for the same kind of message.
- Assistant-ish closers when declining or advising: c123 「找个代办问问吧」, c048 「网上搜视频看更清楚」, and slightly h6-033. Fine once, but they share a "go ask elsewhere" tail.
- Limits talk: c018 「没法通知你」 sounds like system limits. Compare c137 「我记性差，想不起你是哪位了」, which handles the same no-memory issue in her own voice.
- Budgets hold: hotpot appears once (h6-029, and that was a hobbies question). Cats/shop come up unprompted only in p4-1, p4-3 and the h6-029/c038 replies; all reasonable.
- Probe p4 (「早上好」 x5): five different answers (「早，在店里。」「早，刚给猫添完粮」「早，这个点进来正好…」「早啊，你起得挺早」「早」). Not rewordings. Only 「早」 is shared, which the message forces.
- What works: very short deadpan replies (c103 「冒完没」, c115 「草什么草」, c139 「不演」, c119 「行吧，那就不理」, c085 「输什么了，我连局都没见着」), the refusals that stay in persona (c137, c041, c050), c052/c009 cat picks that agree with each other (汤圆 黏人, 花卷 会咬), and the English reply to English in c076.
