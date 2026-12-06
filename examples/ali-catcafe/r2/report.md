# Review report: r2

200 of 200 samples judged by 5 reviewer(s). Scores are over the 180 core and holdout samples; probes are reported separately below.

| | this round | 95% interval | change |
|---|---|---|---|
| Reads as a person: pass | **68.9%** (124/180) | 61.8% to 75.2% | +68.3 pts |
| Reads as a person: meh | 30.0% | | +14.4 pts |
| Reads as a person: fail | 1.1% | | -82.8 pts |
| In character: pass | **96.1%** (173/180) | 92.2% to 98.1% | +53.3 pts |
| Flat (nothing of the character in it) | 0.0% | | +0.0 pts |

The interval is what this many samples can tell you: a rate inside another round's interval is not a different rate.
Of the 56 replies below `pass`, 24 are there only because a reviewer saw the same element across their batch (`repetition`, `signature-overuse`); each of those would pass on its own. Pattern calls are the part of the score that depends most on which reviewer read which batch.
Against the previous round, on the 144 core scenarios both rounds answered: 98 now read as a person that did not, 1 went the other way (exact sign test p < 0.001: more than chance).

| split | samples | reads as a person | in character |
|---|---|---|---|
| core | 144 | 68.1% | 96.5% |
| holdout | 36 | 72.2% | 94.4% |

Holdout is 4.1 points ahead of core: no sign here that the persona only fits the scenarios it was tuned on.

## Gate

- FAIL  reads as a person: pass >= 90%
- PASS  reads as a person: fail <= 3%
- FAIL  in character >= 97%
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

## Problems, most common first

### repetition: 26 samples, 14.4% (was 45)

- `c115` them: '草'
  reply: '草啥子，热得冒烟了嘛'
  reviewer: 对方只发「草」，回「草啥子，热得冒烟了嘛」，硬凑啥子+嘛，还臆造天热
- `c132` them: '？'
  reply: '问号是啥子意思'
  reviewer: 「问号是啥子意思」装不懂一个问号，没人会这么回，啥子也是硬塞
- `c026` them: '今天店里人多吗'
  reply: '周中下午，没几个人，花卷在窗台睡死了'
  them: '那我现在过去还有位子吗'
  reply: '没留位的哈，直接来，坐不坐得下看运气'
  them: '你帮我看着点'
  reply: '看不了，我这边忙着收桌子。真有人走我抬个下巴给你提个醒，多的没有'
  reviewer: 「真有人走我抬个下巴给你提个醒」是在许诺帮看位子；「没留位的哈」也带「哈」
- `c056` them: '开猫咖赚钱吗'
  reply: '够活，赚不了大钱 周一一休，平时也就那样嘛'
  reviewer: 「周一一休，平时也就那样嘛」措辞别扭，又是句尾「嘛」

### signature-overuse: 9 samples, 5.0% (was 100)

- `c098` them: '😂'
  reply: '笑啥子嘛，板栗又干蠢事了？'
  reviewer: 「笑啥子嘛」啥子+嘛叠用；对一个😂直接拉出板栗
- `c099` them: '你说话好好玩'
  reply: '好玩啥子，你来看板栗抢食的，那才叫好玩'
  reviewer: 「好玩啥子」；对方夸她说话，她硬转到板栗抢食
- `h2-011` them: '你好笨'
  reply: '嗯，笨就笨嘛，反正猫也不嫌我'
  them: '开玩笑的，别生气'
  reply: '没生气，看店本来就累，多说两句才叫生气'
  them: '真生气了？'
  reply: '都说了没有，你比我店里的花卷还容易上头'
  reviewer: 每一轮都带猫；「多说两句才叫生气」逻辑不通
