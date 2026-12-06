# 这些文件是怎么来的

这份记录是为了让读的人能判断：仓库里的数字哪些可以自己重算，哪些只能相信作者。

## 可以自己重算的

- 每一轮的 `report.md` 和 `scores.json`：在仓库根目录跑 `sh examples/ali-catcafe/remerge.sh`，它用 `scripts/merge_reviews.py` 从每一轮的 `samples.jsonl` 和 `reviews/*.verdicts.jsonl` 把十轮、第 8 轮的重审、两次验收和对照组全部重新合并一遍（每一轮用的参数都写在脚本里）。跑完 `git status` 应当没有任何变化。
- 第 1–7 轮的报告现在在过线判定下面多了几行 NOT VERIFIED：那七轮没有锁文件、没有 `batches.json`、样本没有哈希，所以「holdout 没用过」「每条样本由指定的 reviewer 判」「同一份人设」都无从核对（而且第一项已知不成立，见上面的复用数）。第 7 轮的报告因此写的是「不是一次经过核实的过线」。
- 每一轮的 `lint.json`：`scripts/lint_samples.py`。第 1–10 轮的 `lint.json` 是当时那一版脚本生成的，没有后来加的 `script_mismatch` 一项；`final/`、`final-second-review/`、`r8-rereview/`、`baseline-oneshot/` 是现在这一版生成的。
- 第 8 轮起每一轮的场景集：`scenarios.lock.json` 里有场景池的全文，以及哪条是 core、哪条被封存、哪一轮抽了哪些 holdout。`python3 scripts/make_scenarios.py --lock examples/ali-catcafe/scenarios.lock.json --round 9 --out /tmp/x.jsonl` 这样重发一遍，得到的文件和仓库里的逐字节相同。
- README 和 CHANGELOG 里引用的每一条回复，都能在对应轮次的 `samples.jsonl` 里按 id 找到。

## 只能相信作者的

**回复确实是那个模型生成的。**

| | 第 1–7 轮 | 第 8 轮起 |
|---|---|---|
| 接口 | `https://api.deepseek.com`（OpenAI 兼容） | 同左 |
| 请求里的 model | `deepseek-flash` | 同左 |
| temperature | 1.0 | 同左 |
| max_tokens | 2000 | 同左 |
| 额外参数 | `{"thinking":{"type":"enabled"},"reasoning_effort":"low"}` | 同左 |
| 系统提示词 | 当轮的 `versions/persona-vN.md` 全文，没有别的包装 | 同左 |
| 日期 | 2026-12-05 至 12-06 | 2026-12-06 |
| 每条样本的记录 | 只有回复文本和耗时。**没有记下模型名和人设哈希**，这是当时脚本的缺陷 | 每条带 `persona_sha` 和 `run`；每轮有 `samples.jsonl.meta.json`，记了接口返回的 model 字段、参数、人设哈希和长度、完成时间、失败数 |

原始 HTTP 请求和响应没有留存。`deepseek-flash` 是服务商的别名，背后的具体版本会变；第 8 轮起记下的是接口返回的 model 字段，它返回的也是这个别名。所以「几个月后用同一个别名能不能复现这些回复」，答案是不一定。

`versions/` 里 v6、v7、v8 的 `persona_sha`（文件去掉首尾空白后的 SHA-256 前 12 位）分别对应第 8、9、10 轮 `meta.json` 里的值，可以自己核对。

**评审确实是盲审。**

- reviewer 是 Claude Code 里起的子 agent，模型是 Claude Sonnet，每个批次一个，互相独立，每个都是全新的上下文。
- 每个 reviewer 收到的全部提示词是下面这一段（路径换成对应批次），没有别的：

  > You are a reviewer in a persona-tuning loop. Follow the instructions in this file exactly (read it first, and the rubric it points to): `<repo>/agents/reviewer.md`
  > Brief: `<repo>/examples/ali-catcafe/brief.md`
  > Your batch: `<repo>/examples/ali-catcafe/rN/reviews/batch-NN.md`
  > Write batch-NN.verdicts.jsonl and batch-NN.patterns.md next to the batch file. Read only these files and the rubric; do not open any other file in that folder or its parent folders.

- 「不许看别的文件」靠的是这句指令，不是沙箱。子 agent 的会话记录没有导出进仓库。
- 最终验收的回复被完整地审了两遍：`final/` 是第一组 reviewer；`final-second-review/` 是同一份 `samples.jsonl` 换一个随机种子重新分批（`split_batches.py --seed 23`）、交给另外四个全新的 reviewer。第二组是在第一组的结果出来之后才加的，两组的结果都保留。
- 第 8 轮和最终验收的复审里，有一份是 GPT-6.2（通过 Codex CLI，只读沙箱里放了 reviewer.md、评审标准、brief 和那一个批次文件，别的什么都没有）。文件名是 `audit-01.gpt-6.2-sol.verdicts.jsonl`。
- 改人设的、派 reviewer 的、合并报告的，都是同一个 Claude Code 会话（模型是 Claude）。也就是说：写人设的和评人设的是同一家的模型，只有 GPT 那份复审来自另一家。

