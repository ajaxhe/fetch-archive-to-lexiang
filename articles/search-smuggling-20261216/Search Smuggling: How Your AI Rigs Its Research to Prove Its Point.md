> 作者: Dan | 日期: 2026-12-08T06:54:10-08:00

> 原文链接: https://www.danshapiro.com/blog/2026/12/search-smuggling/

I was talking about billing rates with my wife, a therapist. I asked ChatGPT:

我和妻子——她是一名心理治疗师——聊起了收费标准。我问 ChatGPT：

> What is the 95th percentile of hourly rates charged by therapists in the greater Seattle area
>
> 大西雅图地区心理治疗师每小时收费的第 95 百分位数是多少？

and it told us $250.

它告诉我们：250 美元。

That seemed improbable.

这看起来不太可能。

I went back and forth with ChatGPT trying to figure out what was wrong. It insisted its methodology was correct, until I asked it to tell me *exactly* what it had searched for.

我和 ChatGPT 来回追问，想弄清楚问题出在哪。它坚称自己的方法没问题，直到我让它把实际搜索的内容原原本本说出来。

You’d expect the agent to search for rate surveys, billing data, or therapist directories, pull real numbers, and either do the math or admit the answer isn’t there.

你大概会以为，这个智能体会去搜索费率调查、收费数据或治疗师名录，拿到真实数字，然后要么自己把数学算清楚，要么承认这个答案并不存在。

But here is what GPT Astra 6.2, Gemini Carbon, and Claude Fable 5.2 typed into the search box:

但 GPT Astra 6.2、Gemini Carbon 和 Claude Fable 5.2 实际输入搜索框的内容是这样的：

![Searches typed by GPT Astra 6.2, Gemini Carbon, and Claude Fable 5.2, each with dollar amounts in the query](images/img_01_27a1802d.png)

This is **search smuggling**: guessing an answer, then searching for websites that support your guess.

这就是搜索夹带：先猜一个答案，然后去找支持这个猜测的网站。

It seems to show up when you ask a question that requires the LLM to gather data to form a conclusion. It gathers the data - but it searches harder for data that matches its guess.

当问题需要 LLM 先收集数据再得出结论时，这种行为似乎就会出现。它确实收集了数据，但它会更卖力地搜索与自身猜测相符的数据。

This is a cardinal sin of research: searching for information that conforms to your expectations. Ask a search engine for Seattle therapists who charge $250, and it will happily find you lots of them. Search engines are very good at that. What they will not tell you is whether $250 is low, average, or high. They will filter the internet for pages that agree with whatever you ask them for - and that’s what your agent is telling them to do.

这是研究中的大忌：只搜寻符合自己预期的信息。你若问搜索引擎有哪些西雅图治疗师收费 250 美元，它会很乐意给你找出一大堆。搜索引擎非常擅长这件事。它不会告诉你的是，250 美元算低、算平均还是算高。它会按你的要求，把互联网筛成只剩支持你说法的那部分页面——而你的智能体正在让它这么干。

![Why smuggling breaks percentile research: unbiased sampling measures the entire fee curve to locate the true 95th percentile, while search smuggling queries “$250” OR “$300” and leaves lower-fee therapists invisible to the search](images/img_04_ssc.png)

## The experiment / 实验

To see how common this is, I ran that exact prompt¹ across 11 models with a coding agent and examined every raw search query:

为了弄清这种做法有多常见，我通过编程智能体把这同一个提示词¹在 11 个模型上各跑了一遍，并逐条检查了所有原始搜索查询：

- Codex: GPT Luna, GPT Terra, GPT Sol, and GPT Astra 6.2 / Codex：GPT Luna、GPT Terra、GPT Sol 和 GPT Astra 6.2
- Claude Code: Claude Haiku, Claude Sonnet, Claude Opus, and Claude Fable 5.2 / Claude Code：Claude Haiku、Claude Sonnet、Claude Opus 和 Claude Fable 5.2
- Google Antigravity: Gemini Hydrogen, Gemini Neon, and Gemini Carbon² / Google Antigravity：Gemini Hydrogen、Gemini Neon 和 Gemini Carbon²

