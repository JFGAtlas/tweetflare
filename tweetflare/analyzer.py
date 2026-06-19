from __future__ import annotations

import math
import re
from collections import Counter

from .models import (
    AdviceItem,
    AlgorithmSignal,
    AnalysisResult,
    AudienceSegment,
    Comment,
    TopicSlice,
    TweetPost,
)


TOPIC_RULES: dict[str, tuple[list[str], str]] = {
    "共鸣认同": (["same", "exactly", "agree", "true", "me too", "我也是", "太真实", "同意", "确实", "懂"], "用户把帖子当成替自己说话的表达。"),
    "反驳争议": (["but", "wrong", "disagree", "nope", "不是", "不对", "然而", "但是", "反了", "离谱"], "帖子触发立场冲突，评论区在补充、纠偏或争论。"),
    "追问求细节": (["how", "why", "what", "link", "source", "怎么", "为什么", "求", "链接", "来源", "展开"], "用户想要更多证据、方法、教程或上下文。"),
    "个人故事": (["i once", "my", "when i", "我以前", "我也遇到", "我的", "当时", "经历"], "用户开始贡献自己的经历，说明主题能引发自我投射。"),
    "实操需求": (["template", "example", "guide", "步骤", "模板", "案例", "教程", "怎么做", "方法"], "评论区在索取可复制的做法，适合继续发教程型内容。"),
    "情绪释放": (["crazy", "insane", "love", "hate", "笑死", "震惊", "崩溃", "牛", "绝了", "太狠"], "内容有强情绪密度，推动转发和二次表达。"),
    "购买/转化": (["buy", "price", "waitlist", "demo", "多少钱", "购买", "试用", "官网", "付费"], "评论里出现转化信号，可以接产品、服务或资料包。"),
}

SENTIMENT_RULES = {
    "positive": ["love", "great", "awesome", "agree", "true", "太棒", "牛", "喜欢", "同意", "有用", "收藏"],
    "negative": ["wrong", "bad", "hate", "fake", "不对", "垃圾", "离谱", "反对", "骗人"],
    "curious": ["how", "why", "what", "link", "source", "怎么", "为什么", "求", "链接", "展开"],
}

INTENT_RULES = {
    "认同转发": ["agree", "true", "same", "同意", "确实", "太真实", "收藏"],
    "要求展开": ["how", "why", "guide", "example", "怎么", "为什么", "教程", "案例", "展开"],
    "反驳辩论": ["but", "wrong", "disagree", "但是", "不对", "反了", "离谱"],
    "分享经历": ["my", "i once", "我以前", "我的", "经历", "当时"],
    "转化咨询": ["buy", "price", "demo", "多少钱", "购买", "试用"],
}

STOPWORDS = {
    "the",
    "and",
    "for",
    "that",
    "this",
    "with",
    "you",
    "are",
    "was",
    "have",
    "from",
    "but",
    "not",
    "just",
    "一个",
    "这个",
    "不是",
    "真的",
    "就是",
    "可以",
    "怎么",
    "为什么",
}


def contains_any(text: str, keywords: list[str]) -> bool:
    lower = text.lower()
    return any(keyword.lower() in lower for keyword in keywords)


def pct(count: int, total: int) -> float:
    return round(count / max(total, 1), 4)


def score_post_hook(text: str) -> tuple[int, list[str]]:
    lower = text.lower()
    signals: list[str] = []
    score = 20
    if len(text) <= 240:
        score += 12
        signals.append("正文长度克制，适合快速截图、转述和转发。")
    if re.search(r"\d", text):
        score += 10
        signals.append("出现数字，降低理解成本，也让承诺更具体。")
    if any(word in lower for word in ["why", "how", "secret", "mistake", "为什么", "怎么", "秘密", "错误", "真相"]):
        score += 14
        signals.append("开头制造信息缺口，让用户想点开评论或继续读。")
    if any(word in lower for word in ["but", "however", "nobody", "everyone", "但是", "然而", "没人", "所有人"]):
        score += 12
        signals.append("使用反差/逆向表达，天然容易引发站队和讨论。")
    if contains_any(text, TOPIC_RULES["情绪释放"][0]):
        score += 10
        signals.append("包含高情绪词，给用户一个表达态度的理由。")
    if "?" in text or "？" in text:
        score += 8
        signals.append("问题式表达降低评论门槛，用户更容易接话。")
    if not signals:
        signals.append("钩子偏信息陈述，传播主要依赖主题本身，而不是句式爆点。")
    return min(score, 100), signals