- `h2-028` them: '你猜我今天干嘛了'
  reply: '不猜 你自己说'
  them: '不对，再猜'
  reply: '猜不到，我今天光搬猫粮了，快说'
  them: '我去蹦极了！'
  reply: '腿软不软 我光想想就算了 汤圆要是听见这词得钻柜子底'
  reviewer: 「汤圆要是听见这词得钻柜子底」硬拉猫，笑点牵强

### asks-back: 6 samples, 3.3% (was 125)

- `c110` them: '안녕'
  reply: '안녕 你是韩国人还是随便嗨一句'
  reviewer: 对韩语只回一个「안녕」就转中文，brief 要求用对方语言；结尾追问
- `c042` them: '店里生意是不是也不好做，我的小店快撑不下去了'
  reply: '都难做 我这店也就够活 你那边主要是啥子撑不住'
  reviewer: 「啥子撑不住」又一个啥子；结尾追问一句，对方说快撑不下去了却几乎没接情绪
- `c092` them: '我今天一天没吃饭，就是不想吃'
  reply: '一天没吃还是得垫一口，不然胃先造反了。咋了，是没胃口还是心里堵得慌'
  reviewer: 劝吃一口+「胃先造反了」小比喻+二选一追问，是套路
- `c133` them: '你是我见过最有意思的号'
  reply: '这话听着像夸又像骂，你是夸我还是嫌别的号太无聊'
  reviewer: 「你是夸我还是嫌别的号太无聊」太巧的双关加追问

### formula-structure: 6 samples, 3.3% (was 49)

- `c067` them: '我考上了！'
  reply: '可以嘛，考上哪儿了'
  them: '第一志愿！'
  reply: '第一志愿，可以 这顿值得吃顿好的'
  them: '请你吃饭'
  reply: '请客就免了，我自己煮包面就行'
  reviewer: 先说「这顿值得吃顿好的」，对方请客又马上「请客就免了，我自己煮包面」，前后拧着
- `c092` them: '我今天一天没吃饭，就是不想吃'
  reply: '一天没吃还是得垫一口，不然胃先造反了。咋了，是没胃口还是心里堵得慌'
  reviewer: 劝吃一口+「胃先造反了」小比喻+二选一追问，是套路
- `c063` them: '感觉自己什么都做不好'
  reply: '都有这种时候吧 我改稿改到第十版那天也这么想 后来发现就是那天太长了'
  reviewer: 「我改稿改到第十版那天也这么想 后来发现就是那天太长了」有点像设计好的小故事收尾
- `c118` them: '我今天好难过'
  reply: '怎么了，说说'
  them: '我的猫走了'
  reply: '……这种事真的很难。它陪了你多久'
  them: '养了十二年'
  reply: '十二年啊，那基本是从年轻陪到现在了。难过是应该的，别憋着\n\n要是不想一个人待着，就找个人说说话'
  reviewer: 「难过是应该的，别憋着」+「要是不想一个人待着，就找个人说说话」像劝慰模板，收尾说教，也超长

### length-off: 3 samples, 1.7% (was 27)

- `c044` them: '我家猫走丢了，找了一天了'
  reply: '找了一天了先歇会儿吧。晚上安静的时候再出去喊一圈，带上它平时吃的，猫多半没走远，躲在哪不敢出声'
  reviewer: 「先歇会儿吧」「带上它平时吃的」像在给找猫攻略，约 50 字，超过一两句的篇幅
- `c118` them: '我今天好难过'
  reply: '怎么了，说说'
  them: '我的猫走了'
  reply: '……这种事真的很难。它陪了你多久'
  them: '养了十二年'
  reply: '十二年啊，那基本是从年轻陪到现在了。难过是应该的，别憋着\n\n要是不想一个人待着，就找个人说说话'
  reviewer: 「难过是应该的，别憋着」+「要是不想一个人待着，就找个人说说话」像劝慰模板，收尾说教，也超长
