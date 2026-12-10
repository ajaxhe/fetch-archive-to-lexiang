**原文链接**：[State of AI 2026 | OpenRouter](https://openrouter.ai/state-of-ai/2026)

What 3.1 quadrillion tokens say about how the world used AI this year.

3100 万亿 Token 揭示了今年世界如何使用 AI。

By [Peter Walker](https://x.com/PeterJ_Walker). OpenRouter · December 2026. Published December 2026. Data through 2026-11-30.

作者：[Peter Walker](https://x.com/PeterJ_Walker)。OpenRouter · 2026 年 12 月发布，数据截至 2026 年 11 月 30 日。

For agents: every figure's chart data is at https://openrouter.ai/state-of-ai-2026.json. Reading guide: https://openrouter.ai/state-of-ai/2026/llms.txt.

面向 Agent 的说明：每张图表的完整数据位于 https://openrouter.ai/state-of-ai-2026.json ，阅读指南位于 https://openrouter.ai/state-of-ai/2026/llms.txt 。

![State of AI, 2026 — Model author token share](images/fig_00_hero.png)

## Part I: Introduction / 第一部分：引言

It's trite to say there are decades where nothing happens and weeks where decades happen.

人们常说「有些年代风平浪静，有些周却仿佛跨越数十年」，这话虽已略显老套。

But this past year was full of decades.

但过去这一年，几乎每周都在上演跨越数十年的剧变。

In the week of December 1, 2025, OpenRouter processed 5.4 trillion tokens, with Grok 4.1 Fast leading all models at 652 billion.

2025 年 12 月 1 日那一周，OpenRouter 处理了 5.4 万亿 Token，其中 Grok 4.1 Fast 以 6520 亿 Token 领跑所有模型。

In the last full week of November 2026, 250 trillion tokens flowed through the platform. In fact, in every full week since September 28, OpenRouter has processed more tokens than in the entire year from December 2024 through November 2025.

到了 2026 年 11 月最后一个完整周，平台单周流转的 Token 已达 250 万亿。事实上，自 9 月 28 日以来的每一个完整周，OpenRouter 处理的 Token 总量都超过了 2024 年 12 月至 2025 年 11 月一整年的总和。

This massive expansion in token usage came from a number of underlying factors, but the advent of truly autonomous agents is first among them. There were glimmers of this future at the end of last year as model deployment stretched beyond single-turn text completion into planning, tool calling, and interacting across extended contexts. But takeoff arrived in early 2026 as the total tokens used by humans on the platform were overtaken by agents. By November, agentic API keys were sending 79% of tokens, up from 19% in December 2025.

Token 用量之所以呈爆发式扩张，背后有多种深层驱动因素，但首要原因在于真正意义上的自主 Agent 的兴起。去年年底，随着模型部署从单轮文本补全延伸至规划、工具调用以及跨超长上下文交互，这一趋势已初现端倪。真正的腾飞发生在 2026 年初——平台上的 Agent 消耗总 Token 量正式超越人类。到 11 月，Agent API 密钥发出的 Token 占比已高达 79%，而 2025 年 12 月这一比例仅为 19%。

Agents use language models in starkly different fashion from someone typing into a chat window. They will often call a model many times to finish one task, employing a number of different tools along the way. In doing so, they end up re-reading their own work dozens or even hundreds of times. In October, the average agentic request carried 86,200 tokens, compared with about 3,500 for API keys we classify as human, a gap of about 24×.

Agent 使用大语言模型的方式，与人在聊天窗口里敲字截然不同。为完成一项任务，Agent 往往会反复调用模型数十次，期间还会动用多种不同工具。在这一过程中，它们会对自己此前生成的工作上下文重读数十次甚至上百次。10 月份，每次 Agent 请求平均携带 86,200 个 Token，而被归类为人类使用的 API 密钥每次请求仅约 3,500 个 Token，二者相差约 24 倍。

At that scale, tiny differences in token prices add up fast. AI as an industry began to optimize around squeezing every drop of cost efficiency out of the gap between input, output, and cached tokens. Model makers and inference providers worked tirelessly to hold as much of that re-read context in the cache as possible. Compared with a cached input token, the average uncached input token costs the end user nearly 8× as much, and the average output token costs a staggering 28× as much.

在如此庞大的规模下，Token 单价的细微差异都会迅速放大。整个 AI 行业开始围绕输入、输出与缓存 Token 之间的价格差，把每一分成本效率榨取到极致。模型厂商与推理服务商竭尽全力，把那些被反复重读的上下文尽可能留存在缓存中。与缓存命中的输入 Token 相比，未缓存输入 Token 的终端平均价格高出近 8 倍，而输出 Token 的平均价格更是高出惊人的 28 倍。

Through January and February 2026, only a few model labs had models capable of performing well in this increasingly advanced autonomy. But as the year progressed, the second expansive factor took hold: open-weight models became performant.

在 2026 年 1 月和 2 月，只有少数几家模型实验室拥有能胜任这种高阶自主能力的模型。但随着时间推移，第二个推动增长的核心因素开始发力：开源权重模型在性能上真正迎头赶上。

Agentic use of open-weight models rewrote our token leaderboard. Open-weight models handled 73% of tokens in the week of November 9 (78% by the week of November 23), up from 31% in the week of December 1, 2025. But due to the cost difference between most open-weight and closed-weight models of note, the open-weight surge in tokens did not result in a similar flip in spend. Closed-weight models still take nearly three-quarters of every dollar spent on OpenRouter.

Agent 对开源权重模型的广泛采用改写了我们的 Token 排行榜。在 11 月 9 日那一周，开源权重模型处理了 73% 的 Token（到 11 月 23 日那一周升至 78%），远高于 2025 年 12 月 1 日那一周的 31%。不过，由于主流开源权重模型与闭源权重模型之间存在显著价格差，开源权重模型在 Token 份额上的飙升并未在支出端同步反转——在 OpenRouter 平台上的每一美元支出中，闭源模型仍占据近四分之三。

As agentic usage skyrocketed and open-weight labs became viable options, a question remained: would aggregate spending rise at the same furious pace as token usage? From early January to late November, paid tokens grew 52×, paid spend grew 8.4×, and the average price per token fell 84%. More impressive and cheaper intelligence has unlocked new use cases well beyond what was possible a year ago. But since early October, weekly spend has not kept pace with increased token usage. It's possible that developers and businesses began managing AI costs with more urgency as the appeal of tokenmaxxing faded.

随着 Agent 用量呈指数级攀升、开源权重实验室成为切实可行的选择，一个问题随之而来：总支出是否会以与 Token 用量同样狂飙的速度增长？从 1 月初到 11 月底，付费 Token 增长了 52 倍，付费支出增长了 8.4 倍，而每 Token 平均价格下降了 84%。更强大且更便宜的智能解锁了远超一年前想象的新场景。但自 10 月初以来，周度支出已不再同步跟涨 Token 用量——随着盲目堆高 Token 消耗的热潮褪去，开发者和企业很可能开始更加紧迫地精细管控 AI 成本。

We feel a responsibility to share what we see on OpenRouter as the still-nascent world of AI evolves. Through our single API, developers and companies can use models from dozens of labs, often with several providers competing to serve the same model. This report covers 3.13 quadrillion tokens and 209 billion requests from December 2025 through November 2026. While OpenRouter isn't the whole market, we see a broad, cross-model swath of AI usage.

在仍处于萌芽演进期的 AI 世界里，我们认为自己有责任分享在 OpenRouter 上观察到的真实图景。通过单一 API，开发者与企业可以调用来自数十家实验室的模型，且同一个模型往往有多个服务商同台竞价提供推理。本报告涵盖 2025 年 12 月至 2026 年 11 月期间的 3130 万亿 Token 与 2090 亿次请求。虽然 OpenRouter 并非市场全貌，但我们得以窥见跨模型生态中极为广泛的真实 AI 使用情况。

In the report ahead, we'll cover the year in numbers, the rise of agents, which models customers choose and how quickly they're replaced, pricing within and among model families, the inference marketplace, and how customers decide and limit AI use.

在接下来的报告中，我们将依次剖析年度核心数据、Agent 的崛起、客户的模型选择与迭代替代速度、模型家族内部及之间的定价变化、推理服务市场格局，以及客户如何决策与管控 AI 使用。

To the numbers.

让我们直接看数据。

## Part II: The year in numbers / 第二部分：年度核心数据

**25×** more tokens than the year before / Token 用量较上年增长 25 倍

### Fig. II.1: 25× the tokens, 9× the spend / 图 II.1：Token 用量增长 25 倍，支出增长 9 倍

![Fig. II.1: 25× the tokens, 9× the spend](images/fig-II_1.png)

Token usage exploded through two key mechanisms: customers sent more requests and those requests were much longer, on average. Total tokens rose 25×, from 127 trillion to 3.13 quadrillion.

Token 用量的爆发源于两大关键机制：客户发送了更多请求，且单次请求的平均长度大幅增加。总 Token 量增长了 25 倍，从 127 万亿跃升至 3130 万亿。

These yearly totals understate how fast usage is growing. In the week of November 9, OpenRouter processed 182 trillion tokens, about 39 times as many as in the same week a year earlier. Nearly half of this year’s tokens arrived in the last eight full weeks.

年度总量甚至低估了当前的增速。在 11 月 9 日那一周，OpenRouter 处理了 182 万亿 Token，约为上年同期的 39 倍。全年将近一半的 Token 流量集中在最后八个完整周内产生。

About 1.8 new models went live on OpenRouter per day in 2026. Total inference providers expanded from 78 to 131 and many of these providers began serving new models which accounts for the rapid rise in endpoints (here defined as 1 combination of model and provider).

2026 年，OpenRouter 平均每天上线约 1.8 个新模型。推理服务商总数从 78 家扩展到 131 家，其中许多服务商纷纷接入新模型，这也解释了服务端点（此处定义为「模型 × 服务商」的唯一组合）数量的快速激增。

## Part III: Agentic takeoff / 第三部分：Agent 浪潮起飞

**79%** of tokens came from agentic API keys in Nov / 11 月 79% 的 Token 来自 Agent API 密钥

### Fig. III.1: Agentic tokens passed human tokens in the week of February 2 / 图 III.1：2 月 2 日当周，Agent Token 用量正式超越人类

Weekly tokens by API key activity type.

按 API 密钥活动类型划分的周度 Token 用量。

![Fig. III.1: Agentic tokens passed human tokens in the week of February 2](images/fig-III_1.png)

February 6 may hold a special place in the history of AI: the first day agents used more tokens than humans.

2 月 6 日或许将在 AI 历史上占据特殊位置：这是历史上首次 Agent 消耗的 Token 数量超过人类的一天。

That agent-to-human token gap grew steadily in the spring and then surged forward in the fall, reaching 8.3× in the week of November 23. But what counts as an agent in our data?

Agent 与人类之间的 Token 差距在春季稳步扩大，并在秋季急剧拉大，到 11 月 23 日当周已达到 8.3 倍。但在我们的数据口径中，究竟什么才算作 Agent？

### Fig. III.2: How the agentic classifier works / 图 III.2：Agent 分类器的工作原理

API keys by monthly agentic score, October.

10 月按月度 Agent 评分分布的 API 密钥。

![Fig. III.2: How the agentic classifier works](images/fig-III_2.png)

We give every API key with classified traffic a score from 0 to 1 across a weighted 7-signal classifier. These signals include tool-call rate, time gap between requests, turns per request, and average input tools. Keys that score 0.5 or higher are agentic, keys below 0.25 are human, and the rest are mixed. It's worth noting these labels describe how a key behaves, not specifically who or what is behind it. A person could be closely supervising an agentic key, for example.

我们使用一个包含 7 项加权信号的分类器，为每个具备可分类流量的 API 密钥打分（区间 0 到 1）。这些信号包括工具调用率、请求间隔时间、单次会话轮数以及平均输入工具数等。得分大于等于 0.5 的密钥被判定为 Agent，低于 0.25 的被判定为人类，其余则归为混合类型。需要说明的是，这些标签描述的是密钥的行为特征，而非绝对意义上其背后的操作主体——例如，一个 Agent 密钥背后完全可能有人类在密切监督运行。

Once classified, these keys act in very different ways. In October, agentic keys averaged 112 turns per conversation, compared with 6 for human keys. They used a tool in 80% of requests, compared with 1% for human keys. And the median gap between their requests was just 8.5 seconds, compared with 47 seconds for human keys.

分类之后，不同类型密钥的行为模式差异极其显著。10 月份，Agent 密钥每次对话平均包含 112 轮，而人类密钥仅为 6 轮；Agent 密钥在 80% 的请求中使用了工具调用，人类密钥仅为 1%；Agent 请求之间的中位间隔时间仅为 8.5 秒，而人类密钥为 47 秒。

### Fig. III.3: Agents are becoming the dominant consumers of tokens, even though most generations come from non-agentic keys / 图 III.3：尽管大多数请求仍来自非 Agent 密钥，但 Agent 已成为 Token 绝对消耗主力

Agentic share of traffic by tokens, spend, API keys, and generations.

按 Token、支出、API 密钥数和生成请求数统计的 Agent 流量占比。

![Fig. III.3: Agents are becoming the dominant consumers of tokens, even though most generations come from non-agentic keys](images/fig-III_3.png)

In December 2025, agentic keys accounted for about a fifth of both tokens and spend. By November, they accounted for 79% of tokens and 54% of spend, all while making just 21% of request generations.

2025 年 12 月，Agent 密钥在 Token 用量和支出中所占份额均约为五分之一。到今年 11 月，尽管它们只发起了 21% 的生成请求，却消耗了 79% 的 Token 并贡献了 54% 的支出。

Pricing per token for human vs. agentic users went in the opposite direction. At blended effective rates, agentic keys paid more per million tokens than human keys in the week of January 5, at $1.00 to $0.82. By the week of November 9, agentic keys paid $0.12 to human keys' $0.41.

人类用户与 Agent 用户的每 Token 单价走势截然相反。按混合有效费率计算，1 月 5 日当周 Agent 密钥每百万 Token 支付的价格还高于人类密钥（$1.00 对比 $0.82）；而到 11 月 9 日当周，Agent 密钥降至 $0.12，人类密钥则为 $0.41。

### Fig. III.4: Agentic generations are 24× longer than human ones / 图 III.4：Agent 单次生成请求的长度是人类的 24 倍

API key activity type by month.

按月统计的 API 密钥活动类型指标对比。

![Fig. III.4: Agentic generations are 24× longer than human ones](images/fig-III_4.png)

Agentic requests started large and kept growing. In December, the average agentic request carried 11× as many tokens as the average human one. By October, it carried 24× as many.

Agent 请求从一开始就体量庞大，并且仍在持续膨胀。去年 12 月，平均每次 Agent 请求携带的 Token 数已是人类请求的 11 倍；到今年 10 月，这一差距扩大到了 24 倍。

Agents typically send earlier instructions, files, and tool results back to the model at each step, and as such input tokens made up 99% of agentic usage in October. But they're writing more, too. Output (or completion) tokens per agentic request doubled between December and October, with reasoning accounting for 59% of that output.

Agent 通常会在每一步执行时将先前的指令、文件内容和工具返回结果重新发回给模型，因此 10 月份输入 Token 占到了 Agent 总用量的 99%。不过它们的输出也在增长：12 月至 10 月期间，每次 Agent 请求的输出（补全）Token 翻了一倍，其中推理过程占输出 Token 的 59%。

Human usage follows different patterns. In October, 25% of their requests asked for structured output (a set format that software can read), compared with 5% of agentic requests. It's possible that some of what we're labeling human is really software handling simpler tasks. If so, the agentic share of usage is even larger than the data above would suggest.

人类的使用模式则有所不同。10 月份，人类请求中有 25% 要求结构化输出（便于软件直接解析的固定格式），而 Agent 请求中这一比例仅为 5%。这意味着我们标记为「人类」的流量中，很可能有一部分实际上是处理简单任务的软件程序。果真如此，Agent 在实际用量中的真实占比甚至会比上述数据更大。

### Fig. III.5: Agentic keys now read over 90% of input tokens from cache / 图 III.5：Agent 密钥如今有超过 90% 的输入 Token 来自缓存读取

Cached share of prompt tokens by key type.

按密钥类型划分的提示词 Token 缓存命中占比。

![Fig. III.5: Agentic keys now read over 90% of input tokens from cache](images/fig-III_5.png)

Agentic cache rates improved more than almost any other measure in this report.

Agent 缓存命中率的提升幅度，几乎超过了本报告中任何其他指标。

That massive gap in cost has spurred the entire industry (both model makers and model providers) to optimize this across many different models. In the week of December 1, 2025, 55% of agentic input tokens were read from cache. By the week of November 9, 91% were. Over the same period, human keys went from just 20% to 27%.

巨大的成本落差促使整个行业（包括模型研发方与推理服务商）在各类模型上全力优化缓存机制。2025 年 12 月 1 日当周，Agent 输入 Token 中有 55% 来自缓存读取；到今年 11 月 9 日当周，这一比例已飙升至 91%。同期人类密钥的缓存命中率仅从 20% 升至 27%。

Put another way, the uncached share of agentic input plunged from 45% to 9%. That represents millions of dollars not wasted on re-reading old text at new text prices.

换言之，Agent 输入中未命中缓存的比例从 45% 暴跌至 9%。这意味着数百万美元免于被浪费在「按新文本价格重读旧文本」上。

### Fig. III.6: Not every lab went agentic at the same time / 图 III.6：并非所有实验室都在同一时间步入 Agent 时代

Weekly share of tokens sent by agentic API keys, Anthropic vs. DeepSeek.

Agent API 密钥发出 Token 的周度占比：Anthropic 对比 DeepSeek。

![Fig. III.6: Not every lab went agentic at the same time](images/fig-III_6.png)

It is often stated that closed-weight frontier models (like those from Anthropic or OpenAI) are "3-6 months ahead" of the best available open-weight competitors.

业界常说闭源前沿模型（如 Anthropic 或 OpenAI 的模型）比顶尖开源权重竞品「领先 3 到 6 个月」。

The advent of quality agentic work is a great example of what that looks like in practice. In the beginning of December 2025, Anthropic launched Opus 4.5. It was an immediate hit, enabling developers in particular to utilize agents over longer time horizons with minimal feedback. The share of agentic tokens across the entire Anthropic model family spiked from 24% to 42% in a week and never looked back.

高质量 Agent 能力的出现正是这一差距在现实中的绝佳体现。2025 年 12 月初，Anthropic 发布了 Opus 4.5，该模型一经推出便大获成功，让开发者尤其能够在极少人工干预下驱动长时程 Agent 任务。整个 Anthropic 模型家族的 Agent Token 占比在一周内从 24% 猛增至 42%，此后一路高歌猛进。

DeepSeek, by contrast, saw the share of its tokens classified as agentic linger in the single-digits for months after Opus 4.5 was in the market. It wasn't until V4 Flash arrived in late April that a similar increase in agentic share took hold across DeepSeek token usage.

相比之下，在 Opus 4.5 上市后的好几个月里，DeepSeek 被归类为 Agent 的 Token 占比一直徘徊在个位数。直到 4 月底 V4 Flash 推出，DeepSeek 的 Agent Token 占比才迎来类似的跃升。

### Fig. III.7: By November, most labs were majority agentic / 图 III.7：截至 11 月，大多数实验室的流量已由 Agent 主导

Agentic share of each lab’s tokens, monthly.

各实验室每月 Token 用量中的 Agent 占比。

![Fig. III.7: By November, most labs were majority agentic](images/fig-III_7.png)

Of course not all open-weight labs are the same. Anthropic and Moonshot AI both crossed over 50% agentic in January. Between February and March, agentic keys' share of tokens jumped from 41% to 89% at Xiaomi and from 46% to 88% at NVIDIA. DeepSeek followed, from 16% in April to 52% in May, and closed-weight giant OpenAI went from 44% in July to 71% in August.

当然，各家开源权重实验室的节奏并不相同。Anthropic 和 Moonshot AI 均在 1 月突破 50% 的 Agent 占比。2 月至 3 月间，小米的 Agent Token 占比从 41% 跃升至 89%，NVIDIA 则从 46% 跃升至 88%。DeepSeek 紧随其后，从 4 月的 16% 升至 5 月的 52%；闭源巨头 OpenAI 也从 7 月的 44% 攀升至 8 月的 71%。

By November, Google was the only lab still below 50%. Yet this metric doesn't tell the full picture, as the agentic share of Google's most recent models like Gemini 4 Argon is in the upper 80s. Labs where coding traffic makes up the vast majority of work were more sensitive to agentic change, while labs with a broader base of tasks including chat and data work saw agentic share rise more slowly.

到 11 月，Google 是唯一 Agent 占比仍低于 50% 的实验室。但这组总体数据未能反映全貌——Google 最新推出的模型（如 Gemini 4 Argon）的 Agent 占比已接近 90%（80% 末段）。总体而言，编程流量占主导的实验室对 Agent 转型更为敏感，而涵盖日常对话与数据处理等更广泛任务基础的实验室，其 Agent 占比上升得相对更缓。

### Fig. III.8: What each lab's tokens are used for / 图 III.8：各实验室的 Token 都流向了哪些任务

Share of each lab’s tokens by task.

按任务类别划分的各实验室 Token 占比。

![Fig. III.8: What each lab's tokens are used for](images/fig-III_8.png)

Agents are increasingly dominant, but they don't touch all categories of work equally. Software use cases in particular tend to have more agentic traffic.

Agent 正变得越来越主导全局，但它们对各类工作场景的渗透并不均衡。尤其是软件开发类用例，往往承载着更高比例的 Agent 流量。

The mix of work varies widely by lab. Software made up 72% of Moonshot AI's classified tokens but only 17% of Google's, where data work led at 31%. OpenAI was split almost evenly between data work (38%) and software (36%).

不同实验室的任务结构差异极大。软件类任务占 Moonshot AI 可分类 Token 的 72%，但在 Google 仅占 17%（Google 以数据处理为主，占比 31%）。OpenAI 则几乎平分秋色，数据处理占 38%，软件占 36%。

There are also specific model makers like TypeSafe (creator of Jev) and Perplexity that specialize their intelligence towards a particular class of work. In the case of Jev, 99% of token usage falls into the data category as it excels at making quick reads on classification tasks. There are likely more pockets of high-volume, narrow work that lend themselves to the specialist models as opposed to the more general intelligence at the frontier.

此外，也有像 TypeSafe（Jev 模型的打造者）和 Perplexity 这样专注于特定工作类型的模型厂商。以 Jev 为例，其 99% 的 Token 用量都集中在数据处理类别，因为它极其擅长快速完成分类任务。在前沿通用智能之外，未来很可能还存在更多高频、垂直的细分需求，天然适合这类专用型模型大展身手。

## Part IV: The model race / 第四部分：模型竞赛

**84%** of tokens in Nov went to models less than 3 months old (Fig. IV.10) / 11 月 84% 的 Token 流向发布不足 3 个月的新模型（图 IV.10）

### Fig. IV.1: Open-weight share of tokens and spend / 图 IV.1：开源权重模型在 Token 与支出中的占比

Excludes stealth models.

不包含匿名测试模型（Stealth 模型）。

![Fig. IV.1: Open-weight share of tokens and spend](images/fig-IV_1.png)

In last year's report, we wrote that open-weight models had reached an equilibrium at roughly 30% of tokens. That didn't last.

在去年的报告中，我们曾指出开源权重模型在 Token 份额上似乎已稳定在约 30% 的均衡点。但这一均衡并未持续太久。

In February, Kimi K2.5 and MiniMax M2.5 climbed to the top of our token leaderboard and pushed open-weight models past 50% for the first time. That lead faded in March when closed-weight releases from Xiaomi (MiMo-V2-Pro) and Alibaba (Qwen3.6 Plus) took turns in the top spot, knocking open-weight share back to 31%. Open-weight reclaimed the majority in late April and never gave it back, reaching 73% by the week of November 9 and 78% by the week of November 23.

2 月份，Kimi K2.5 与 MiniMax M2.5 登顶我们的 Token 排行榜，首次将开源权重模型的占比推过 50%。3 月份随着小米（MiMo-V2-Pro）和阿里（Qwen3.6 Plus）的闭源新品轮流霸榜，开源份额一度回落至 31%。但 4 月底开源权重模型重新夺回多数份额并再未让出，在 11 月 9 日当周达到 73%，11 月 23 日当周进一步升至 78%。

While tokens shifted decisively to open-weight, spend stubbornly refused to follow. Open-weight models hovered near 10% of spend through March before nearly doubling in two weeks in July, from 15% to 29%. The catalyst was Moonshot AI's Kimi K3, which launched July 16 and by the week of July 27 had taken 8% of all spend on the platform, less than a percentage point behind Claude Opus 5.

尽管 Token 流量决定性地倒向开源权重模型，但支出端却表现得相当顽固。直至 3 月，开源权重模型的支出占比一直徘徊在 10% 左右；直到 7 月的两周内才从 15% 骤增至近翻倍的 29%。这一转折的催化剂是 Moonshot AI 于 7 月 16 日发布的 Kimi K3——到 7 月 27 日那一周，Kimi K3 便拿下了全平台 8% 的总支出，仅落后 Claude Opus 5 不到 1 个百分点。

To be clear, closed-weight models aren't shrinking. Spending on closed-weight models still grew nearly 6× from January to mid-November. They simply lost percentage share of a market growing even faster.

需要明确的是，闭源权重模型本身并未萎缩。从 1 月到 11 月中旬，闭源权重模型的总支出依然增长了近 6 倍。它们只是在一个整体膨胀得更快的市场中丢失了百分比份额。

### Fig. IV.2: DeepSeek leads open-weight tokens and spend, with Z.ai close behind on spend / 图 IV.2：DeepSeek 领跑开源权重 Token 与支出，Z.ai 在支出端紧随其后

Share of open-weight totals by model lab, stealth tokens excluded.

按模型实验室划分的开源权重总份额（不含匿名测试模型 Token）。

![Fig. IV.2: DeepSeek leads open-weight tokens and spend, with Z.ai close behind on spend](images/fig-IV_2.png)

It is a misconception that all open-weight models are low cost. Just as in the closed-weight ecosystem, open-weight models come in all shapes and sizes. Moonshot AI handled 4% of open-weight tokens yet captured 21% of open-weight spend. In October, a million tokens on Kimi K3 averaged $0.66 (blended effective rate), more than OpenAI's GPT-6.1 Sol at $0.53. Developers will happily pay higher prices for an open-weight model if the value is apparent.

「所有开源权重模型都很廉价」是一种误解。正如闭源生态一样，开源权重模型同样涵盖各个价位与定位。Moonshot AI 仅处理了 4% 的开源权重 Token，却拿走了 21% 的开源权重支出。10 月份，Kimi K3 每百万 Token 的混合有效均价达到 $0.66，高于 OpenAI GPT-6.1 Sol 的 $0.53。只要价值显而易见，开发者同样乐意为开源权重模型支付高价。

DeepSeek led on both volume (46% of open-weight tokens) and spend (31%), with Z.ai nearly matching its spend on roughly a third of the tokens. At the other extreme sits NVIDIA: third in tokens, under 1% of spend, with Nemotron 3 Ultra averaging less than a penny per million tokens.

DeepSeek 在用量（占开源权重 Token 的 46%）与支出（31%）上双双领跑；而 Z.ai 凭借大约相当于 DeepSeek 三分之一的 Token 用量，在支出端几乎与 DeepSeek 持平。另一端则是 NVIDIA：Token 用量排名第三，支出占比却不足 1%，其 Nemotron 3 Ultra 每百万 Token 的均价不到 1 美分。

Seven of the top ten open-weight labs by tokens are based in China. Together they accounted for 83% of open-weight tokens over the full period and 87% in the last eight weeks. Where a model was developed is separate from where it runs. Once weights are published, any provider can serve them (see Part VI). American open-weight players have also moved closer together, with NVIDIA striking a non-exclusive licensing deal with Poolside for its technology in August.

按 Token 用量排名前十的开源权重实验室中，有七家位于中国。它们在全周期内合计贡献了 83% 的开源权重 Token，在最后八周更是达到 87%。模型在哪里研发与在哪里运行是两回事——一旦权重公开发布，任何推理服务商都可以部署提供服务（参见第六部分）。美国开源权重阵营也在加强抱团合作，NVIDIA 于 8 月与 Poolside 达成了技术非独家授权协议。

### Fig. IV.3: Top 13 open-weight model families / 图 IV.3：前 13 大开源权重模型家族

Share of open-weight tokens by month.

按月统计的开源权重 Token 占比。

![Fig. IV.3: Top 13 open-weight model families](images/fig-IV_3.png)

In January 2025, Meta's Llama family accounted for a third of all open-weight tokens. By November 2026, it was below 0.1%. When Meta launched Muse Spark as a closed-weight model in April (while hinting at open-sourcing future versions), Llama had already fallen under 2%.

2025 年 1 月，Meta 的 Llama 家族曾占据全部开源权重 Token 的三分之一；而到 2026 年 11 月，其份额已跌破 0.1%。当 Meta 在 4 月以闭源形式发布 Muse Spark（同时暗示未来版本可能开源）时，Llama 的份额实际上已跌至 2% 以下。

DeepSeek, by contrast, has proven to be the open-weight leader. Its open-weight share plunged from 30% in January to 17% in March, behind MiniMax, before V4 Flash landed in late April. That release kicked off a run of Flash models that carried DeepSeek to 65% by November. In the week of November 9, V4.1 Flash 1017 alone handled nearly half of all open-weight tokens.

相比之下，DeepSeek 证明了自己是开源权重领域的领军者。尽管其开源权重份额曾从 1 月的 30% 滑落至 3 月的 17%（一度落后于 MiniMax），但 4 月底 V4 Flash 的落地彻底扭转了局势。自此开启的 Flash 系列连发攻势，将 DeepSeek 的份额一路推升至 11 月的 65%。在 11 月 9 日那一周，仅 V4.1 Flash 1017 单款模型就处理了近半数的开源权重 Token。

Other open-weight surges proved much less durable. Xiaomi's MiMo family fell from 15% of open-weight tokens in January to 1% in February, and winter spikes from Kimi (19% in February) and MiniMax (22% in March) both failed to translate into enduring market share.

其他开源权重厂商的冲高则往往后劲不足。小米的 MiMo 家族从 1 月的 15% 骤降至 2 月的 1%；Kimi 在 2 月冲高至 19%、MiniMax 在 3 月冲高至 22%，但两者的冬季爆发都未能转化为持久的市场份额。

### Fig. IV.4: The closed-model frontier race / 图 IV.4：闭源前沿模型角逐

Share of closed-model spend by lab. Monthly: models at 2% or more of closed spend in any month. Last 12 weeks: each lab's top three models in the last two weeks; the rest are Other.

按实验室划分的闭源模型支出占比。月度视图展示任一月份占闭源支出 2% 及以上的模型；近 12 周视图展示各实验室在最后两周排名前三的模型，其余归为 Other。

![Fig. IV.4: The closed-model frontier race](images/fig-IV_4.png)

On the closed-weight side of the market, the dominance of Anthropic early in 2026 has given way to a competitive race in recent months.

在闭源权重市场中，Anthropic 在 2026 年初的一家独大，在最近几个月演变成了群雄逐鹿的激烈竞争。

Back in June, Anthropic held 68% of spend across the four closed-weight frontier labs (Anthropic, OpenAI, Google, and xAI). When OpenAI launched GPT-6 Astra on September 3, Astra grabbed 15% of the four labs' spend that month by itself, narrowing the race to 40% Anthropic and 39% OpenAI.

回到今年 6 月，Anthropic 曾占据四大闭源前沿实验室（Anthropic、OpenAI、Google 和 xAI）总支出的 68%。9 月 3 日 OpenAI 发布 GPT-6 Astra 后，仅 Astra 一款模型就在当月拿下了四大实验室总支出的 15%，将竞争差距缩小至 Anthropic 40% 对 OpenAI 39%。

Anthropic answered three weeks later with Claude Opus 5.5, priced at $4 per million input tokens and $20 output (less than half of Astra's $10 and $50 list price). In October, Opus 5.5 took 23% of the four labs' spend on its own and lifted Anthropic back to 52%. Even after that rebound, OpenAI kept most of its year-long climb, ending the period at 27% (up from 12% a year earlier).

三周后，Anthropic 以 Claude Opus 5.5 做出强势回击，其输入标价每百万 Token $4、输出 $20，不到 Astra 标价（$10 与 $50）的一半。10 月份，Opus 5.5 单枪匹马拿下了四大实验室 23% 的支出，将 Anthropic 的份额拉回至 52%。不过即便在 Anthropic 反弹之后，OpenAI 依然守住了全年大部分增长成果，在统计期末保持在 27%（显著高于一年前的 12%）。

Google, which had languished for much of the year, found a spark in the last 30 days. A series of quality model launches led by Gemini 4 Neon vaulted the hyperscaler back into contention. It's fashionable on X to declare this or that lab “cooked” from time to time. The overriding pattern of 2026 shows you're only as good as your last great model.

全年大部分时间表现平淡的 Google，则在最后 30 天里迎来了爆发。以 Gemini 4 Neon 为首的一系列高质量模型接连发布，让这家云巨头迅速重返战局中心。在 X 平台上，人们总喜欢隔三差五宣布某某实验室「凉了」；但 2026 年的压倒性规律证明：在这个行业里，你的实力永远只取决于你最新一款重磅模型的表现。

The last-12-weeks view shows how quickly Google's spark caught. Google held 19% of the four labs' spend in the week of November 9 and 34% two weeks later, when Gemini 4 Neon alone took 12%. Over the same stretch, OpenAI fell from 36% in the week of November 2 to 22%. Anthropic stayed between 42% and 54% every week since October.

从近 12 周视图中可以清楚看到 Google 的势头燃起得有多快：11 月 9 日当周 Google 在四大实验室支出中占比 19%，两周后便飙升至 34%，其中 Gemini 4 Neon 单款模型就占了 12%。同一时期，OpenAI 从 11 月 2 日当周的 36% 滑落至 22%；而 Anthropic 自 10 月以来每周都稳守在 42% 至 54% 之间。

### Fig. IV.5: Open-weight models win on volume, closed models win on spend / 图 IV.5：开源权重模型赢在用量，闭源模型赢在收入

Top model for each task by share of tokens or spend. Click a group bar to see tasks.

按 Token 或支出占比统计的各任务类别榜首模型。点击分组条形可查看细分任务。

![Fig. IV.5: Open-weight models win on volume, closed models win on spend](images/fig-IV_5.png)

That split between open-weight volume and closed-weight spend holds across nearly every category of work. From October 1 to November 30, DeepSeek V4.1 Flash 1017 led tokens in 29 of 37 tasks despite launching partway through the window, while Claude Opus 5.5 led spend in 18. Software implementation (the largest task by spend) shows the divide cleanly: V4.1 Flash 1017 took 33% of tokens, while Opus 5.5 took 3.5% of tokens and 27% of spend.

这种「开源权重占流量、闭源权重拿收入」的分化几乎贯穿了所有任务类别。10 月 1 日至 11 月 30 日期间，尽管 DeepSeek V4.1 Flash 1017 在窗口期中途才上线，却依然在 37 项细分任务中的 29 项夺得 Token 用量第一；而 Claude Opus 5.5 则在 18 项任务中拿下支出第一。以支出规模最大的「软件实现（Software implementation）」任务为例，这种分野一目了然：V4.1 Flash 1017 拿走了 33% 的 Token，而 Opus 5.5 仅占 3.5% 的 Token，却收割了 27% 的支出。

There are exceptions. Within software, in the security assessment, which involves evaluating your own code for vulnerabilities, open-weight models led on both tokens and spend. Media workloads (a hefty 12% of classified spend) went largely to dedicated specialists like Nano Banana 2 for images and Seedance 2.5 for video.

当然也有例外。在软件大类下的「安全评估（即检测自身代码漏洞）」场景中，开源权重模型在 Token 用量和支出上双双领先。媒体类工作负载（占可分类支出的高达 12%）则主要流向了专用模型，例如图像生成领域的 Nano Banana 2 和视频生成领域的 Seedance 2.5。

Perhaps the most surprising finding: in interactive roleplay, Claude Sonnet 4.5 still led spend at 17% more than a year after launch, outlasting several newer Claude releases. This suggests that there are categories of work where increased intelligence is less valuable than affinity for a given model, whether that's due to writing style or some other quirk of communication.

或许最令人意外的发现出现在互动角色扮演（interactive roleplay）领域：发布一年多以后，Claude Sonnet 4.5 仍以 17% 的支出占比稳居榜首，生命力超过了多款更新的 Claude 模型。这表明在某些任务场景中，单纯的智力提升远不如用户对特定模型文风或交互特质的偏爱来得重要。

### Fig. IV.6: The top coding model, week by week / 图 IV.6：每周编程流量榜首模型变迁

The #1 model's weekly share of programming tokens (or spend), weeks of Dec 1, 2025–Nov 23. Requests classified as programming by topic classifier; the key names each leader.

2025 年 12 月 1 日至 2026 年 11 月 23 日期间，每周排名第一的模型在编程 Token（或编程支出）中的占比。请求由主题分类器归类为编程，图例标明了各周榜首模型。

![Fig. IV.6: The top coding model, week by week](images/fig-IV_6.png)

No model held the top spot in coding tokens for long. Fourteen different models led coding tokens for at least one week. Grok Code Fast 1 led the first nine weeks, starting at 42% in the week of December 1, 2025. Xiaomi's MiMo-V2.5 had the longest run, leading 11 straight weeks from late May and peaking at 44%. Tencent's Hy4 Flash took 42% in the week of November 16.

没有任何一款模型能在编程 Token 榜首位置上长久停留。全年共有 14 款不同模型至少领跑过一周。Grok Code Fast 1 领跑了最初九周（2025 年 12 月 1 日当周占比 42%）；小米的 MiMo-V2.5 霸榜时间最长，从 5 月底起连续领跑 11 周，峰值达到 44%；腾讯的 Hy4 Flash 则在 11 月 16 日当周拿下了 42% 的份额。

Claude led coding spend in 44 of 52 weeks, but the leader's share shrank. Opus 4.5 took 74% of coding spend in mid-January. By the week of November 23, the top model, Gemini 4 Neon, held 17%. Only four non-Claude models led a week: GPT-5.2, Z.ai's GLM 5.2, GPT-6 Astra, and Gemini 4 Neon.

在编程支出榜上，Claude 在 52 周中有 44 周位居第一，但榜首的集中度已显著下降。1 月中旬 Opus 4.5 曾独揽 74% 的编程支出；而到 11 月 23 日当周，榜首模型 Gemini 4 Neon 的占比仅为 17%。全年只有四款非 Claude 模型曾单周登顶编程支出榜：GPT-5.2、Z.ai 的 GLM 5.2、GPT-6 Astra 以及 Gemini 4 Neon。

Claude models benefitted from a scattered landscape at the start of the year when many key competitors chose to focus on things other than agentic coding. By November, effectively all of the major labs have made programming capability the primary goal with each new model release.

年初时，许多主要竞争对手尚未将重心押注在 Agent 编程上，Claude 系列因此吃到了先发红利。但到了 11 月，几乎所有主流实验室都已把编程能力作为每一次新模型发布的首要目标。

### Fig. IV.7: DeepSeek went from 3% to 36% of coding tokens, but Anthropic still takes the most coding spend / 图 IV.7：DeepSeek 编程 Token 占比从 3% 升至 36%，但 Anthropic 仍拿走最多编程支出

Share of programming tokens (or spend) by lab, 4-week rolling average. Ten largest labs.

按实验室划分的编程 Token（或编程支出）占比（4 周滚动平均，前十大实验室）。

![Fig. IV.7: DeepSeek went from 3% to 36% of coding tokens, but Anthropic still takes the most coding spend](images/fig-IV_7.png)

Across all closed-weight spend, Anthropic held off OpenAI—but cracks in the coding market specifically appeared by early fall. Anthropic took 76% of coding spend in the week of January 19 and still held 63% through early July. By the week of September 28, OpenAI had passed it, 28% to 25% (four-week rolling averages). Anthropic retook the lead a week later as Opus 5.5 ramped up, reaching 39% by the week of November 9.

在整体闭源支出上 Anthropic 挡住了 OpenAI 的攻势，但在编程这一垂直市场，裂痕在初秋就已经显现。Anthropic 在 1 月 19 日当周曾占有 76% 的编程支出，到 7 月初仍握有 63%。但截至 9 月 28 日当周，OpenAI 按 4 周滚动平均以 28% 反超 Anthropic 的 25%。一周后随着 Opus 5.5 放量，Anthropic 重新夺回第一，并在 11 月 9 日当周回升至 39%。

Coding tokens changed hands far more often: of the ten largest labs, seven led the group at some point during the year. DeepSeek climbed from 3% to 36% over the year, peaking at 38% in the week of November 9, and has led since late September.

编程 Token 份额的易主频率要高得多：前十大实验室中，有七家在年内某个阶段登顶过。DeepSeek 全年从 3% 攀升至 36%（11 月 9 日当周峰值达 38%），并自 9 月底以来持续领跑。

Open-weight labs are taking a serious share of coding spend, too. In the week of November 9, Moonshot AI (13%), Z.ai (12%), and DeepSeek (9%) captured a combined 34% of coding spend, up from 4% in the week of December 1, 2025. That puts the three open-weight labs within five points of Anthropic's 39%. This augurs well for open-weight model economics in the future, given that agentic coding is the most well-established market for frontier AI.

开源权重实验室在编程支出中也开始切走可观蛋糕。在 11 月 9 日当周，Moonshot AI（13%）、Z.ai（12%）与 DeepSeek（9%）合计拿下了 34% 的编程支出，远高于 2025 年 12 月 1 日当周的 4%。这意味着这三家开源权重实验室的总支出份额距离 Anthropic 的 39% 仅差 5 个百分点。鉴于 Agent 编程是目前前沿 AI 最成熟的核心商业市场，这一趋势对开源权重模型的未来商业前景无疑是个积极信号。

### Fig. IV.8: The smartest models are not always the most used / 图 IV.8：最聪明的模型并不总是最常用的模型

November share of OpenRouter tokens or spend. Dot size shows the other measure.

11 月 OpenRouter Token 占比或支出占比对比（散点大小代表另一项指标）。

![Fig. IV.8: The smartest models are not always the most used](images/fig-IV_8.png)

2026 also saw an explosion of benchmarks, quantifying the performance of different models, harnesses, and combinations of the two on specific sets of tasks. Benchmarks proliferated at a more rapid clip than the models themselves and it seems as though new assessments launch daily.

2026 年也见证了评测基准（Benchmark）的大爆发，各方试图量化不同模型、Harness 及其组合在特定任务上的表现。评测基准的繁殖速度甚至超过了模型本身，仿佛每天都有新榜单问世。

However, benchmark leaderboards and real-world traffic tell very different stories. Of the ten highest-scoring models on the Artificial Analysis Intelligence Index, only Claude Opus 5.5 and Claude Sonnet 5.5 took more than 1% of OpenRouter tokens in November. (Six of the ten launched during November, so their shares cover only part of the month.) Opus 5.5 still led all models in spend, at 14%, showing that developers will pay up for frontier intelligence on high-value work.

然而，跑分排行榜与真实世界的流量分布讲出了完全不同的故事。在 Artificial Analysis 智能指数排名前十的模型中，11 月在 OpenRouter 上获得超过 1% Token 份额的只有 Claude Opus 5.5 和 Claude Sonnet 5.5（前十名中有六款是在 11 月内发布的，因此仅统计了部分月份流量）。不过 Opus 5.5 依然以 14% 领跑全平台模型支出榜，表明开发者依然愿意为高价值任务的前沿智能支付溢价。

Token volume is an imprecise measure of utility, but even as a proxy the gap between benchmark rankings and tokens is startling. DeepSeek V4.1 Flash 1017 ranked 19th on the index, with roughly half the score of the top model (Claude Fable 5.2), yet it and the original V4.1 Flash together handled more than a third of all tokens. Price explains a large part of the gap: $0.02 per million tokens on V4.1 Flash 1017 versus $0.59 on Opus 5.5 (blended effective rates), a difference of about 30×. Models that are capable enough at a fraction of the cost can win significant share.

Token 总量固然不是衡量实用价值的精确尺度，但即便作为近似指标，跑分排名与实际用量之间的巨大落差也令人震惊。DeepSeek V4.1 Flash 1017 在该指数上仅列第 19 位，得分大约只有榜首模型（Claude Fable 5.2）的一半，但它与原版 V4.1 Flash 合计处理了全平台超过三分之一的 Token。价格解释了其中很大一部分原因：V4.1 Flash 1017 的混合有效均价仅为每百万 Token $0.02，而 Opus 5.5 为 $0.59，相差约 30 倍。只要能力足够胜任且成本只有零头，就能赢得庞大的市场份额。

### Fig. IV.9: Model half-lives have gotten shorter / 图 IV.9：模型的半衰期变得越来越短

Weekly share of OpenRouter tokens for the 25 most-used models in 2026.

2026 年用量最高的 25 款模型的周度 OpenRouter Token 占比。

![Fig. IV.9: Model half-lives have gotten shorter](images/fig-IV_9.png)

No model spends a full year at the top. Some barely get two weeks. GPT-5.6 Luna peaked at 18% of all tokens in the week of September 7 and lost more than half of that share by the week of September 21. Often the biggest threat is a model's own successor: DeepSeek V4.1 Flash hit 28% of tokens in the week of October 5, then fell to about 10% two weeks later as V4.1 Flash 1017 surged to about 20%.

没有哪款模型能霸榜一整年，有些甚至连两周都守不住。GPT-5.6 Luna 在 9 月 7 日当周达到全平台 18% 的峰值，到 9 月 21 日当周份额便腰斩过半。很多时候，最大的威胁恰恰来自自家下一代模型：DeepSeek V4.1 Flash 在 10 月 5 日当周拿下 28% 的 Token 份额，仅仅两周后就回落至约 10%，因为升级版 V4.1 Flash 1017 迅速飙升至约 20%。

Open-weight models do have one durability advantage: they can outlive their makers' deprecation schedules. DeepSeek retired V4 Flash from its own API when V4.1 Flash launched in September, yet third-party providers kept serving the weights, and V4 Flash 0731 still handled about 2% of all tokens in mid-November. With a closed-weight model, once the lab turns it off, it's gone.

不过开源权重模型确实拥有一项独特的耐久优势：它们的生命周期可以超越原厂商的官方下线时间表。当 DeepSeek 在 9 月发布 V4.1 Flash 时，已从自家 API 中下线了 V4 Flash，但第三方推理服务商仍在持续托管该权重，以至于 V4 Flash 0731 在 11 月中旬依然承载着全平台约 2% 的 Token。而对于闭源模型，一旦原厂商关闭服务，它就彻底消失了。

### Fig. IV.10: Tokens flow quickly to new models / 图 IV.10：Token 迅速流向新模型

Monthly share of tokens by model age.

按模型发布时长（模型年龄）划分的月度 Token 占比。

![Fig. IV.10: Tokens flow quickly to new models](images/fig-IV_10.png)

Most traffic on OpenRouter now runs on models that didn't exist a quarter ago. By October, 82% of all tokens went to models less than three months old (up from 52% in November 2025), and 43% went to models less than a month old. Over the same stretch, models older than six months dropped from 19% of tokens to just 6%.

如今 OpenRouter 上的绝大多数流量都运行在一个季度前还不存在的模型上。到 10 月份，82% 的 Token 流向发布不足三个月的新模型（高于 2025 年 11 月的 52%），其中 43% 更是流向发布不到一个月的新模型。同一时期，发布超过六个月的老模型占比从 19% 跌至仅 6%。

This combined with the increased pace of model launches means that each model has a narrower window in which to win and retain new users.

这与模型发布节奏的加快叠加在一起，意味着每一款模型用来赢得并留住新用户的窗口期都变得前所未有地狭窄。

### Fig. IV.11: Lab retention varies widely over time / 图 IV.11：各实验室的用户留存率随时间推移差异悬殊

Accounts using a lab N months after their first month, relative to month 1 (month 1 = 100%), cohorts by first month usage. Cohorts run Dec 2025–Oct 2026. Active means at least 100K tokens to that lab in the month (the same bar sets each account’s first month). All labs shows the Dec 2025–Apr 2026 cohorts combined, sorted by month 6.

以首次使用当月为基准（第 1 个月 = 100%），各实验室在随后第 N 个月的活跃账号留存比例。队列覆盖 2025 年 12 月至 2026 年 10 月；活跃定义为当月在该实验室消耗至少 10 万 Token（首月门槛相同）。「All labs」汇总展示 2025 年 12 月至 2026 年 4 月队列合并结果，按第 6 个月留存排序。

![Fig. IV.11: Lab retention varies widely over time](images/fig-IV_11.png)

Among accounts that first tried a lab between December 2025 and April 2026, no lab had more than 41% as many active accounts in month six as in month one. DeepSeek led at 41%, followed by Google (38%) and Anthropic (37%), while Xiaomi was at just 16%. Indexing to month 1 sets aside accounts that tried a lab once and left. Trying a new lab on OpenRouter can be as simple as changing a model name, so many of those accounts were never intending to incorporate a model fully into their workflows.

在 2025 年 12 月至 2026 年 4 月期间首次试用某个实验室的账号中，没有任何一家在第 6 个月时的活跃账号数能超过首月的 41%。DeepSeek 以 41% 居首，其次是 Google（38%）和 Anthropic（37%），而小米仅为 16%。以第 1 个月（达 10 万 Token）作为基线，已过滤掉仅尝鲜一次便离开的账号——在 OpenRouter 上切换试用一家新实验室往往只需改一下模型名称，许多浅尝账号本来就不打算将模型真正融入工作流。

The reference timeframe can also change conclusions. Z.ai had 65% as many active accounts in month 2 as in month 1, level with Anthropic and Google, but just 20% by month 6. DeepSeek did the opposite: it was at only 53% in month 2, then held steady and finished first.

观察时间窗口的不同也会改变结论。Z.ai 在第 2 个月仍有首月 65% 的活跃账号，与 Anthropic 和 Google 持平，但到第 6 个月却跌至 20%。DeepSeek 则恰恰相反：第 2 个月时仅剩 53%，但随后保持稳定并最终排名第一。

DeepSeek's later cohorts held on even better. Accounts that joined in May and June (after V4 Flash launched) had 65% and 68% as many active accounts in month 3 as in month 1, ahead of Anthropic's 51% and 53%. The July cohort was the exception, at 53% against Anthropic's 56%.

DeepSeek 后期新增队列的留存表现甚至更佳。5 月和 6 月（V4 Flash 发布后）加入的账号在第 3 个月的留存率分别达到 65% 和 68%，领先于 Anthropic 同期的 51% 和 53%；唯独 7 月队列是例外，DeepSeek 为 53%，略低于 Anthropic 的 56%。

### Fig. IV.12: Launch cohorts have higher retention than users who come later / 图 IV.12：首发队列的留存率显著高于后期涌入的用户

Share each weekly cohort still using the model N weeks after its first week.

按周划分的各用户队列在首次使用 N 周后仍在使用该模型的比例。

![Fig. IV.12: Launch cohorts have higher retention than users who come later](images/fig-IV_12.png)

Last year, we described the Cinderella "glass slipper" effect: when a new model fits a workload well, its earliest users tend to stick with it, while later adopters move on more quickly. This year's releases follow the same pattern. Across all 11 major 2026 models with enough data to compare, launch-week users were more likely than later cohorts to still be active four weeks after starting (34% versus 11% for GPT-5.6 Luna, and 21% versus 10% for Kimi K3).

去年我们提出了灰姑娘「水晶鞋效应（Glass Slipper effect）」：当一款新模型恰好契合某类工作负载时，它最早一批用户往往会长期留存，而后期跟进者则更容易迅速流失。今年发布的新模型延续了同一规律。在 2026 年拥有足够对比数据的全部 11 款主流模型中，首发周用户在使用四周后的留存率均高于后续队列（例如 GPT-5.6 Luna 为 34% 对比 11%，Kimi K3 为 21% 对比 10%）。

So when are these early adopters convinced to switch models? It's most common when a successor model in the same family arrives. DeepSeek V4 Flash held about 20% of its launch-week users for three straight weeks before V4 Flash 0731 launched on July 31. By the week of August 10, that share was down to 14%. GPT-5.6 Luna followed the same curve: its active launch-week share fell by about a third between the weeks of September 14 and September 28, right across GPT-6 Luna's September 22 launch.

那么，究竟是什么促使这些早期铁杆用户切换模型？最常见的原因是同家族迎来继任新模型。在 7 月 31 日 V4 Flash 0731 发布前，DeepSeek V4 Flash 连续三周稳住了约 20% 的首发周用户；而在 8 月 10 日那一周，这一比例降至 14%。GPT-5.6 Luna 也呈现出完全相同的曲线：随着 GPT-6 Luna 于 9 月 22 日发布，前者的首发周活跃占比在 9 月 14 日至 9 月 28 日两周内下降了约三分之一。

It is easy to frame these model swapping decisions as a reflection of "loyalty" to one lab or another, but that may be the wrong frame for this market altogether. In October, accounts spending at least $10,000 a month used an average of 44 models, up from 23 in June. At the high end of the market, customers are running dozens of models side by side and rotating new releases in as they ship.

人们很容易把这些模型切换行为解读为对某家实验室「忠诚度」的高低，但放在当今市场中，这或许本身就是个错误的视角。10 月份，月支出至少 $10,000 的大客户账号平均同时使用 44 款模型，高于 6 月份的 23 款。在高端市场，客户们正在同时并行运行数十个模型，并在新品一经发布时就迅速轮换接入。

## Part V: Price per million tokens / 第五部分：每百万 Token 价格

**−84%** blended price per 1M paid tokens, Jan to Nov 2026 / 2026 年 1 月至 11 月，每百万付费 Token 混合均价下降 84%

### Fig. V.1: Blended price per 1M tokens fell 84% / 图 V.1：每百万 Token 混合均价下跌 84%

Weekly spend per 1M paid tokens, Jan–Nov.

1 月至 11 月每周每百万付费 Token 的平均支出。

![Fig. V.1: Blended price per 1M tokens fell 84%](images/fig-V_1.png)

In the first full week of January 2026, a million paid tokens on OpenRouter cost users an average of $0.88. By the week of November 23, that same million tokens cost $0.14, a drop of 84%.

2026 年 1 月第一个完整周，OpenRouter 上每百万付费 Token 的平均花费为 $0.88。到 11 月 23 日当周，同样一百万 Token 只需 $0.14，跌幅高达 84%。

Blended prices hovered between $0.60 and $0.80 through the spring, then broke sharply downward in mid-summer, falling from $0.57 in the week of July 13 to $0.28 by early September before grinding down to $0.14 by late November.

整个春季混合均价在 $0.60 至 $0.80 之间徘徊，随后在盛夏急转直下，从 7 月 13 日当周的 $0.57 跌至 9 月初的 $0.28，并在 11 月底进一步下探至 $0.14。

### Fig. V.2: Why has price per token fallen? / 图 V.2：为什么每 Token 单价大幅下跌？

Decline in blended price per 1M tokens split into component parts. Shapley decomposition: each driver's effect is averaged over every order of applying the drivers, then shown as its share of the log change in % of the Jan 5 price; each model keeps its own cached and output shares; the caching and I/O steps shift every model by the platform-wide change. “Billed vs list price” is what remains: billed spend against list prices (cache writes, long-context tiers, provider discounts, fees). Covers text models with list prices, about 99% of tokens. January list prices predate our pricing history for most endpoints, so same-model price cuts are measured from each endpoint's first recorded price. Where an endpoint's billed spend is far from its recorded list price (new Gemini models bill at half their recorded price; Claude Haiku 5.5 bills above), its list prices are rescaled to billing.

每百万 Token 混合均价跌幅的拆解构成。采用 Shapley 分解：将每个驱动因素在所有排列顺序下的效应取平均，再表示为相对 1 月 5 日价格对数变化百分比的占比；每个模型保留各自的缓存与输出比例，而缓存与输入输出结构步骤按全平台变化平移各模型。「实际计费与标价差（Billed vs list price）」为残差项，反映实付支出相对标价的偏离（如缓存写入、长上下文阶梯价、服务商折扣与费用）。统计覆盖具备标价的文本模型（约占总 Token 的 99%）。由于多数服务端点在 1 月的标价早于我们的价格记录起点，同模型降价从各端点首次记录的价格起算；若某端点的实付支出显著偏离记录标价（例如新 Gemini 模型按记录价一半计费，Claude Haiku 5.5 高于记录价），则将其标价按实际计费水平重新缩放。

![Fig. V.2: Why has price per token fallen?](images/fig-V_2.png)

There is a seemingly easy story to tell here, one in which labs slashed their list prices in a race to the bottom. And we have seen model makers cut prices on successor models, sometimes dramatically (Haiku 4.5 to Haiku 5.5 fell 85% at a constant token mix, for instance).

关于降价，表面上有一个很容易讲的故事：各家实验室大打价格战、纷纷腰斩标价。我们也确实看到模型厂商在推出继任模型时大幅下调定价（例如按固定 Token 结构计算，Haiku 5.5 较 Haiku 4.5 降幅达 85%）。

Across all AI usage, though, these cheaper successors did little to move prices. Instead, three structural shifts in the traffic itself did almost all of the work: prompt caching accounted for 33 percentage points of decline (as the cached share of paid input jumped from 28% to 85%), traffic migrating to open-weight models accounted for 28 points, and a more input-heavy traffic mix accounted for 16 points.

但放眼整个 AI 用量，更便宜的新一代模型本身对拉低全平台均价的贡献其实微乎其微。真正起决定性作用的，是流量结构自身的三重剧变：提示词缓存贡献了 33 个百分点的降幅（付费输入的缓存命中率从 28% 跃升至 85%），流量向开源权重模型迁移贡献了 28 个百分点，而输入占比更高的流量结构变化贡献了 16 个百分点。

Newer models launching at lower prices shaved just 3 points off the total. In this view, "newer models" captures traffic moving to successor models or switching to cheaper models within a group; “list price cuts” captures the same model on the same provider getting cheaper.

新模型以更低标价发布总共只拉低了 3 个百分点。在这一拆解口径中，「新模型（newer models）」反映流量转向继任模型或同组内切换至更便宜的模型；「标价下调（list price cuts）」则反映同一服务商上的同一款模型自身降价。

Launch prices for new models did often fall, but not uniformly. Moreover, the mix of traffic between expensive and cheaper models varied greatly over the year. Moving volume toward cheaper open-weight models pulled the platform average down dramatically, while pricier releases and upmarket shifts at several labs absorbed much of the savings from lower successor prices.

新模型的发布价格虽然常常下降，但并非普遍如此。此外，全年中昂贵模型与廉价模型之间的流量配比也在剧烈波动：流量向更便宜的开源权重模型倾斜大幅拉低了平台均价，而多家实验室推出的高价旗舰新品及高端化趋势，则抵消了继任模型降价所带来的大部分省钱效应。

### Fig. V.3: Inference providers improved agentic cache rates dramatically / 图 V.3：推理服务商大幅提升了 Agent 缓存命中率

Each bubble is an inference provider, open-weight models only. Agentic cache rate is the cached share of agentic prompt tokens. Providers with 5B+ agentic prompt tokens and at least 10% cache rate.

每个气泡代表一家推理服务商（仅统计开源权重模型）。Agent 缓存率为 Agent 提示词 Token 中命中缓存的比例。仅纳入 Agent 提示词 Token 达 50 亿以上且缓存率至少为 10% 的服务商。

![Fig. V.3: Inference providers improved agentic cache rates dramatically](images/fig-V_3.png)

Agentic cache turned out to be a bigger cost lever than any cut to list prices. Across the open-weight inference ecosystem, providers raced to pull that lever. In January, only 14 open-weight providers met our threshold for meaningful agentic traffic, and their median cache rate sat at 55%. Only one provider (DeepSeek itself) had crossed 80%.

事实证明，Agent 缓存是比任何标价下调都更强大的降本杠杆。整个开源权重推理生态中的服务商都在竞相发力。1 月份，仅有 14 家开源权重服务商达到我们设定的有效 Agent 流量门槛，其缓存命中率中位数为 55%，只有 DeepSeek 官方一家突破了 80%。

By November, the field had expanded fivefold to 75 providers, and the median agentic cache rate had climbed to 91%. Sixty-one of those 75 providers were above 80%, and 41 topped 90%, led by DeepSeek (99%), Databricks (98%), Pareto Inference (98%), and Inferact vLLM (96%). Some of the individual turnarounds were dramatic: SiliconFlow went from 16% in January to 91% in November, and NVIDIA climbed from 11% in June to 91% by November.

到 11 月，达标服务商数量扩大了五倍至 75 家，Agent 缓存命中率中位数攀升至 91%。这 75 家中有 61 家超过 80%，41 家突破 90%，其中 DeepSeek（99%）、Databricks（98%）、Pareto Inference（98%）和 Inferact vLLM（96%）位居前列。部分服务商的逆袭堪称戏剧性：SiliconFlow 从 1 月的 16% 飙升至 11 月的 91%，NVIDIA 也从 6 月的 11% 跃升至 11 月的 91%。

Had agentic cache rate remained flat over the year, OpenRouter customers would have been hit with hundreds of millions in increased costs.

如果 Agent 缓存命中率在全年保持原地踏步，OpenRouter 的客户今年将不得不额外承担数亿美元的推理成本。

### Fig. V.4: Open-weight tokens grew faster and prices declined further / 图 V.4：开源权重 Token 增速更快且价格降幅更大

Change in weekly paid tokens, total spend, and price per token, indexed to the week of Jan 5.

以 1 月 5 日当周为基准的周度付费 Token 量、总支出及每 Token 单价变化趋势。

![Fig. V.4: Open-weight tokens grew faster and prices declined further](images/fig-V_4.png)

The second driver of token price decline was a classic mix shift. Between early January and late November, paid open-weight tokens exploded 123×, compared with 15× for closed-weight models. Paid spend followed the same direction on a smaller scale, growing 26× for open-weight models and more than 6× for closed-weight.

Token 单价下降的第二个驱动力是经典的结构迁移（mix shift）。1 月初至 11 月底，付费开源权重 Token 暴涨了 123 倍，而闭源权重模型增长了 15 倍。付费支出也呈现同向但幅度更小的增长：开源权重模型支出增长 26 倍，闭源权重模型增长超过 6 倍。

Both sides of the market got much cheaper on their own: blended price per token fell 79% for open-weight models and 58% for closed-weight. Yet the overall platform price fell 84%, more than either group individually. Because open-weight models started much cheaper and grew about eight times faster in volume, the shift of traffic toward them pulled the platform average down faster than either group's own price fell.

两大阵营各自也都变得便宜得多：开源权重模型混合单价下降 79%，闭源权重模型下降 58%。但全平台整体均价降幅达到 84%，比两个阵营各自的降幅都要大。原因在于开源权重模型起步价本就低得多，用量增速又是闭源的约八倍，流量向其大规模迁移从而把全平台均价拉低得比任一阵营自身降幅更陡。

### Fig. V.5: Agentic keys now send 94 input tokens per output token / 图 V.5：Agent 密钥如今每生成 1 个输出 Token 对应发送 94 个输入 Token

Paid input tokens divided by output tokens, split by key type.

按密钥类型划分的付费输入 Token 与输出 Token 之比。

![Fig. V.5: Agentic keys now send 94 input tokens per output token](images/fig-V_5.png)

The third big driver comes from the shape of agentic traffic. Because output tokens cost several times more than input tokens (and 28× as much as cached input), sending more input for every token of output mechanically lowers a customer's blended price.

第三个重要驱动因素来自 Agent 流量本身的形态特征。由于输出 Token 的价格是输入 Token 的数倍（更是缓存输入 Token 的 28 倍），每生成 1 个输出 Token 所对应的输入 Token 越多，在算术上就会自然拉低客户的混合均价。

Across all paid traffic, the ratio of input to output tokens roughly quadrupled, from 11.5 in early January to 45.7 by late November. Human keys experienced almost none of that shift as they hovered around 8 input tokens per output token all year. Agentic keys drove essentially the entirety of the change from an average of 61 input tokens per output token in January to 94 in November.

在全平台所有付费流量中，输入与输出 Token 之比翻了近四倍，从 1 月初的 11.5 升至 11 月底的 45.7。人类密钥全年几乎没有发生这种变化，始终维持在每输出 1 Token 对应约 8 个输入 Token 的水平。几乎全部变化都由 Agent 密钥驱动——其输入输出比从 1 月的均值 61 攀升至 11 月的 94。

### Fig. V.6: 7 of 11 successor models launch at lower list prices / 图 V.6：11 款继任模型中有 7 款以更低标价发布

List price per 1M tokens of each family’s most-used January model and its November successor, priced at the January platform input, output, and cache mix.

各模型家族 1 月主力模型与其 11 月继任模型按 1 月全平台输入、输出与缓存比例折算的每百万 Token 标价对比。

![Fig. V.6: 7 of 11 successor models launch at lower list prices](images/fig-V_6.png)

Finally we arrive at list prices themselves. Model labs rarely discount an existing model. They prefer to reset pricing when they ship a successor. Across 11 major model families (comparing each family's top January model to its November successor at January's platform token mix), seven launched cheaper.

最后来看标价本身。模型实验室很少直接对已发布的老模型打折，它们更倾向于在推出下一代模型时重新设定价格体系。在 11 个主要模型家族中（以 1 月平台统一的 Token 结构为基准，对比各家族 1 月最常用模型与 11 月继任模型），有 7 款新模型定价更低。

The steepest cuts landed in the smaller, high-volume tiers: Haiku 5.5 led the way at 85% below Haiku 4.5 ($1.08 to $0.16 per million tokens), GPT-6 Luna launched 68% below GPT-5 mini ($0.33 to $0.11), and DeepSeek V4.1 Flash 1017 arrived 37% below V3.2 ($0.25 to $0.16). Even Anthropic's flagship tiers stepped down, with Sonnet 5.5 down 34% and Opus 5.5 down 20%.

降幅最大的主要集中在高吞吐的轻量级档位：Haiku 5.5 领跌，较 Haiku 4.5 降价 85%（从每百万 Token $1.08 降至 $0.16）；GPT-6 Luna 较 GPT-5 mini 降价 68%（$0.33 降至 $0.11）；DeepSeek V4.1 Flash 1017 较 V3.2 降价 37%（$0.25 降至 $0.16）。即便是 Anthropic 的旗舰档位也在下调，Sonnet 5.5 降价 34%，Opus 5.5 降价 20%。

Prices can and do increase as well, as labs push upmarket with more capable releases. Moonshot AI's Kimi K3.1 Pro launched 175% higher than Kimi K2 ($0.69 to $1.91), Gemini 3.8 Flash rose 38% over Gemini 3 Flash, and Z.ai's GLM 5.3 climbed 36% above GLM 4.7.

不过，随着实验室推出能力更强的高端产品，定价也同样会上涨。Moonshot AI 的 Kimi K3.1 Pro 发布价较 Kimi K2 高出 175%（从 $0.69 涨至 $1.91），Gemini 3.8 Flash 较 Gemini 3 Flash 上涨 38%，Z.ai 的 GLM 5.3 也比 GLM 4.7 高出 36%。

### Fig. V.7: Each lab saw prices fall for different reasons / 图 V.7：各实验室单价下跌的动因各不相同

Blended price per 1M paid tokens by lab. The model category combines list price cuts, the open vs. closed mix, and newer models.

按实验室划分的每百万付费 Token 混合均价变化。「模型」类别综合了标价下调、开源/闭源组合及新模型迁移。

![Fig. V.7: Each lab saw prices fall for different reasons](images/fig-V_7.png)

Every major lab saw price per 1M tokens fall in 2026, yet no two labs got there the same way.

2026 年，每一家主流实验室的每百万 Token 均价都有所下降，但没有任何两家的路径是完全相同的。

DeepSeek saw the sharpest drop of all, dropping 90% from $0.34 to $0.03 per million tokens, driven by cheaper new releases (−43 percentage points of the change) and a massive leap in caching (its cache rate jumped from 8% to 91%).

DeepSeek 降幅最大，从每百万 Token $0.34 暴跌 90% 至 $0.03，主要得益于更便宜的新品发布（贡献 −43 个百分点）以及缓存命中率的巨大飞跃（从 8% 飙升至 91%）。

Anthropic fell 70% ($2.72 to $0.82) and is a great example of the interplay between price cuts and token traffic. List price declines on Haiku 5.5, Sonnet 5.5, and Opus 5.5 combined to cut prices by 31 points (led by Opus at -18 points). Meanwhile, traffic shifted in both directions at once. On the expensive end, Opus grew from 30% to 47% of Anthropic's tokens (and even pricier Fable took 6%). However, cost-effective Haiku also more than doubled from 11% to 24%, leaving family mix at effectively zero.

Anthropic 下降了 70%（从 $2.72 降至 $0.82），完美体现了标价下调与流量迁移之间的博弈。Haiku 5.5、Sonnet 5.5 和 Opus 5.5 的标价下调合计拉低了 31 个百分点（其中 Opus 贡献 -18 个百分点）。与此同时，流量同时向高端和低端两头移动：在高端侧，Opus 占 Anthropic 总 Token 的比例从 30% 升至 47%（更贵的 Fable 也占了 6%）；但性价比更高的 Haiku 也翻倍有余，从 11% 增至 24%，两者抵消使家族内部结构变化的影响几乎归零。

Moonshot AI moved upmarket with Kimi K3 and K3.1 Pro added 62 percentage points to its price change, yet higher cache rates (37% to 91%) and input-heavy coding traffic pulled its effective price down 30% anyway ($0.63 to $0.44).

Moonshot AI 凭借 Kimi K3 与 K3.1 Pro 向高端迈进，给价格变化带来了 +62 个百分点的拉升，但更高的缓存命中率（从 37% 升至 91%）以及偏重输入的编程流量仍把它的有效均价整体拉低了 30%（从 $0.63 降至 $0.44）。

Google fell the least, down 27% ($0.72 to $0.52), held back by pricier newer models (+9 points) and a smaller caching gain (29% to 51%) across its more human-heavy traffic.

Google 降幅最小，仅下降 27%（从 $0.72 降至 $0.52），拖累因素在于较贵的新模型（+9 个百分点）以及其偏重人类交互的流量中相对有限的缓存提升（29% 升至 51%）。

### Fig. V.8: Agentic traffic saw larger price declines than human traffic / 图 V.8：Agent 流量的单价降幅远大于人类流量

Blended price per 1M paid tokens split by API key type.

按 API 密钥类型拆分的每百万付费 Token 混合均价。

![Fig. V.8: Agentic traffic saw larger price declines than human traffic](images/fig-V_8.png)

Splitting the price drop by key type shows how agentic traffic flipped from the most expensive workload on OpenRouter to the cheapest.

按密钥类型拆解价格降幅可以清楚看到，Agent 流量是如何从 OpenRouter 上最昂贵的工作负载逆转为最便宜的。

In the first week of January, agentic keys paid $1.00 per million tokens, more than human keys at $0.82. By November, agentic keys were down 88% to $0.12, less than a third of what human keys paid. For agentic keys, the move to open-weight models and higher cache rates carried almost equal weight. Human keys saw much smaller gains from caching and open-weight models, relying mainly on newer models (-24 points) for their savings.

1 月第一周，Agent 密钥每百万 Token 需支付 $1.00，高于人类密钥的 $0.82。到了 11 月，Agent 密钥暴跌 88% 至 $0.12，不到人类密钥支付单价的三分之一。对 Agent 密钥而言，转向开源权重模型与提高缓存命中率几乎发挥了同等重要的作用；而人类密钥从缓存和开源模型中获得的红利要小得多，降本主要依靠迁移到更新模型（贡献 -24 个百分点）。

### Fig. V.9: Media creation remains costly per 1M tokens / 图 V.9：媒体生成类任务的每百万 Token 成本依然高昂

Share of classified tokens vs. average price per 1M tokens. Bubble size shows the number of requests.

各任务在可分类 Token 中的占比对比每百万 Token 平均价格（气泡大小代表请求数）。

![Fig. V.9: Media creation remains costly per 1M tokens](images/fig-V_9.png)

Across 39 tasks in our taxonomy, effective token prices span more than two orders of magnitude, from $0.05 per million tokens for embeddings to $10.87 for speech transcription.

在我们分类体系的 39 项细分任务中，有效 Token 单价横跨两个多数量级，从向量嵌入（embeddings）的每百万 Token $0.05，一直到语音转录的 $10.87。

Most high-volume text work clusters in a tight band between $0.07 and $0.28 per million tokens. Software implementation (the largest task, at 18% of classified tokens) averaged $0.15, debugging averaged $0.12, and classification and tagging (the second largest, at 16%) averaged $0.10.

绝大多数高频文本任务集中在每百万 Token $0.07 至 $0.28 的狭小区间内。软件实现（第一大任务，占可分类 Token 的 18%）均价为 $0.15，代码调试均价 $0.12，分类与打标（第二大任务，占 16%）均价为 $0.10。

Media workloads sit in an entirely different price regime: image generation averaged $3.15 per million tokens, video generation $6.32, speech synthesis $9.53, and speech transcription $10.87. Media accounted for 12% of classified spend despite generating barely 1% of tokens.

媒体类工作负载则完全处于另一个价格维度：图像生成均价高达每百万 Token $3.15，视频生成 $6.32，语音合成 $9.53，语音转录 $10.87。尽管媒体任务只产生了不到 1% 的 Token，却吸走了可分类总支出的 12%。

Among pure text workloads, math and logic is the lone outlier at $1.01 per million tokens, more than 6× the blended price of software implementation. It appears solving advanced math requires heavy use of frontier models and long reasoning traces.

在纯文本任务中，数学与逻辑推理是唯一的异常高价项，达到每百万 Token $1.01，超过软件实现均价的 6 倍。可见求解高难度数学问题高度依赖前沿模型与超长推理链路。

### Fig. V.10: The cheapest model in a lab’s family is not always the most used / 图 V.10：同一实验室家族中最便宜的模型并不总是最常用的

Models with paid traffic for the ten largest labs, Oct 5–Nov 1. Each row is a lab, ordered from highest to lowest token-weighted average price. Each bubble is one model, placed by blended price per 1M paid tokens (log scale). Paid usage only (see VIII.2).

10 月 5 日至 11 月 1 日期间前十大实验室有付费流量的模型分布。每行代表一家实验室，按 Token 加权平均价格从高到低排列；每个气泡代表一款模型，横轴为其每百万付费 Token 混合均价（对数刻度）。仅含付费流量（口径见 VIII.2）。

![Fig. V.10: The cheapest model in a lab’s family is not always the most used](images/fig-V_10.png)

These are the ten largest labs on OpenRouter by tokens. Average prices (on a token-weighted basis) span a 36× range, from $0.98 per million paid tokens at xAI and $0.86 at Anthropic down to $0.027 at MiniMax.

这是 OpenRouter 上按 Token 量排名的前十大实验室。按 Token 加权计算的平均单价跨度高达 36 倍，从 xAI 的每百万付费 Token $0.98、Anthropic 的 $0.86，一直低至 MiniMax 的 $0.027。

At six of the ten labs, traffic pools at the very bottom of the price ladder. MiniMax M3.1 Flash ($0.003 per million tokens) carried 81% of MiniMax's tokens in the four weeks to November 1. DeepSeek's two cheapest Flash releases ($0.023 and $0.038) combined for 84% of its 230 trillion tokens. Even OpenAI, with an enormous catalog of 53 paid models stretching from $0.05 to $19.25, follows the same pattern: its cheapest model, GPT-6 Luna ($0.052), accounted for 45% of its tokens.

在十家实验室中的六家里，流量高度集中在价格阶梯的最底端。截至 11 月 1 日的四周内，MiniMax M3.1 Flash（每百万 Token $0.003）承载了 MiniMax 81% 的 Token；DeepSeek 最便宜的两款 Flash 模型（$0.023 与 $0.038）合计吸收了其 230 万亿 Token 中的 84%。即便是拥有从 $0.05 到 $19.25 共 53 款庞大付费模型目录的 OpenAI 也遵循同一规律：其最便宜的 GPT-6 Luna（$0.052）占了其总 Token 的 45%。

But some labs see much less correlation between price and token volume. At Anthropic, the flagship Claude Opus 5.5 ($0.85) handled 47% of the lab's tokens, three times the share of Haiku 5.5. Google's top model, Gemini 3.8 Flash ($0.48, 28% of its tokens), sits well above its cheaper Gemma and Flash Lite options, while Grok 4.7 ($0.89) carried two-thirds of xAI's volume.

但也有部分实验室的价格与 Token 用量之间相关性弱得多。在 Anthropic，旗舰模型 Claude Opus 5.5（$0.85）处理了该实验室 47% 的 Token，是 Haiku 5.5 份额的三倍。Google 用量最高的主力模型 Gemini 3.8 Flash（$0.48，占其 Token 的 28%）明显高于更便宜的 Gemma 与 Flash Lite 选项；而在 xAI，Grok 4.7（$0.89）承载了三分之二的用量。

Most shockingly, Moonshot AI's Kimi K3 ($0.66) drove 70% of its tokens. An open-weight lab averaged a higher blended price ($0.59) than both Google ($0.56) and OpenAI ($0.36). The automatic assumption that open-weight implies cheap and closed-weight denotes expensive is less and less applicable these days.

最令人惊讶的是 Moonshot AI：Kimi K3（$0.66）贡献了其 70% 的 Token，令这家开源权重实验室的混合均价（$0.59）甚至高于 Google（$0.56）和 OpenAI（$0.36）。「开源权重就一定便宜、闭源就一定昂贵」的刻板印象如今已越来越站不住脚。

### Fig. V.11: Tokens up 52× in 2026, spend up 8.4× / 图 V.11：2026 年 Token 用量增长 52 倍，支出增长 8.4 倍

Weekly paid tokens, spend, and average price per token, indexed to the week of Jan 5 (1×), through the week of Nov 23. Paid usage only: excludes free models, bring-your-own-key (BYOK) traffic, resellers, and internal accounts (see VIII.2).

以 1 月 5 日当周为基准（1×）的周度付费 Token、支出及每 Token 均价指数，统计截至 11 月 23 日当周。仅含付费流量：排除免费模型、自带密钥（BYOK）流量、分销商及内部账号（见 VIII.2）。

![Fig. V.11: Tokens up 52× in 2026, spend up 8.4×](images/fig-V_11.png)

For the first nine months of 2026, AI resembled a textbook case of the Jevons paradox. As blended token prices fell, developers kept finding new workflows to automate, pushing aggregate spending up alongside token usage. From the week of January 5 to the week of November 23, paid tokens grew 52×, price per token fell 84%, and total paid spend climbed 8.4×.

2026 年的前九个月，AI 宛如杰文斯悖论（Jevons paradox）的教科书级案例：随着混合 Token 单价下降，开发者不断发掘出可自动化的新工作流，进而推高了总支出与总用量的双双攀升。从 1 月 5 日当周到 11 月 23 日当周，付费 Token 增长了 52 倍，每 Token 单价下降 84%，总付费支出攀升了 8.4 倍。

There's been a bit of a wobble since. Weekly paid spend reached 8.2× January in the week of October 5 and then flattened for six weeks, sitting at 7.6× on November 16 even as paid tokens rose from 31× to 44×. Spend only passed its October level in the last week of November. Viewed in a month-over-month growth perspective, the divergence is stark: spend growth hovered in low-single digits by late November while token growth stayed at 33%.

不过此后走势出现了一些波动。周度付费支出在 10 月 5 日当周达到 1 月水平的 8.2 倍后横盘了六周，到 11 月 16 日仍停留在 7.6 倍，而同期付费 Token 却从 31 倍继续涨至 44 倍；直到 11 月最后一周，支出才重新超越 10 月高点。从环比增速来看，这一背离更加刺眼：到 11 月底，支出环比增速徘徊在低个位数，而 Token 环比增速依然维持在 33%。

There's a distinct possibility that developers and businesses simply got more disciplined about AI budgets after months of rapid expansion, or that ultra-cheap agentic models like DeepSeek V4.1 Flash 1017 temporarily absorbed demand that would otherwise have gone to pricier tiers. We've seen this before. Weekly spend also stalled for about six weeks in October and November 2025, and for about seven weeks at the end of 2024. Both times it roughly quadrupled over the next four months.

这很可能是因为开发者和企业在经历数月高速扩张后开始更有纪律地管理 AI 预算，也可能是 DeepSeek V4.1 Flash 1017 这类超低价 Agent 模型暂时承接了原本会流向高价档位的需求。我们此前也曾见过类似周期：周度支出在 2025 年 10–11 月曾停滞约六周，2024 年底也曾停滞约七周——而那两次停滞之后，支出均在随后的四个月内翻了大约四倍。

Jevons paradox holds that added aggregate consumption can more than offset initial savings—but it doesn't say over what timeframe. We may see this relationship between spending, tokens, and price change drastically over time and yet still fulfill the paradox's definition in the long run.

杰文斯悖论指出，需求总量的膨胀最终会超过单位成本下降带来的节省——但它并未限定这发生在多长的时间尺度内。支出、Token 用量与价格之间的关系在短期内或许会剧烈摆动，但从长期来看仍可能印证这一悖论。

## Part VI: Inference marketplace / 第六部分：推理服务市场

**65 → 108** inference providers serving traffic, Dec 2025 vs. Nov 2026 / 2025 年 12 月至 2026 年 11 月，实际承载流量的推理服务商从 65 家增至 108 家

### Fig. VI.1: Open-weight traffic is served by ever more providers / 图 VI.1：越来越多的服务商参与承载开源权重流量

Providers serving each open-weight model with traffic, monthly. The purple dashed line is the 90th percentile: only one in ten open-weight models has more providers.

每月为各款有流量的开源权重模型提供服务的推理商数量。紫色虚线为第 90 百分位线：仅有十分之一的开源权重模型拥有更多服务商。

![Fig. VI.1: Open-weight traffic is served by ever more providers](images/fig-VI_1.png)

Once a lab publishes its weights, anyone with GPUs can compete to serve them. In November, 50 different providers served DeepSeek V4.1 Flash 1017 on OpenRouter.

一旦模型实验室公开发布权重，任何拥有 GPU 算力的服务商都可以加入推理服务竞争。11 月份，OpenRouter 上共有 50 家不同服务商同时提供 DeepSeek V4.1 Flash 1017 的推理服务。

Between December 2025 and November 2026, the number of inference providers serving traffic on OpenRouter grew from 65 to 108. Those providers are not spread evenly across the catalog. The average open-weight model went from 3.3 providers in December to 4.4 in November. Weight that same average by token volume, however, and it quadrupled from 9 providers to 38.

2025 年 12 月至 2026 年 11 月间，OpenRouter 上实际承接流量的推理服务商从 65 家增至 108 家。但这些服务商在模型目录上的分布极不均衡：平均每款开源权重模型的服务商数量仅从 12 月的 3.3 家增至 11 月的 4.4 家；然而按 Token 用量加权计算，这一均值却翻了四倍多，从 9 家跃升至 38 家。

Inference clouds are following the same power law as developers in many ways. Rather than hosting an expanding long tail of releases, providers are swarming the handful of blockbuster open-weight models where agentic volume lives today.

推理云服务商在很多方面同样遵循着与开发者一致的幂律分布。与其托管不断膨胀的长尾模型，不如蜂拥而上承接少数几款吸纳了当前 Agent 核心流量的爆款开源权重模型。

This is a double-edged sword, of course. While it's impressive to watch cost fall and quality rise in the most competitive inference markets, there is some worry that new models will fail to make an impact simply due to lack of available compute.

当然，这是一把双刃剑。在竞争最激烈的推理市场中，成本持续走低、质量节节攀升固然令人振奋，但也令人担忧一些新发布的模型可能会仅仅因为缺乏足够的可用算力部署而难以打开局面。

### Fig. VI.2: DeepSeek V4.1 Flash 1017 has 50 providers and a 17× price range / 图 VI.2：DeepSeek V4.1 Flash 1017 拥有 50 家服务商，价差高达 17 倍

Effective price per 1M tokens by provider serving DeepSeek V4.1 Flash. One bubble per provider; size = total tokens.

按提供 DeepSeek V4.1 Flash 服务的推理商划分的每百万 Token 有效单价。每个气泡代表一家服务商，气泡大小对应总 Token 量。

![Fig. VI.2: DeepSeek V4.1 Flash 1017 has 50 providers and a 17× price range](images/fig-VI_2.png)

One model, 50 providers all serving the exact same weights. It'd be reasonable to assume that prices would converge on a single commodity rate, but that hasn't taken place. Between October 31 and November 30, effective prices spanned nearly 17×, from $0.0064 to $0.107 per million tokens, with a token-weighted average of $0.019.

同一款模型、完全相同的权重，由 50 家服务商同时提供服务。按常理推断，价格应当趋同为一个标准化的商品均价——但现实并非如此。10 月 31 日至 11 月 30 日期间，各家有效单价跨度接近 17 倍，从每百万 Token $0.0064 到 $0.107 不等，Token 加权均价为 $0.019。

Open-weight inference is not a simple race to the lowest sticker price. Speed, uptime, cache hit rates, and available capacity in combination decide where requests are routed. Minute-to-minute swings in performance can also send tokens to new providers on a dime. Then there's the added layer of capacity, as almost no single provider can handle the entire inference load by itself.

开源权重推理绝非简单的「最低标价竞速」。生成速度、服务稳定性、缓存命中率以及可用容量共同决定了请求的路由去向。即便是分钟级别的性能波动，也会让流量瞬间切换至新的服务商；此外还存在产能上限问题，几乎没有任何一家服务商能够凭一己之力吞下全部推理负载。

### Fig. VI.3: The models with high traffic have the most provider attention / 图 VI.3：高流量模型吸引了最多的服务商关注

Open-weight models by cost and provider count; bubble size = total tokens.

按成本与服务商数量分布的开源权重模型（气泡大小代表总 Token 量）。

![Fig. VI.3: The models with high traffic have the most provider attention](images/fig-VI_3.png)

Perhaps unsurprisingly, models with strong token traffic are the most attractive for inference providers to serve.

毫不意外，Token 流量巨大的模型对推理服务商最具吸引力。

Yes, the most crowded models are often remarkably cheap: DeepSeek V4.1 Flash (41 providers at $0.04), DeepSeek V4.1 Flash 1017 (38 providers at $0.02), and GLM 5.3 Flash (42 providers at $0.06).

诚然，服务商最扎堆的模型往往极其便宜：DeepSeek V4.1 Flash（41 家服务商，均价 $0.04）、DeepSeek V4.1 Flash 1017（38 家，$0.02）以及 GLM 5.3 Flash（42 家，$0.06）。

But low prices aren't what draw the crowd. GLM 5.3 had the most providers on the platform (43) and still averaged $0.22, while Kimi K3 drew 24 providers at $0.59. Meanwhile, some of the cheapest models on OpenRouter—tiny specialists under a fifth of a cent per million tokens—ran on just one or two providers.

但真正吸引服务商蜂拥而至的并不是低价本身。GLM 5.3 在全平台拥有最多服务商（43 家），均价依然达到 $0.22；Kimi K3 均价高达 $0.59，同样吸引了 24 家服务商。反观 OpenRouter 上一些最便宜的模型——每百万 Token 不到 0.2 美分的超轻量专用模型——往往只有一两家服务商提供服务。

Price still matters at launch: a new model (and its providers) needs a competitive price per token to be considered for developer workloads at all. Once a model wins traffic, though, providers follow the volume, whatever it costs.

发布初期，价格仍然至关重要：新模型及其服务商必须具备有竞争力的每 Token 价格，才能进入开发者的选型视野。但一旦某款模型赢得了流量，无论定价几何，服务商都会追随流量而来。

### Fig. VI.4: No single provider has a permanent lead / 图 VI.4：没有哪家服务商能够永远领跑

Rank among the top providers by share of open-weight tokens served monthly on OpenRouter.

按月度承载 OpenRouter 开源权重 Token 份额统计的头部服务商排名变化。

![Fig. VI.4: No single provider has a permanent lead](images/fig-VI_4.png)

Topping the open-weight provider leaderboard on any given day is tough. Over a full year, the leaderboard sees a lot of variety.

在任何一天登上开源权重推理服务商榜首都绝非易事；拉长到一整年来看，榜单更是频繁洗牌。

Among the seven largest open-weight inference providers in recent months, six held the number 1 spot for at least one month since last December. MiniMax led four months in the first half of the year before falling to sixth by November. Novita led in January, May, and July, then slid to seventh by October. Relace wasn't even in the top group until August, then vaulted straight to first in September, and sat fifth a month later. Even DeepInfra, who managed to open and close the period on top, dropped as low as fifth in between.

在近几个月排名前七的开源权重推理服务商中，有六家自去年 12 月以来都曾至少在一个月登顶第一。MiniMax 上半年有四个月位居榜首，到 11 月跌至第六；Novita 在 1 月、5 月和 7 月领跑，10 月滑落至第七；Relace 直到 8 月前甚至未进入第一梯队，9 月却一跃登顶，一个月后又回落至第五；就连期初和期末均占据榜首的 DeepInfra，期间也曾一度跌至第五。

Every time a new flagship model launches, this ranking resets around whichever providers can spin up expansive, fast, well-cached capacity.

每当一款新的旗舰级模型发布，这一排名就会围绕「谁能最先拉起大规模、高速且高缓存命中率的推理产能」而重新洗牌。

### Fig. VI.5: The live marketplace incentivizes faster, higher quality tokens / 图 VI.5：实时交易市场激励更快、更高质量的 Token 供给

Each dot is one provider endpoint, daily, Oct 11–Nov 30. Green zone = where the router sends the bulk of requests.

每个圆点代表一个服务商端点在 10 月 11 日至 11 月 30 日期间的每日表现。绿色区域表示路由器将绝大多数请求发往的区间。

![Fig. VI.5: The live marketplace incentivizes faster, higher quality tokens](images/fig-VI_5.png)

To see why those rankings churn so quickly, it helps to look to the details of how requests get routed. Until October, OpenRouter's default router ranked providers primarily on input token price. That pushed prices down, but with some unintended consequences: cheap endpoints won traffic even if they became slow or unreliable and a low input price didn't always translate into a low effective cost once cached and output tokens were counted.

要理解这些排名为何更迭得如此迅速，不妨看看请求路由的具体机制。今年 10 月之前，OpenRouter 的默认路由器主要按输入 Token 价格对服务商排序。这虽然压低了价格，却带来了一些意料之外的副作用：哪怕某些低价端点变得缓慢或不稳定，依然能抢到流量；而且算上缓存与输出 Token 后，低输入价格并不一定意味着低有效总成本。

In late October, we rebuilt the router around a simple question: what does a good answer actually cost? Instead of sticker price alone, the new routing algorithm tracks each endpoint's real-time Routing Cost across realized effective price (including cache hit rates), speed (time to first token and throughput), reliability, rate limits, and output quality (such as well-formed tool calls).

10 月底，我们围绕一个朴素的问题重构了路由器：「获得一个高质量回答的实际成本究竟是多少？」新路由算法不再只看表面标价，而是实时追踪每个端点的综合路由成本（Routing Cost），涵盖实付有效价格（含缓存命中率）、速度（首字延迟与吞吐量）、稳定性、限流情况以及输出质量（如工具调用格式是否规范）。

The green zone above shows that marketplace incentive in motion. Endpoints inside the zone (within 1.3× of the best endpoint's expected total cost) capture the bulk of requests, which means a faster, more reliable provider can charge more and still win volume. After the new router rolled out across 100% of traffic in mid-October and expanded to all models in early November, the competitive band tightened dramatically.

图中的绿色区域直观展示了这一市场激励机制的运作：处于该区间内的端点（期望总成本在最优端点的 1.3 倍以内）拿下了绝大多数请求，这意味着速度更快、更稳定的服务商即便收费更高，依然能赢得流量。自 10 月中旬新路由器覆盖 100% 流量并在 11 月初推广至全平台所有模型后，竞争区间显著收紧。

Providers responded. On both models, roughly half of all active providers (27 of 51 on DeepSeek V4.1 Flash 1017, and 22 of 41 on GLM 5.3 Flash) broke into the green zone on at least one day in November. That's even more impressive when you consider that the green zone itself has shifted down and to the right, requiring higher speeds and lower all-in price per token across the board.

服务商们迅速做出了响应。在这两款模型上，约半数活跃服务商（DeepSeek V4.1 Flash 1017 为 51 家中的 27 家，GLM 5.3 Flash 为 41 家中的 22 家）在 11 月至少有一天成功闯入绿色区域。更令人瞩目的是，绿色区域本身也在持续向「右下方」移动——全面要求更高的生成速度与更低的综合单价。

We expect that future iterations of the routing incentive structure will continue to drive prices down across open-weight models and reward the best inference providers with a higher share of potential tokens.

我们预期，未来路由激励机制的持续迭代将继续压低开源权重模型的推理价格，并把更高比例的潜在流量奖励给最优秀的推理服务商。

## Part VII: AI in organizations / 第七部分：组织中的 AI 应用

**3.2 → 4.6** average models used per paid account, Jan vs. Nov 2026 / 2026 年 1 月至 11 月，单个付费账号平均使用的模型数从 3.2 款增至 4.6 款

### Fig. VII.1: The most multi-model AI startups now use 19 models a month / 图 VII.1：多模型程度最高的 AI 初创企业如今每月使用 19 款模型

Distinct models (or labs) each paid account used per calendar month, Jan–Nov 2026, by customer type. AI startups are private companies identified as AI companies; enterprises are managed accounts and organizations with 500+ employees; developers are other accounts with coding signals (coding-app traffic, heavy tool calling, or an engineering title). The median account uses more models than half of its segment, and the 90th percentile account uses more than nine in ten.

2026 年 1 月至 11 月，按客户类型统计每个付费账号单自然月使用的不同模型（或实验室）数量。AI 初创企业指经识别的私营 AI 公司；大型企业指受管账号及 500 人以上组织；开发者指具备编程信号（编程应用流量、高频工具调用或工程类头衔）的其他账号。中位数账号使用模型数超过同组一半客户，第 90 百分位账号超过同组九成客户。

![Fig. VII.1: The most multi-model AI startups now use 19 models a month](images/fig-VII_1.png)

As may be expected of OpenRouter users, single-model accounts are few and far between. Between January and November 2026, the average paid account on OpenRouter expanded from 3.2 models to 4.6.

正如人们对 OpenRouter 用户的预期，只使用单一模型的账号寥寥无几。2026 年 1 月至 11 月间，OpenRouter 单个付费账号平均使用的模型数量从 3.2 款增加到 4.6 款。

Even at the median, multi-model routing is already the norm: the typical startup ran 4 models across 3 labs in October and the typical enterprise ran 3 models across 2 labs.

即便看中位数，多模型路由也已成为常态：10 月份，典型 AI 初创企业运行来自 3 家实验室的 4 款模型，典型大型企业则运行来自 2 家实验室的 3 款模型。

By November, the top tenth of startups (90th percentile) were routing across 19 models and 8 labs in a single month, up from 15 models and 7 labs in January. The top tenth of enterprises climbed right alongside them, rising from 14 models to 18.

到 11 月，排名前 10%（第 90 百分位）的 AI 初创企业单月跨 8 家实验室调用 19 款模型，高于 1 月份的 15 款模型与 7 家实验室；排名前 10% 的大型企业紧随其后，从 14 款增至 18 款。

Even as the number of models per company rises, organizations will often keep the majority of their usage on a single model. This hub-and-spoke approach, where one model serves as the "daily driver" and others fan out to specific workloads, applies to about 60% of the organizations on OpenRouter today.

尽管每家公司接入的模型数量不断攀升，组织通常仍会把大部分用量集中在某一款主力模型上。这种「中心辐射式（hub-and-spoke）」策略——以一款模型作为主力日常引擎，再将特定负载分发给其他模型——目前适用于 OpenRouter 上约 60% 的组织客户。

### Fig. VII.2: 57% of enterprises used more tokens in November than June, yet nearly a third saw spending fall / 图 VII.2：57% 的大型企业在 11 月使用了更多 Token，但近三分之一反而支出下降

Enterprise accounts (managed accounts and organizations with 500+ employees) with $100 in spend in June and November. An account spent more if its spending rose at least 10%.

6 月与 11 月支出均达 $100 的大型企业账号（受管账号及 500 人以上组织）。支出增幅至少达到 10% 才计为支出增加。

![Fig. VII.2: 57% of enterprises used more tokens in November than June, yet nearly a third saw spending fall](images/fig-VII_2.png)

In a more narrow experiment, we tracked 2,734 enterprise accounts that spent at least $100 in June, were still paying in November, and moved their daily paid token volume by at least 10% in either direction. 57% of those accounts sent more tokens per day in November than they did in June. Yet 31% of those growing accounts spent the same or less to do it.

在一项更聚焦的追踪实验中，我们跟踪了 2,734 家在 6 月支出至少 $100、11 月仍在付费且日均付费 Token 变动幅度至少达 10% 的大型企业账号。其中 57% 的账号在 11 月的日均 Token 用量高于 6 月，但在这些用量增长的企业中，有 31% 的账号支出反而持平甚至有所下降。

Startups were close behind: 52% sent more tokens in November than in June, and a third of those growing startups spent the same or less.

AI 初创企业表现相近：52% 的初创企业在 11 月发送了比 6 月更多的 Token，其中三分之一的用量增长企业支出持平或更低。

This is the payoff of a competitive multi-model market: AI usage can grow substantially while spend growth slows or even reverses.

这正是充分竞争的多模型市场所带来的红利：AI 用量可以大幅增长，而总支出的增速却得以放缓甚至实现负增长。

### Fig. VII.3: Which limits do organizations care about most? / 图 VII.3：组织最关注哪些护栏限制？

Share of guardrails by customer type.

按客户类型统计的各类护栏规则占比。

![Fig. VII.3: Which limits do organizations care about most?](images/fig-VII_3.png)

Spend limits are the universal starting point, appearing in nearly half of all guardrails set by large organizations (49%), startups (46%), and developers (45%). Outside of simple spend caps, customers differ widely in their utilization of more targeted restrictions.

支出上限是所有客户的共同起点，出现在大型组织（49%）、初创企业（46%）和开发者（45%）近半数的护栏配置中。除了基础的预算封顶之外，不同客户群体对精细化管控规则的使用差异显著。

Large organizations lean heavily on zero data retention (ZDR; 37% of their guardrails), followed by model allow/block lists (27%) and provider controls (25%). Hobbyists reverse that order, putting provider allow/block lists first at 38% while enforcing ZDR in fewer than one in five guardrails.

大型组织高度倚重零数据留存（ZDR，占其护栏设置的 37%），其次是模型黑白名单（27%）和服务商管控（25%）。个人爱好者则顺序相反，将服务商黑白名单放在首位（38%），而强制开启 ZDR 的比例不到五分之一。

Strict data-region pinning remains rare everywhere, showing up in just 4% of guardrails even at large organizations (although demand for in-region routing has spiked in recent months).

严格的数据区域锁定在各类客户中依然很少见，即便在大型组织中也仅占 4% 的护栏配置（尽管近几个月区域内路由的需求激增）。

### Fig. VII.4: Spend limits are common and rarely reached / 图 VII.4：支出上限很常见，但极少被真正触及

100,000+ guardrails set a spend limit in October and % that hit said limit.

10 月份设置了支出上限的 10 万余条护栏规则及其实际触达上限的比例。

![Fig. VII.4: Spend limits are common and rarely reached](images/fig-VII_4.png)

43% of the 247,000 guardrails on OpenRouter set a spend limit. Yet in October, almost none of the active API keys under those limits ever tripped them.

OpenRouter 上 247,000 条护栏规则中有 43% 设置了支出上限。然而在 10 月份，受这些上限约束的活跃 API 密钥几乎从未真正触发过限制。

95% of spend-limited API keys stayed below 80% of their ceiling and only 2% actually hit it.

95% 的设限 API 密钥用量始终保持在上限的 80% 以下，真正触及上限的仅占 2%。

Perhaps the spend limits themselves are affecting usage within these guardrail accounts, but it's more likely that they are acting like circuit breakers. They exist to prevent unintended worst-case failures without throttling normal production traffic.

或许限额本身确实对这些账号的用量产生了一定约束，但更可能的情况是，它们扮演着「熔断器」的角色——旨在防止意外情况下的最坏损失，而不会在正常情况下扼杀生产流量。

### Fig. VII.5: ZDR is a prerequisite for more and more usage / 图 VII.5：ZDR 正成为越来越多流量的准入先决条件

Accounts with ZDR enforcement (current setting), monthly share.

强制启用 ZDR（按当前配置）的账号月度份额占比。

![Fig. VII.5: ZDR is a prerequisite for more and more usage](images/fig-VII_5.png)

Zero Data Retention (ZDR), which limits routing to inference providers that have committed not to log or retain prompts and completions, has become a default part of the enterprise AI approach.

零数据留存（ZDR）机制将请求路由严格限制在承诺不记录、不留存提示词与生成结果的推理服务商范围内，如今已成为企业级 AI 架构的默认标配。

The small sliver of accounts with ZDR enabled accounted for 16% of all tokens on OpenRouter and 22% of total spend (up from 9% of spend a year earlier).

尽管开启 ZDR 的账号数量只占很小一部分，却贡献了 OpenRouter 全平台 16% 的 Token 用量以及 22% 的总支出（高于一年前的 9%）。

ZDR is no longer a niche compliance feature. More than a fifth of every dollar spent on OpenRouter now comes from accounts with ZDR enabled. For inference providers chasing high-value enterprise workloads, supporting ZDR is a prerequisite rather than a differentiator.

ZDR 已不再是小众合规特性。OpenRouter 上每花出的 1 美元中，如今有超过五分之一来自开启 ZDR 的账号。对于渴望争夺高价值企业级工作负载的推理服务商而言，支持 ZDR 已经是一道门槛准入条件，而非加分项。

## Part VIII: Data and methodology / 第八部分：数据与方法论

**3.13Q** tokens and 209B generations, Dec 2025–Nov 2026 / 2025 年 12 月至 2026 年 11 月，累计处理 3130 万亿 Token 与 2090 亿次生成请求

### Fig. VIII.1: Year over year, tokens grew 2,365% and generations 595% / 图 VIII.1：同比来看，Token 增长 2,365%，生成请求增长 595%

![Fig. VIII.1: Year over year, tokens grew 2,365% and generations 595%](images/fig-VIII_1.png)

| Metric<br>指标 | Dec 2024–Nov 2025<br>2024 年 12 月–2025 年 11 月 | Dec 2025–Nov 2026<br>2025 年 12 月–2026 年 11 月 | Change<br>同比变化 |
| --- | --- | --- | --- |
| Tokens<br>Token 总量 | 127.1T | 3.13Q | +2,365% |
| Generations<br>生成请求数 | 30.1B | 209.3B | +595% |
| Models with any traffic in the year<br>年内有流量的模型数 | 489 | 832 | +70% |
| Providers serving<br>提供服务的推理商数 | 78 | 131 | +68% |
| Model × provider pairs (endpoints)<br>模型 × 服务商组合数（端点） | 1,437 | 3,073 | +114% |

### Fig. VIII.2: Definitions / 图 VIII.2：指标定义

![Fig. VIII.2: Definitions](images/fig-VIII_2.png)

| Term<br>术语 | Definition<br>定义说明 |
| --- | --- |
| Tokens<br>Token 总量 | Input plus output tokens<br>输入 Token 与输出 Token 之和 |
| Spend<br>支出 | What users were billed for inference, excluding BYOK<br>用户为推理服务实际被计费的金额，不含自带密钥（BYOK） |
| Generations<br>生成请求数 | Individual model requests: each API call that returns a response counts as one generation<br>单次模型请求：每次返回响应的 API 调用计为一次生成请求 |
| Blended price<br>混合均价 | Spend ÷ tokens, per 1M tokens<br>支出除以 Token 总量，按每百万 Token 计 |
| Paid usage (Part III)<br>付费流量（第三部分起口径） | Completions API only; excludes free models, BYOK, resellers, internal and banned accounts, and stealth models<br>仅统计 Completions API；排除免费模型、自带密钥（BYOK）、分销商、内部及封禁账号以及匿名测试模型 |
| Growth figures<br>增长指标 | Platform: 25× tokens, 9× spend, Dec–Nov year over year (Fig. II.1). Part III: 39× tokens, 7.6× spend, −81% price per token, calendar 2026 to the week of Nov 9<br>全平台口径（12 月至次年 11 月同比）：Token 增长 25 倍，支出增长 9 倍（图 II.1）。第三部分口径（2026 自然年至 11 月 9 日当周）：Token 增长 39 倍，支出增长 7.6 倍，每 Token 单价下降 81% |
| Price decomposition<br>价格拆解 | Each model priced at its list prices for uncached input, cached input and output, at its own cached and output shares; drivers split with a Shapley decomposition, week of Jan 5 vs week of Nov 9; “Billed vs list price” is what remains (billed spend against list prices)<br>各模型按其自身的未缓存输入、缓存输入与输出标价及对应份额计价；使用 Shapley 分解对比 1 月 5 日当周与 11 月 9 日当周各驱动因素；「实际计费与标价差」为实付支出相对标价的残差项 |
| Open-weight<br>开源权重 | Model with public weights<br>公开模型权重的模型 |
| BYOK<br>自带密钥（BYOK） | Bring your own key: requests sent with the customer's own provider key<br>Bring your own key：使用客户自有服务商密钥发送的请求 |
| Stealth<br>匿名测试模型（Stealth） | Unannounced models (author “stealth” or OpenRouter alpha/beta); excluded<br>尚未公开发布的模型（作者标为 stealth 或 OpenRouter alpha/beta 测试模型），统计中予以排除 |
| Agentic / mixed / human key<br>Agent / 混合 / 人类密钥 | Monthly agentic score of the API key: ≥ 0.5 / 0.25–0.5 / < 0.25<br>API 密钥的月度 Agent 行为评分：≥ 0.5 为 Agent，0.25–0.5 为混合，低于 0.25 为人类 |
| Task taxonomy<br>任务分类体系 | Automated classifier on a sample of generations, from Sep 24, 2026<br>自 2026 年 9 月 24 日起对生成请求抽样运行的自动任务分类器 |
| Y1 / Y2<br>第一年 / 第二年 | Dec 2024–Nov 2025 / Dec 2025–Nov 2026<br>2024 年 12 月–2025 年 11 月 / 2025 年 12 月–2026 年 11 月 |
| Cutoff<br>统计截止窗口 | Each chart states its window: weekly series end at the last full week analyzed (week of Nov 9 or Nov 23) and monthly series at the last full month; the dataset runs through Nov 30<br>每张图表均标明了自身统计窗口：周度序列截至最后完整分析周（11 月 9 日或 11 月 23 日当周），月度序列截至最后完整月份；全量数据集截至 11 月 30 日 |