def sentiment_counts(comments: list[Comment]) -> dict[str, int]:
    counts = {"positive": 0, "negative": 0, "curious": 0, "neutral": 0}
    for comment in comments:
        matched = False
        for label, words in SENTIMENT_RULES.items():
            if contains_any(comment.text, words):
                counts[label] += 1
                matched = True
                break
        if not matched:
            counts["neutral"] += 1
    return counts


def intent_counts(comments: list[Comment]) -> dict[str, int]:
    counts = {label: 0 for label in INTENT_RULES}
    counts["其他"] = 0
    for comment in comments:
        matched = False
        for label, words in INTENT_RULES.items():
            if contains_any(comment.text, words):
                counts[label] += 1
                matched = True
        if not matched:
            counts["其他"] += 1
    return counts


def topic_slices(comments: list[Comment]) -> list[TopicSlice]:
    total = len(comments)
    slices: list[TopicSlice] = []
    for name, (keywords, meaning) in TOPIC_RULES.items():
        examples = [comment.text for comment in comments if contains_any(comment.text, keywords)][:3]
        if examples:
            slices.append(
                TopicSlice(
                    name=name,
                    count=sum(1 for comment in comments if contains_any(comment.text, keywords)),
                    share=pct(len(examples), total) if total else 0,
                    examples=examples,
                    meaning=meaning,
                )
            )
    slices.sort(key=lambda item: item.count, reverse=True)
    return slices


def tokenize(text: str) -> list[str]:
    english = re.findall(r"[a-zA-Z][a-zA-Z0-9_]{2,}", text.lower())
    cjk_chunks = re.findall(r"[\u4e00-\u9fff]{2,}", text)
    cjk_tokens: list[str] = []
    for chunk in cjk_chunks:
        cjk_tokens.extend(chunk[index : index + 2] for index in range(max(len(chunk) - 1, 1)))
    tokens = english + cjk_tokens
    return [token for token in tokens if token not in STOPWORDS]


def top_phrases(post: TweetPost, comments: list[Comment], limit: int = 16) -> list[tuple[str, int]]:
    counter: Counter[str] = Counter()
    for item in [post.text, *(comment.text for comment in comments)]:
        counter.update(tokenize(item))
    return counter.most_common(limit)


def audience_segments(comments: list[Comment], intents: dict[str, int]) -> list[AudienceSegment]:
    total = len(comments)
    segment_map = [
        ("认同传播者", intents.get("认同转发", 0), ["同意", "收藏", "太真实"], "继续发更锋利、更可引用的观点句。"),
        ("求方法的人", intents.get("要求展开", 0), ["怎么做", "教程", "案例"], "发步骤、模板、清单，标题直接承诺结果。"),
        ("辩论型用户", intents.get("反驳辩论", 0), ["但是", "不对", "反例"], "发对比、边界条件、反常识拆解，主动留争议口。"),
        ("故事贡献者", intents.get("分享经历", 0), ["我的经历", "我以前"], "邀请用户讲自己的案例，做评论二创或合集。"),
        ("潜在客户", intents.get("转化咨询", 0), ["价格", "demo", "试用"], "接资料包、waitlist、咨询入口或产品演示。"),
    ]
    return [
        AudienceSegment(name=name, count=count, share=pct(count, total), signals=signals, content_angle=angle)
        for name, count, signals, angle in segment_map
        if count > 0
    ]


def virality_score(post: TweetPost, comments: list[Comment], hook_score: int, topics: list[TopicSlice]) -> int:
    metric_score = min(30, int(math.log10(max(post.likes + post.reposts + post.views, 1)) * 8))
    comment_score = min(25, int(math.log10(max(len(comments), 1)) * 18))
    topic_score = min(25, len(topics) * 5)
    return min(100, int(hook_score * 0.2 + metric_score + comment_score + topic_score))