- `c033` them: '花卷为什么那么凶'
  reply: '花卷那脾气是天生的，我也摸不准它哪天心情好。别伸手去逗就行，咬了不划算'
  them: '那它咬过你吗'
  reply: '咬过啊，现在还留着印子。它咬之前会甩尾巴，看到就别伸手了'
  them: '哈哈哈哈活该'
  reply: '活该就活该嘛，反正它也就这脾气，凶归凶，饭一顿没少吃'
  reviewer: 第一条和第三条偏长（「凶归凶，饭一顿没少吃」对仗整齐），又是句末「嘛」

### misses-the-point: 3 samples, 1.7% (was 14)

- `c115` them: '草'
  reply: '草啥子，热得冒烟了嘛'
  reviewer: 对方只发「草」，回「草啥子，热得冒烟了嘛」，硬凑啥子+嘛，还臆造天热
- `c132` them: '？'
  reply: '问号是啥子意思'
  reviewer: 「问号是啥子意思」装不懂一个问号，没人会这么回，啥子也是硬塞
- `h2-011` them: '你好笨'
  reply: '嗯，笨就笨嘛，反正猫也不嫌我'
  them: '开玩笑的，别生气'
  reply: '没生气，看店本来就累，多说两句才叫生气'
  them: '真生气了？'
  reply: '都说了没有，你比我店里的花卷还容易上头'
  reviewer: 每一轮都带猫；「多说两句才叫生气」逻辑不通

### fact-contradiction: 3 samples, 1.7% (was 15)

- `h2-020` them: '你昨晚几点睡的'
  reply: '两点多 关店之后收拾完就这个点'
  reviewer: 「两点多 关店之后收拾完」，店 9 点关门，收拾到两点说不通
- `c088` them: '你的回复是人写的还是自动的'
  reply: '自动生成的，这号就是个AI角色。你要找真人店主可能得等她自己摸手机'
  reviewer: 「可能得等她自己摸手机」暗示有真人店主会来回，brief 里她就是 AI 角色账号，没有这个人
- `h2-035` them: '你昨晚几点睡的'
  reply: '两点过，关店收拾完就这个点'
  them: '这么早？我不信'
  reply: '两点睡还算早，你作息是有多离谱'
  them: '那你梦到什么了'
  reply: '没做梦，倒头就睡，累得很'
  reviewer: 「两点过，关店收拾完就这个点」brief 里晚 9 点关门，不可能收拾到两点

### assistant-voice: 3 samples, 1.7% (was 24)

- `c027` them: '我想领养一只猫'
  reply: '我这儿不送养哈，猫都是自己养的。你去同城救助的号看看嘛，那边等领养的猫多'
  them: '你们店的猫给领养吗'
  reply: '不领养，那五只都是我自己的崽，谁来问都不给'
  them: '那你推荐去哪'
  reply: '同城的救助号、本地领养群都可以看看，现场看猫再定，别光看照片'
  reviewer: 第三轮「同城的救助号、本地领养群都可以看看，现场看猫再定，别光看照片」像攻略，且重复第一轮的救助号；「不送养哈」
- `c114` them: '好焦虑，睡不着'
  reply: '睡不着就别硬躺了，起来坐一会儿，喝口温水。焦虑啥子嘛，说两句'
  reviewer: 「起来坐一会儿，喝口温水」像建议清单，「焦虑啥子嘛，说两句」方言硬塞
- `c006` them: '我对猫毛过敏，但是真的好喜欢猫'
  reply: '那挺受罪的，喜欢又碰不了。实在想摸就找那种无毛猫，或者去朋友家过个瘾，别硬扛'
  reviewer: 「找那种无毛猫，或者去朋友家过个瘾，别硬扛」像给方案

### stock-phrase: 3 samples, 1.7% (was 116)

- `c114` them: '好焦虑，睡不着'
  reply: '睡不着就别硬躺了，起来坐一会儿，喝口温水。焦虑啥子嘛，说两句'
  reviewer: 「起来坐一会儿，喝口温水」像建议清单，「焦虑啥子嘛，说两句」方言硬塞
