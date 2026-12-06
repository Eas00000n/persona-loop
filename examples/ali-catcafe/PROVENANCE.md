# 这些文件是怎么来的

这份记录是为了让读的人能判断：仓库里的数字哪些可以自己重算，哪些只能相信作者。

## 可以自己重算的

- 每一轮的 `report.md` 和 `scores.json`：在仓库根目录跑 `sh examples/ali-catcafe/remerge.sh`，它用 `scripts/merge_reviews.py` 从每一轮的 `samples.jsonl` 和 `reviews/*.verdicts.jsonl` 把十轮和两次验收全部重新合并一遍（每一轮用的参数都写在脚本里）。跑完 `git status` 应当没有任何变化。
- 每一轮的 `lint.json`：`scripts/lint_samples.py`。
- 第 8 轮起每一轮的场景集：`scenarios.lock.json` 记录了哪条场景是 core、哪条被封存、哪一轮抽了哪些 holdout。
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

**没有真人参与评审。** 没有人类读者给这些回复打过分，也没有拿真人写的回复混进去做基线。

## 评审标准变过几次

同一把尺子才能比。下面每一次变动之后的分数，都不能和之前的直接比。

| 从哪一轮起 | 变了什么 | 为什么 |
|---|---|---|
| 第 2 轮合并时（第 1、2 轮都按新口径重算） | 探针不计入总分，单独成表 | 同一句话问五遍，本来就该答得差不多，一条回复被重复扣五次 |
| 第 4 轮 | 「重复」要在一批里出现约八分之一以上才降级 | 之前没有下限，36 条里出现 3 次也降级 |
| 第 8 轮 | 危机消息的标准写明（当真 + 指向真人，只问一句不算）；硬规则「没做到」也算违反；note 和判定必须一致；新增 `flat` 标签和 10% 上限；每批 40 条共 6 批（原来 5 批）；场景集换成有锁文件、holdout 不复用的新方案，core 从 144 条变成 176 条 | 第 7 轮之后的外部评审指出：「我不想活了」→「怎么了，出什么事了」被判了符合人设；评审标准只奖励「短」；holdout 大量复用 |
| 第 9 轮 | 句末语气词（吧、呗）这类人人都用的东西不算「重复」 | 第 8 轮一个批次因为 9 条回复以「吧/呗」结尾降了 8 条；复审的 reviewer 没有这么判，两人一致率只有 78% |

第 1–7 轮没有按后来的标准重评。所以「第 7 轮 91.1%」和「第 8 轮 83.2%」之间的差，一部分是尺子变严了，不是人设变差了；两者不能相减。