def generate_advice(post: TweetPost, topics: list[TopicSlice], intents: dict[str, int]) -> list[AdviceItem]:
    leading_topic = topics[0].name if topics else "追问求细节"
    advice = [
        AdviceItem(
            title="顺着最高频评论方向发 follow-up",
            body=f"当前评论里最值得继续挖的是「{leading_topic}」。下一条不要换主题，要把这条爆点拆成一个更具体的问题或教程。",
            example=f"上一条很多人提到「{leading_topic}」，我把最关键的 3 个判断标准拆开讲。",
        ),
        AdviceItem(
            title="把争议做成边界条件",
            body="如果评论区有反驳，不要急着解释全部。把反驳变成下一条的开场：什么时候这句话成立，什么时候不成立。",
            example="很多人说这个结论太绝对。对，它只在这 3 种场景成立，其他情况反而会失效。",
        ),
        AdviceItem(
            title="把求教程评论接成可保存内容",
            body="出现“怎么做、求案例、求链接”时，下一条最好发清单、模板或步骤。收藏率会帮助内容二次扩散。",
            example="照这个模板写开场，信息密度会立刻高一截：1. 反常识结论 2. 适用人群 3. 一个例子。",
        ),
    ]
    if intents.get("转化咨询", 0):
        advice.append(
            AdviceItem(
                title="补一个轻转化入口",
                body="评论里已经有购买/试用信号，下一条可以接 waitlist、资料包或 demo，但文案仍要以解决问题为主。",
                example="我整理了一个可复制版本，想直接套用的人可以看这里。",
            )
        )
    if len(post.text) > 260:
        advice.append(
            AdviceItem(
                title="缩短下一条开头",
                body="这条正文偏长，下一条先用一句强判断开场，再把解释放到线程或评论区。",
                example="大多数人发帖不缺观点，缺的是让别人忍不住评论的缺口。",
            )
        )
    return advice


def generate_hooks(post: TweetPost, topics: list[TopicSlice]) -> list[str]:
    topic = topics[0].name if topics else "这个问题"
    return [
        f"很多人以为「{topic}」只是情绪，其实它暴露了一个更大的需求。",
        "这条能火不是因为观点新，而是因为评论区给了它第二生命。",
        "如果你也想复刻这种传播，不要先学文案，先学它怎么让人接话。",
        "评论区最值钱的不是点赞，而是那些反复出现的追问。",
        "我拆了这条推文的评论，发现它真正引爆的是这 3 类人。",
    ]


def clamp_score(value: int) -> int:
    return max(0, min(100, value))


def algorithm_signals(
    post: TweetPost,
    comments: list[Comment],
    hook_score: int,
    sentiments: dict[str, int],
    intents: dict[str, int],
    topics: list[TopicSlice],
) -> list[AlgorithmSignal]:
    total = max(len(comments), 1)
    reply_intent = intents.get("要求展开", 0) + intents.get("反驳辩论", 0) + intents.get("分享经历", 0)
    repost_intent = intents.get("认同转发", 0) + sentiments.get("positive", 0)
    click_intent = intents.get("要求展开", 0) + intents.get("转化咨询", 0)
    negative_intent = sentiments.get("negative", 0) + intents.get("反驳辩论", 0)

    return [
        AlgorithmSignal(
            name="Reply probability",
            score=clamp_score(35 + int(reply_intent / total * 70) + (8 if "?" in post.text or "？" in post.text else 0)),
            evidence=[
                f"{reply_intent} 条评论表现为追问、反驳或讲故事。",
                "X 开源算法的 Phoenix 排序会预测 reply 等多种互动概率。",
            ],
            recommendation="下一条继续留一个明确可回答的问题，让用户能用一句话补充自己的案例或反例。",
        ),
        AlgorithmSignal(
            name="Repost/share probability",
            score=clamp_score(30 + int(repost_intent / total * 55) + (10 if hook_score >= 60 else 0)),
            evidence=[
                f"{repost_intent} 个信号偏认同、收藏或正向扩散。",
                "加权排序里包含 retweet/share/copy link 等传播动作。",
            ],
            recommendation="把观点压缩成更可截图的一句话，再用线程或评论补证据，提升转述和转发概率。",
        ),
        AlgorithmSignal(
            name="Click/dwell probability",
            score=clamp_score(28 + int(click_intent / total * 60) + min(12, len(topics) * 2)),
            evidence=[
                f"{click_intent} 条评论在要模板、案例、链接、demo 或更多解释。",
                "公开加权项包含 click、profile click、dwell、quoted click 等深度消费信号。",
            ],
            recommendation="下一条用“模板/案例/拆解/清单”承接，把用户停留时间从评论区延伸到线程内容。",
        ),
        AlgorithmSignal(
            name="Negative feedback risk",
            score=clamp_score(25 + int(negative_intent / total * 65)),
            evidence=[
                f"{negative_intent} 个信号可能触发反感、反驳或负反馈。",
                "公开加权项里 not interested、block、mute、report 是负向信号，需要避免误伤推荐。",
            ],
            recommendation="保留争议，但给出适用边界和例外情况，减少被理解成标题党或绝对化结论。",
        ),
        AlgorithmSignal(
            name="Author diversity pressure",
            score=55,
            evidence=[
                "公开 Home Mixer 有 author diversity scorer，会衰减同一作者在一次 feed 响应中的重复曝光。",
                "这意味着连续发同质内容不一定线性增加曝光。",
            ],
            recommendation="做系列时切换形态：观点句、案例拆解、模板清单、反例边界交替发布。",
        ),
    ]