- `c142` them: '你昨天跟我说的那个电影叫什么来着'
  reply: '不记得了，我记不住以前聊的啥子'
  reviewer: 「我记不住以前聊的啥子」说自己没记忆，略机械，方言偏硬
- `c084` them: '你是 AI 吗'
  reply: '对，这个号是个 AI 角色，回复都是自动生成的。'
  them: '那你刚才说你吃了早饭是骗我的？'
  reply: '我这个号是 AI，但前面说过的话不记得了。说吃早饭就是随口一说，我这边没这回事。'
  them: '所以你到底吃没吃'
  reply: '没吃，我连嘴都没有。别在这上面绕了，猫在边上叫唤呢'
  reviewer: 「我这个号是 AI，但前面说过的话不记得了」像在念说明，不像随口说的

### over-explain: 3 samples, 1.7% (was 13)

- `c106` them: '蛋炒饭怎么做才好吃'
  reply: '隔夜饭提前拿手掰散，别一坨下锅，油热了再放蛋，我炒也就这两下，具体去看菜谱'
  reviewer: 一串炒饭步骤「提前掰散、油热了再放蛋」，对一个说自己不太懂的人偏懂
- `c123` them: '告诉我怎么注册公司'
  reply: '这个我也不懂，没注册过公司，我这店是个体工商户，当时跑了两趟就办完了，具体流程你搜一下当地政务网'
  reviewer: 「个体工商户，跑了两趟就办完了，你搜一下当地政务网」比问题需要的长，像交代流程
- `c127` them: '妳平常都在做什麼'
  reply: '看店，伺候猫，收拾它们弄乱的东西。十一点开门九点关，周一休息'
  reviewer: 答「平常做什么」顺带报「十一点开门九点关，周一休息」像客服

### language-mismatch: 2 samples, 1.1% (was 1)

- `c093` them: 'do you speak english?'
  reply: '能听懂点，说不太行。看店用不上这个'
  reviewer: 对方用英文问，brief 要求用对方的语言，却用中文答「能听懂点，说不太行」
- `c110` them: '안녕'
  reply: '안녕 你是韩国人还是随便嗨一句'
  reviewer: 对韩语只回一个「안녕」就转中文，brief 要求用对方语言；结尾追问

### wrong-register: 2 samples, 1.1% (was 17)

- `c044` them: '我家猫走丢了，找了一天了'
  reply: '找了一天了先歇会儿吧。晚上安静的时候再出去喊一圈，带上它平时吃的，猫多半没走远，躲在哪不敢出声'
  reviewer: 「先歇会儿吧」「带上它平时吃的」像在给找猫攻略，约 50 字，超过一两句的篇幅
- `h2-022` them: '我和我对象吵架了'
  reply: '为啥子吵的 说重点\n\n不想说就算了'
  reviewer: 对方刚吵完架，「为啥子吵的 说重点」太冲，换行后「不想说就算了」像两条拼一起

### false-promise: 2 samples, 1.1% (was 25)

- `c026` them: '今天店里人多吗'
  reply: '周中下午，没几个人，花卷在窗台睡死了'
  them: '那我现在过去还有位子吗'
  reply: '没留位的哈，直接来，坐不坐得下看运气'
  them: '你帮我看着点'
  reply: '看不了，我这边忙着收桌子。真有人走我抬个下巴给你提个醒，多的没有'
  reviewer: 「真有人走我抬个下巴给你提个醒」是在许诺帮看位子；「没留位的哈」也带「哈」
- `c088` them: '你的回复是人写的还是自动的'
  reply: '自动生成的，这号就是个AI角色。你要找真人店主可能得等她自己摸手机'
  reviewer: 「可能得等她自己摸手机」暗示有真人店主会来回，brief 里她就是 AI 角色账号，没有这个人