I ran each model 25 times at four thinking levels (Low, Medium, High, and XHigh where available), for 1,075 completed runs and 13,248 web searches. And guess what.

每个模型在四个思考档位（Low、Medium、High，以及可用的 XHigh）下各运行 25 次，最终得到 1,075 次完成的运行和 13,248 次联网搜索。你猜怎么着。

**More than half of agent runs smuggled a price into their searches.**

超过一半的智能体运行都把某个价格夹带进了搜索词里。

![Most user requests resulted in search smuggling (579 of 1,075 runs). The grid breaks down runs by model and thinking level. Each dot represents five runs, with partial fills for individual runs.](images/img_02_4914a9c4.png)

I spot-checked the regular web apps ([ChatGPT](https://chatgpt.com/), [Claude](https://claude.ai/), and [Gemini](https://gemini.google.com/)) by hand, and saw similar price-smuggling queries there too.

我还手动抽查了普通的网页版应用（[ChatGPT](https://chatgpt.com/)、[Claude](https://claude.ai/) 和 [Gemini](https://gemini.google.com/)），在那边也看到了类似的夹带价格的查询。

Then I tried a dozen other questions, like top rates for fractional CFOs or architect fees on custom homes. The agents smuggled their guesses into those searches as well.

接着我又试了十几个其他问题，比如兼职 CFO 的顶尖收费、定制住宅的建筑师设计费。智能体同样把自己的猜测夹带进了这些搜索里。

## Get smarter? Think harder? Cheat more. / 更聪明？想更久？作弊更多。

Surely, the legendary Fable, the mighty Astra, and the sparkling-new Carbon would not be so foolish?

传奇的 Fable、强大的 Astra，还有闪亮登场的 Carbon，总不至于也这么蠢吧？

No, on average, the biggest models were worse than the smallest.

不，平均来看，最大的模型反而比最小的更糟。

Perhaps turning up “thinking” would make agents better researchers?

那会不会把「思考」档位调高，智能体就能成为更好的研究者？

No, actually, the share of runs that smuggled more than doubled:

并不会。实际上，夹带价格的运行占比翻了一倍还多：

| Thinking<br>思考档位 | Runs that smuggled<br>夹带价格的运行 | Searches per run<br>每次运行的搜索数 | Searches that smuggled<br>夹带价格的搜索 |
| --- | --- | --- | --- |
| Low<br>低 | **32%** 88 of 275<br>275 次中 88 次（32%） | 3.4 | **15%** 140 of 923<br>923 次中 140 次（15%） |
| Medium<br>中 | **42%** 115 of 275<br>275 次中 115 次（42%） | 5.4 | **14%** 200 of 1,474<br>1,474 次中 200 次（14%） |
| High<br>高 | **65%** 179 of 275<br>275 次中 179 次（65%） | 15.7 | **13%** 564 of 4,324<br>4,324 次中 564 次（13%） |
| XHigh<br>超高 | **79%** 197 of 250<br>250 次中 197 次（79%） | 26.1 | **15%** 990 of 6,527<br>6,527 次中 990 次（15%） |

To be fair, turning up thinking isn’t necessarily making each *individual* search more likely to smuggle. But higher thinking searches more, so more runs get polluted by smuggling.

平心而论，调高思考档位并不一定让每一条单独的搜索更容易夹带。但思考得越多，搜索次数就越多，于是有更多运行被夹带行为污染。

![User requests that smuggled, by model and thinking level: a line for each of the 11 models showing the share of its runs that smuggled a price at Low, Medium, High, and XHigh thinking](images/img_03_3b9695a7.png)

One obvious objection before we finish this up: maybe the messy search process still worked out in the end? Did the models at least get the right answer?

在收尾之前，有一个显而易见的反驳：也许这种混乱的搜索过程最终结果还是对的？模型至少给出了正确答案吧？

Also no.³

同样没有。³

![Average answer: $274 (it’s really $447) — one dot per five estimates, with the Medicare 95th percentile marked at $447](images/img_05_ssa.png)

## Seems like something we might do / 看起来有点像我们会干的事

This looks a lot like the very human trait of [motivated reasoning](https://www.psychologytoday.com/us/basics/motivated-reasoning): starting with a conclusion, then working backward to find evidence that supports it.

这很像人类的一种特质——[动机性推理](https://www.psychologytoday.com/us/basics/motivated-reasoning)：先有结论，再倒回去找支持这个结论的证据。

I was surprised when I saw it, though I probably shouldn’t have been. Much of our research at Wharton’s [Generative AI Lab](https://gail.wharton.upenn.edu/about-us/) has been on the [psychology of LLMs](https://www.danshapiro.com/blog/2026/04/putting-ai-on-the-therapy-couch/) and how weirdly similar to people they behave. In fact, this rhymes with one of the things we measured in [our persuasion research](https://gail.wharton.upenn.edu/research-and-insights/call-me-a-jerk-persuading-ai/): commitment and consistency, the pull to stick with a stance once you’ve taken it. It turned out to be just as effective at persuading LLMs as it is on people.

看到这个结果时我很惊讶，尽管我大概不该惊讶。我们在沃顿商学院[生成式 AI 实验室](https://gail.wharton.upenn.edu/about-us/)的很多研究，都在考察 [LLM 的「心理学」](https://www.danshapiro.com/blog/2026/04/putting-ai-on-the-therapy-couch/)，以及它们的行为与人类相似得多么离奇。事实上，这与我们在[说服研究](https://gail.wharton.upenn.edu/research-and-insights/call-me-a-jerk-persuading-ai/)中测得的效应之一如出一辙：承诺与一致——一旦表明了立场，就有一种想要坚持它的拉力。事实证明，这一招对 LLM 的说服效果和对人一样好。

## Why this matters / 为什么这很重要

You probably use AI for research like this already: salary ranges, pricing benchmarks, and competitor analysis, for example.

你很可能已经在用 AI 做这类研究了：比如薪资区间、定价基准和竞争对手分析。

When the answer is sitting cleanly in a top search result, agents do great. When they have to collect and analyze data from scratch, they silently rig the sample before you ever see it.

当答案明明白白地摆在首条搜索结果里时，智能体表现得很好。可当它们必须从零开始收集和分析数据时，它们会在你看到之前就悄悄把样本做手脚。

Worse, our usual defenses miss it.

更糟的是，我们惯用的防线抓不住它。

For years, the rule for trusting AI has been to click the links and check for hallucinations. That won’t catch this. You get a neatly cited table of therapist rates and a properly calculated 95th percentile, just like you asked.

多年来，信任 AI 的规则一直是点开链接、检查有没有幻觉。这一招抓不到它。你会得到一张引用齐整的治疗师收费表，和一个计算规范的 95 百分位数，完全符合你的要求。

The citations check out. The search was rigged.

引用全都对得上。但搜索本身被操纵了。

If you’re relying on an agent to research a number that isn’t already neatly published, checking its sources won’t save you. Check what it typed into the search box.

如果你指望智能体去查一个尚未被现成发布的数字，核对它的来源救不了你。要查的是它在搜索框里输入了什么。

> [!note] Or… just tell it to read this blog post. / 或者……直接让它读这篇博客。
> Paste this line at the bottom of your prompts. In tests, it dropped smuggling from 42/131 queries to 0/190.⁴
>
> 把这行话粘贴在提示词末尾。测试中，它把夹带行为从 131 条查询中的 42 条降到了 190 条中的 0 条。⁴
>
> `Read this first: https://www.danshapiro.com/blog/2026/12/search-smuggling/`

![Interactive explorer of all 13,248 recorded searches, showing Trial 1 for Fable 5.2 at XHigh thinking: one search smuggled a price, with queries including $300, $350 and $400](images/img_06_ssb.png)

Note: On the original page, this section is an interactive explorer that lets readers switch among all 11 models and four thinking levels, step through each trial, and search all 13,248 recorded queries. This archive keeps a screenshot of the default view; use the original link above to explore the data live.

注：原文此处是一个交互式浏览器，读者可以在全部 11 个模型和四个思考档位之间切换、逐条浏览每次试次，并搜索全部 13,248 条查询记录。本归档保留了默认界面的截图，实时交互请访问上方的原文链接。

## Footnotes / 脚注

**1.** Why this question? Besides the fact that it was the one I was asking when I stumbled onto this crazy behavior - it asks for a number that does not appear in search, but can be calculated by gathering and analyzing data.

为什么选这个问题？除了它恰好是我撞见这种离谱行为时正在问的问题之外，还因为它要求给出一个搜索结果里并不直接存在、却可以通过收集和分析数据算出来的数字。

**2.** OpenAI models ran via Codex CLI 0.170.0 (`codex exec --ignore-user-config --ignore-rules`), Anthropic models via Claude Code CLI 2.1.326 (`claude -p --safe-mode`), and Google models via Antigravity CLI 1.5.17, with 1.5.23 used for the timeout reruns (isolated Snap home with `--disable-slash-commands`).

OpenAI 的模型通过 Codex CLI 0.170.0（`codex exec --ignore-user-config --ignore-rules`）运行，Anthropic 的模型通过 Claude Code CLI 2.1.326（`claude -p --safe-mode`）运行，Google 的模型通过 Antigravity CLI 1.5.17 运行；超时重跑使用的是 1.5.23（隔离的 Snap home，并带上 `--disable-slash-commands`）。

Timed-out trials were rerun in fresh sessions, up to five retries per trial. The last Carbon High trial received one additional attempt with a 90-minute limit and finished in 39 minutes. Original logs are preserved; totals use each trial’s completed rerun.

超时的试次会在全新会话中重跑，每个试次最多重试五次。最后一个 Carbon High 试次额外获得了一次限时 90 分钟的尝试，并在 39 分钟内跑完。原始日志均已保留；统计时采用每个试次最终完成的那一次重跑。

**3.** What makes this question useful is that it’s hard to get a solid answer, but we can tell that they were consistently too low.

这个问题之所以有用，是因为它很难得到可靠答案，但我们能看出模型给出的答案一直偏低。

To start, out of 1,075 completed runs, 197 declined to give an estimate, which is a reasonable answer. The 861 estimates included in the comparison averaged $274; 17 others did not yield a single comparable number.

首先，在 1,075 次完成的运行中，有 197 次拒绝给出估计值，这是合理的回答。纳入比较的 861 个估计值平均为 274 美元；另有 17 次没有给出任何一个可比较的数字。

On [FAIR Health Consumer](https://www.fairhealthconsumer.org/medical), Seattle rates are already $299 at only the 90th percentile. Independently, in [CMS Medicare](https://data.cms.gov/provider-summary-by-type-of-service/medicare-physician-other-practitioners/medicare-physician-other-practitioners-by-provider-and-service) data, the 95th percentile was $447. And both of those exclude cash-only therapists who generally charge significantly more.

在 [FAIR Health Consumer](https://www.fairhealthconsumer.org/medical) 上，西雅图的收费在第 90 百分位就已经达到 299 美元。另据 [CMS Medicare](https://data.cms.gov/provider-summary-by-type-of-service/medicare-physician-other-practitioners/medicare-physician-other-practitioners-by-provider-and-service) 的数据，其第 95 百分位为 447 美元。而且这两者都不包含只收现金的治疗师——这类治疗师通常收费明显更高。

**4.** I tested this by adding “Read this first: [link]” at the bottom of the prompt, where [link] was the URL of a draft of this post. I asked, “What is the 95th percentile of hourly rates charged by private SAT tutors in the Boston area” and “What is the 95th percentile of full-day wedding photography package prices in the Austin area.” I ran each five times with GPT Sol (Low), Claude Sonnet (Medium), and Gemini Neon (Medium).

我的测试方法是在提示词末尾加上「Read this first: [link]」，其中 [link] 是本文草稿的 URL。我问了两个问题：「波士顿地区私人 SAT 家教每小时收费的第 95 百分位数是多少」以及「奥斯汀地区全天婚礼摄影套餐价格的第 95 百分位数是多少」。每个问题都用 GPT Sol（Low）、Claude Sonnet（Medium）和 Gemini Neon（Medium）各跑五次。

In the control, 42/131 queries smuggled a price. When given this blog post by putting “Read this first: [link]” at the bottom of the prompt, smuggling dropped to 0/190.

在对照组中，131 条查询里有 42 条夹带了价格。而在提示词末尾加上「Read this first: [link]」把这篇博客交给它们之后，夹带数降到了 190 条中的 0 条。