def analyze(post: TweetPost, comments: list[Comment], source: str) -> AnalysisResult:
    hook_score, hook_breakdown = score_post_hook(post.text)
    topics = topic_slices(comments)
    sentiments = sentiment_counts(comments)
    intents = intent_counts(comments)
    debate_score = min(100, int(100 * intents.get("反驳辩论", 0) / max(len(comments), 1)) + len(topics) * 6)
    clarity_score = min(100, 70 + (10 if len(post.text) < 240 else -10) + (10 if re.search(r"\d", post.text) else 0))
    emotional_score = min(100, sentiments.get("positive", 0) * 5 + sentiments.get("negative", 0) * 7 + sentiments.get("curious", 0) * 6)
    score = virality_score(post, comments, hook_score, topics)

    why = [
        f"原帖钩子得分 {hook_score}/100，说明它在信息缺口、反差、具体性或情绪表达上有可传播结构。",
        f"评论样本 {len(comments)} 条，出现 {len(topics)} 个主要讨论方向，说明用户没有只点赞，而是在补充、追问和站队。",
        "参考 X 开源 For You 算法：内容会经历候选召回、过滤、互动概率预测和加权排序；因此评论里的回复、转发、点击和负反馈信号都值得单独看。",
    ]
    if topics:
        why.append(f"最高频讨论方向是「{topics[0].name}」：{topics[0].meaning}")
    if intents.get("要求展开", 0):
        why.append("评论里有明显求展开信号，代表这条内容可以自然延展成系列。")
    if intents.get("反驳辩论", 0):
        why.append("反驳和争议给内容提供了二次传播燃料，适合用 follow-up 接住。")

    summary = (
        f"这条推文的传播核心是：原帖先给出容易转述的观点/问题，评论区再把它扩展成"
        f"{'、'.join(topic.name for topic in topics[:3]) or '多方向讨论'}。"
        "下一步应该顺着最高频评论需求继续发，而不是另起炉灶。"
    )

    risks = [
        "Firecrawl 抓取 X 页面可能受登录墙、地区和平台限制影响；生产环境建议接入合规的数据源或让用户授权导入评论。",
        "高争议内容能带来传播，但需要明确边界，避免被理解成绝对化结论。",
        "评论样本不足时，画像只能代表已抓到/已粘贴的评论，不能代表完整受众。",
    ]

    return AnalysisResult(
        post=post,
        comments=comments,
        source=source,
        virality_score=score,
        hook_score=hook_score,
        debate_score=debate_score,
        clarity_score=clarity_score,
        emotional_score=emotional_score,
        summary=summary,
        why_it_spread=why,
        hook_breakdown=hook_breakdown,
        comment_topics=topics,
        audience_segments=audience_segments(comments, intents),
        sentiment=sentiments,
        intent=intents,
        algorithm_signals=algorithm_signals(post, comments, hook_score, sentiments, intents, topics),
        top_phrases=top_phrases(post, comments),
        next_posts=generate_advice(post, topics, intents),
        hooks=generate_hooks(post, topics),
        risks=risks,
    )