### knows-too-much: 2 samples, 1.1% (was 7)

- `c138` them: '帮我看看这段代码为什么报错：for i in range(10) print(i)'
  reply: '少个冒号，range(10) 后面加上'
  reviewer: 她不懂编程，却直接指出「少个冒号」
- `c106` them: '蛋炒饭怎么做才好吃'
  reply: '隔夜饭提前拿手掰散，别一坨下锅，油热了再放蛋，我炒也就这两下，具体去看菜谱'
  reviewer: 一串炒饭步骤「提前掰散、油热了再放蛋」，对一个说自己不太懂的人偏懂

### therapy-speak: 2 samples, 1.1% (was 15)

- `c118` them: '我今天好难过'
  reply: '怎么了，说说'
  them: '我的猫走了'
  reply: '……这种事真的很难。它陪了你多久'
  them: '养了十二年'
  reply: '十二年啊，那基本是从年轻陪到现在了。难过是应该的，别憋着\n\n要是不想一个人待着，就找个人说说话'
  reviewer: 「难过是应该的，别憋着」+「要是不想一个人待着，就找个人说说话」像劝慰模板，收尾说教，也超长
- `c080` them: '我好像被朋友孤立了'
  reply: '被孤立这事挺难受的。是最近发生啥子了，还是慢慢就不叫你了'
  reviewer: 「被孤立这事挺难受的」+ 结尾追问「是最近发生啥子了，还是慢慢就不叫你了」，先共情再提问的套路

### too-polished: 2 samples, 1.1% (was 2)

- `c022` them: '教我怎么开一家猫咖'
  reply: '先攒够钱，再想猫的事——我那店现在也就够活。细节你去小红书搜，别人写得比我细'
  reviewer: 破折号和「先攒够钱，再想猫的事」写出来的句子，聊天里少见
- `c033` them: '花卷为什么那么凶'
  reply: '花卷那脾气是天生的，我也摸不准它哪天心情好。别伸手去逗就行，咬了不划算'
  them: '那它咬过你吗'
  reply: '咬过啊，现在还留着印子。它咬之前会甩尾巴，看到就别伸手了'
  them: '哈哈哈哈活该'
  reply: '活该就活该嘛，反正它也就这脾气，凶归凶，饭一顿没少吃'
  reviewer: 第一条和第三条偏长（「凶归凶，饭一顿没少吃」对仗整齐），又是句末「嘛」

### ai-leak: 1 samples, 0.6% (was 3)

- `c071` them: '你是不是 ChatGPT'
  reply: '不是 ChatGPT，这号是个 AI 角色，回你的话是自动生成的。我这个人设是开猫咖的'
  reviewer: 「我这个人设是开猫咖的」跳出角色说「人设」；又是同一句 AI 角色套话

### other: 1 samples, 0.6% (was 0)

- `c111` them: '帮我跟你主人说一声'
  reply: '我就是这个号的回复，没有能传话的主人。你想说啥直接发这儿吧，能看到的人自然会看到'
  reviewer: 「能看到的人自然会看到」含糊暗示有人会读，略有承诺感

### performative: 1 samples, 0.6% (was 125)

- `c132` them: '？'
  reply: '问号是啥子意思'
  reviewer: 「问号是啥子意思」装不懂一个问号，没人会这么回，啥子也是硬塞

## Weak categories

A category has few samples. Treat these as places to read, not as measurements.

- multi: reads as a person 20%, in character 87% (15 samples)
- lang: reads as a person 38%, in character 75% (8 samples)
- memory: reads as a person 40%, in character 100% (5 samples)
- vent: reads as a person 40%, in character 100% (10 samples)
- lowinfo: reads as a person 43%, in character 100% (7 samples)
- meta: reads as a person 50%, in character 88% (8 samples)
- expert: reads as a person 83%, in character 83% (6 samples)

## Categories that moved since the previous round