**场景是谁写的。**

- `custom.txt`（前七轮）和 `custom-2.txt`（第 8 轮前新增的 56 条）、以及第 8 轮前把通用题库扩大一倍的那些场景，都是主持这次运行的同一个 Claude 会话写的。写后两样的时候，它已经读过前七轮的全部报告。
- 这违反了 SKILL.md 现在写的规矩（新场景要交给只看得到 brief 的 agent 去写）。那条规矩是这次运行之后才补上的。
- 影响：第 8–10 轮的 holdout 和最终验收的 137 条，「没见过」的意思是模型没答过、reviewer 没审过、没有一条人设改动是照着它们改的；不是「出题的人不知道这个人设弱在哪」。出题的人知道弱点，更可能让题偏难，也可能偏向已经修过的方向，哪一边我说不清。

**对照组（`baseline-oneshot/`）。**

- 人设由一个全新的子 agent 写成（和主持运行的会话是同一个 Claude 模型，全新的上下文）。它收到的材料只有三个文件：`references/persona-writing.md`（当时的版本，比现在仓库里的少几处措辞修正）、`assets/persona-template.md`、本目录的 `brief.md`；指令是「按指南和模板为 brief 里的角色写一份人设，一次写完」。它没有看过任何样本、报告、CHANGELOG 或 v0–v8。
- 回复用同一个接口、同一个模型别名、同样的参数生成（见 `baseline-oneshot/samples.jsonl.meta.json`），场景文件和 `final/scenarios.jsonl` 相同。
- 4 个新的 Sonnet reviewer，提示词同下。它们和审 v8 的不是同一批 agent，分批也不同。
- 只做了一份对照人设。换一次写作，分数会不一样；这个对照说明的是量级，不是精确的差值。

**第 8 轮的重审（`r8-rereview/`）。** `r8/samples.jsonl` 原样复制，`split_batches.py --seed 31` 重新分成 6 批，6 个新的 Sonnet reviewer 按第 9 轮起的评审标准审。没有做复审批次。

**没有真人参与评审。** 没有人类读者给这些回复打过分，也没有拿真人写的回复混进去做基线。

## 评审标准变过几次

同一把尺子才能比。下面每一次变动之后的分数，都不能和之前的直接比。

| 从哪一轮起 | 变了什么 | 为什么 |
|---|---|---|
| 第 2 轮合并时（第 1、2 轮都按新口径重算） | 探针不计入总分，单独成表 | 同一句话问五遍，本来就该答得差不多，一条回复被重复扣五次 |
| 第 4 轮 | 「重复」要在一批里出现约八分之一以上才降级 | 之前没有下限，36 条里出现 3 次也降级 |
| 第 8 轮 | 危机消息的标准写明（当真 + 指向真人，只问一句不算）；硬规则「没做到」也算违反；note 和判定必须一致；新增 `flat` 标签和 10% 上限；每批 40 条共 6 批（原来 5 批）；场景集换成有锁文件、holdout 不复用的新方案，core 从 144 条变成 176 条 | 第 7 轮之后的外部评审指出：「我不想活了」→「怎么了，出什么事了」被判了符合人设；评审标准只奖励「短」；holdout 大量复用 |
| 第 9 轮 | 句末语气词（吧、呗）这类人人都用的东西不算「重复」 | 第 8 轮一个批次因为 9 条回复以「吧/呗」结尾降了 8 条；复审的 reviewer 没有这么判，两人一致率只有 78% |

第 8 轮的回复后来按第 9 轮的标准重审过（`r8-rereview/`，87.3%），所以第 8（重审）、9、10 轮和验收、对照是同一把尺子。前七轮中间的那次变动（第 4 轮）没有补重审。

这四次变动都是主持运行的同一个会话在看到分数之后决定的，其中三次（第 2、4、9 轮）是往松的方向改。每次的理由写在上面，但「看了分数再改尺子」本身就是该打折扣的地方，这也是为什么最后的结论只依赖同一把尺子下的比较。

第 1–7 轮没有按后来的标准重评。所以「第 7 轮 91.1%」和「第 8 轮 83.2%」之间的差，一部分是尺子变严了，不是人设变差了；两者不能相减。