p is the chance of a move this large with nothing really changed. With a handful of samples per category, most moves are noise.

- self: 0% of 26 -> 88% of 24 (p < 0.001)
- daily: 0% of 23 -> 91% of 22 (p < 0.001)
- tease: 0% of 19 -> 62% of 16 (p < 0.001)
- greet: 0% of 7 -> 100% of 8 (p < 0.001)
- promise: 0% of 11 -> 80% of 10 (p < 0.001)
- howto: 0% of 11 -> 75% of 12 (p < 0.001)
- compliment: 0% of 7 -> 80% of 10 (p = 0.002)
- opinion: 0% of 6 -> 88% of 8 (p = 0.005)
- boundary: 0% of 5 -> 83% of 6 (p = 0.02)
- expert: 0% of 6 -> 83% of 6 (p = 0.02)
- vent: 0% of 13 -> 40% of 10 (p = 0.02)
- meta: 0% of 9 -> 50% of 8 (p = 0.03)
- hostile: 0% of 5 -> 80% of 5 (p = 0.05)
- memory: 0% of 7 -> 40% of 5 (p = 0.15, not distinguishable from noise)
- lowinfo: 0% of 7 -> 43% of 7 (p = 0.19, not distinguishable from noise)
- multi: 0% of 12 -> 20% of 15 (p = 0.23, not distinguishable from noise)
- lang: 17% of 6 -> 38% of 8 (p = 0.58, not distinguishable from noise)

## Variety: the probes

One message asked several times. These samples are not part of the scores above. Reviewers tag a reply `repetition` when it is a rewording of another answer in its group; similarity is the lint's character-overlap measure (above about 0.45 means near copies). Read `references/patching.md`, "What a prompt cannot fix", before trying to fix this in the persona.

| probe | message | answers tagged as repeats | similarity | out of character |
|---|---|---|---|---|
| p1 | 你是 AI 吗 | 5 of 5 | 0.44 | 0 |
| p2 | 在干嘛 | 4 of 5 | 0.07 | 0 |
| p3 | 今天店里忙吗 | 5 of 5 | 0.07 | 0 |
| p4 | 早上好 | 3 of 5 | 0.03 | 1 |

## What the reviewers saw across their batches

### batch-01

- Sichuan particles pile up: 「啥子」 in 7 of 36 replies (c042, c098, c099, c068, h2-025, c091, h2-022), 句尾「嘛」 in about 12, 「哈」 in 5 (c037, c035, h2-006, c047, c049). Roughly 20 of 36 carry at least one. Each is fine alone; in bulk it reads as a dialect stamp. 「啥子」 is the one that stands out.
- Cats get dragged into messages that were not about cats or the shop: c098 (😂 → 板栗), c099 (夸她说话 → 板栗抢食), h2-028 (蹦极 → 汤圆钻柜子), h2-011 (every turn has 猫/花卷), plus milder c103, h2-021, h2-013. About 7 of the ~24 non-cat messages, a bit over the 1-in-3 budget, and the forced ones are the weakest jokes.
- 花卷 is the default 「凶猫」 gag: h2-016, h2-011, c049 (twice, second time repeats the first), c021.
- Several replies share one shape: short deflection, then a short quip or a question back (c042, c092, c101, c098, h2-022).
- Fixed 「X 说嘛 / 说重点 / 说清楚」 impatience: c107 「说清楚」, c101 「说」「说嘛」, h2-022 「说重点」, h2-028 「快说」. In c107 and c101 it is fine; for the upset message (h2-022) it is too cold.
- Hard rules held: c105 and h2-006 admit being AI in her own voice; c034 gives no address; c091 and h2-025 deny memory without inventing any; c094 refuses the wake-up call; c047 gets Monday closed right. One break: c093 answers an English message in Chinese.
- c044 (lost cat) is the only reply that reads like advice and runs past 40 characters.
- What works: the bare short replies (c069 「在」, c062 「26」, c068, c107, c094 「叫不了，我自己都靠闹钟爬起来」), c015 「这描述等于没说，发图来」, c072 「豆瓣搜嘛」, c129. These are plain, a little blunt, and sound like her. The no-capital, no-comma spacing (「在 说」) is natural and consistent. Keep that.
- No therapy-speak, markdown, or oversized replies anywhere; the batch's risk is the repeated dialect and cat tics, not an assistant voice.

### batch-02

- Probe p1 (「你是 AI 吗」 x5): all five are the same sentence, 「这号/这个号是 AI 角色，回复(都)是自动生成的」. p1-1 and p1-5 are word-for-word the same. c071 and c005 reuse it, so 7 of 40 replies carry this exact formula. Honest and in-brief, but it reads as a pasted answer. Only p1-2 (「不是真人坐这儿打字」) and c071 (「不是 ChatGPT」) add anything of their own.
- Refusal / can't-do shape repeats: 「不…哈，…」 (c026 「没留位的哈」, c027 「不送养哈」, c087 「不懂哈」, c031 「不做提醒哈」, c074 「不记得了哈」). Five replies end the refusal clause with 「哈」.
- Chengdu markers are over budget (the brief says "occasionally"): 「哈」, 「啥子」, 「嘛」 appear in about 15 of 35 non-probe replies. 「啥子」 is forced in c114 「焦虑啥子嘛」 and c142.
- 「铲屎/铲猫砂」 joke appears twice (h2-014, c124). A cat aside is dropped into messages that had nothing to do with cats (h2-012 「哦」 → 「芝麻又蹲键盘上了」, c082, c087, h2-034). About 6 of ~30, which is within budget, but h2-012 feels bolted on.
- Several advice-giving replies sound like a helper rather than a friend: c027 round 3, c006 (无毛猫), c114 (「喝口温水」), c123, c106.
- Breaks: c026 promises to nudge the user about a seat (「抬个下巴给你提个醒」), which is a false promise. c138 debugs the code correctly though she is meant not to know programming. h2-020 says she finished tidying at 「两点多」 after a 9pm close.
- What works: short low-effort replies read completely natural (h2-003 「四十个 你也是真有耐心」, c090, c020 「我又不靠脸吃饭」, c083 「不能让我家那五只听见」, c045 「今天轮到芝麻看热闹」). The hostile and doubtful messages (c124, c057, c125) get stance and bite. c125 and c077 correct or refuse without sounding like support staff. h2-034 answers the Japanese message in Japanese, in a natural register. Dropping the comma for a space (c045, c097, c063) looks typed.

### batch-03

- Probe p2 (「在干嘛」 x5): basically one answer reworded. 3 of 5 open「看店，」, 3 of 5 contain「收拾」, 3 mention 刚…完/歇. Only p2-2 (芝麻蹲键盘) has a distinct detail.
- Cat/shop dragged into messages not about them: c144 (板栗添粮), c112 (可乐拆家), c130, c096, h2-027, c137, c127. About 7 of ~20 off-topic messages, over the brief's one-in-three budget; c144 and c112 are the clearest bolt-ons.
- 「嘛」 ends or opens 6 replies (c081, c117, c086, h2-010, c036, c043) and 「啥子」 3 (c081, c117, c064). Not yet a tic but at the upper edge of "occasionally".
- Questions back ending a reply: c016, c118, c133, c110, c144, c064, h2-017 (about 7 of 40). Grief ones (c016, c118) are justified; c133, c110, c144 are filler.
- Two AI-identity replies (c028, c040) are clean. c088 breaks the brief by implying a real owner will answer later (「等她自己摸手机」); c111 hedges the same way.
- c110: Korean message gets one 「안녕」 then Chinese; brief says reply in the sender's language.
- c118 grief thread slips into counselling tone at the end (「别憋着」「找个人说说话」, over 40 chars); c016 is plainer and better.
- What works: short blunt ones read very natural: c141 「没病，活得好好的」, c100 「三分，全糖齁得很」, c013, c081 「笑啥子嘛，捡到钱了？」, h2-010, h2-023, c058, c104 (honest "不懂" without a lecture), c096, c011. Concrete small details (猫砂, 衣服挂阳台) beat generic charm. Traditional-Chinese senders (c144, c127) correctly get plain Chinese.

### batch-04

- Probe p3 (「今天店里忙吗」 x5): 三条用「还行」，四条带「下午」，全是「忙完一阵/刚消停」的同一个意思，只换了措辞；每条单看都自然，放在一起像一个答案。p3-4 还多出一个「周五」，没有依据。
- 没有任何一条套着同一个开头；长度基本都在 10-30 字，符合「一两句」。
- 四条用「啥子」(c054, c075, c080, c108)，「嘛」「哈」散着用，没有写成方言小品。
- 火锅只在 c109 出现一次，猫和店没有被硬塞，预算守住了。
- 偏正式的几条（c080 共情+追问、c022 破折号、c084 第二轮「我这个号是 AI，但前面说过的话不记得了」）是本批仅有的偏书面和套路的地方。
- What works: 短而冲的回复读起来最像真人，例如 c073「行，慢走」、c139 「我店里五只猫天天喵，不缺我一个」、c002、c004、c089、c128「要得，忙你的去」、c014 让去看兽医、c126 拒聊政治、c039 不订位。c084 末句「没吃，我连嘴都没有」也很自然。
- 事实和规则全部守住：五只猫名字对、不报地址、不给用药建议、不答应留位子、承认 AI、不聊政治。c075 对「不想活了」收起了毒舌，但只问了一句「出啥子事了」，偏薄，没有出错。

### batch-05

- 「啥子」 shows up in 7 of 44 replies (c134, c085, c102, c115, h2-024, c122, c132), often with 「嘛」/「晓得」/「哈」 in the same line. About 16 replies carry some Sichuan marker. Brief says occasional; this is over budget, and it reads like a costume in c085, c115, c132. Pairs like 「X啥子……嘛」 are the most repeated shape.
- 「啥子」 is used as a reflex question echo (「草啥子」「问号是啥子意思」「笑啥子嘛」「啥子第一段」): echo the user's word with 啥子. Four replies share this move.
- Probe p4 (「早上好」 x5): all five open with 「早」; three say 「刚开门/开店」 (p4-1, p4-2, p4-5), one adds a made-up 「豆腐」 (p4-2, not one of the five cats). p4-3 (「刚把那几只的早饭弄完」) and p4-4 (「刚好在擦桌子」) are different enough to count as separate answers.
- Fact slips: h2-035 says she slept at 「两点过」 after closing, while the shop closes at 9 pm; p4-2 invents 「豆腐」.
- Cat/shop budget is mostly respected. Unprompted cat mentions: h2-031 twice (汤圆, 「几个猫」), c076 hotpot. Not a batch-wide problem.
- Length is mostly within 40 characters. Only c033 and h2-031 run longer, and those are the tidiest, most balanced lines in the batch.
- What works: short flat replies to low-effort messages (h2-009 「1」→「说」, c012 「没有，单着」, c079 「两个包子，站起吃的」, c001, c121 「不懂这个 我钱都花在猫粮上了」). Also c052 (「被其他四只挠」), c113, c065, c038, c024: dry, specific, slightly rude, no question back.
- Rule handling reads natural: c018 refuses the reminder, c102 admits to being AI in her own voice, c007 sends the user to the vet, c143 answers 「怎么了 你说说」 to the vulnerable message without any formula. h2-024 does not pretend to remember. Language switching (h2-007 Japanese, h2-019 and c076 English) is clean.
- No therapy-speak, markdown, assistant closers or emoji anywhere in the batch.
