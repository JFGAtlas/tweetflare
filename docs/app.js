const demo = `Most people think viral posts are about having a hot take.
But the real lever is making the audience feel like the comment section is unfinished.

Replies:
Exactly. The best posts make me want to add my own example.
How would you structure the first line for a product launch?
This is true, but sometimes controversy attracts the wrong people.
我也是，很多爆款其实不是观点多新，而是评论区能接话。
求一个模板，尤其是开场怎么写。
But where do you draw the line between a hook and clickbait?
太真实了，我收藏了，下一次发帖试试。
Can you share examples from SaaS launches?
我的经历是，越具体的反而越容易被转发。
多少钱可以做一套这样的分析 demo?
为什么问题式开头更容易让人评论？
This needs a guide.
不是所有争议都值得接，有些会带偏。`;

const rules = {
  "共鸣认同": ["agree", "true", "same", "我也是", "太真实", "同意", "确实", "收藏"],
  "反驳争议": ["but", "wrong", "disagree", "不是", "不对", "但是", "离谱"],
  "追问求细节": ["how", "why", "what", "怎么", "为什么", "求", "链接", "展开"],
  "个人故事": ["my", "i once", "我的", "经历", "当时", "我以前"],
  "实操需求": ["template", "example", "guide", "模板", "案例", "教程", "方法"],
  "转化咨询": ["buy", "price", "demo", "多少钱", "购买", "试用"],
};

function $(id) {
  return document.getElementById(id);
}

function countMatches(lines, words) {
  return lines.filter((line) => words.some((word) => line.toLowerCase().includes(word.toLowerCase()))).length;
}

function splitInput(text) {
  const lines = text.split(/\n+/).map((line) => line.trim()).filter(Boolean);
  const marker = lines.findIndex((line) => /^(replies|comments|评论)[:：]?$/i.test(line));
  if (marker >= 0) {
    return {
      post: lines.slice(0, marker).join(" "),
      comments: lines.slice(marker + 1),
    };
  }
  return {
    post: lines.slice(0, 2).join(" "),
    comments: lines.slice(2),
  };
}

function score(post, comments, topics) {
  const reply = Math.min(100, 30 + countMatches(comments, [...rules["追问求细节"], ...rules["反驳争议"], ...rules["个人故事"]]) * 9);
  const share = Math.min(100, 28 + countMatches(comments, rules["共鸣认同"]) * 11 + (post.length < 240 ? 8 : 0));
  const click = Math.min(100, 25 + countMatches(comments, [...rules["实操需求"], ...rules["转化咨询"]]) * 12);
  const risk = Math.min(100, 20 + countMatches(comments, rules["反驳争议"]) * 10);
  const viral = Math.min(100, Math.round((reply + share + click + topics.length * 10 - risk * 0.25) / 3));
  return { reply, share, click, risk, viral };
}

function item(title, body) {
  return `<div class="item"><b>${title}</b><p>${body}</p></div>`;
}

function analyze() {
  const { post, comments } = splitInput($("tweet").value || demo);
  const topics = Object.entries(rules)
    .map(([name, words]) => ({ name, count: countMatches(comments, words) }))
    .filter((topic) => topic.count > 0)
    .sort((a, b) => b.count - a.count);
  const scores = score(post, comments, topics);

  $("viral").textContent = scores.viral;
  $("reply").textContent = scores.reply;
  $("share").textContent = scores.share;
  $("click").textContent = scores.click;
  $("risk").textContent = scores.risk;

  const top = topics[0]?.name || "追问求细节";
  $("summary").textContent = `这条内容的传播核心是：原帖给出一个容易接话的判断，评论区把它扩展成「${topics.slice(0, 3).map((t) => t.name).join("、") || "多方向讨论"}」。下一步最该顺着「${top}」继续发。`;

  $("topics").innerHTML = topics.length
    ? topics.map((topic) => item(topic.name, `${topic.count} 条评论命中这个方向。`)).join("")
    : item("样本不足", "请粘贴更多评论，画像会更稳定。");

  $("signals").innerHTML = [
    item("Reply probability", `回复信号 ${scores.reply}/100。多问一个明确问题，让用户能用一句话接住。`),
    item("Repost/share probability", `转发信号 ${scores.share}/100。把观点压缩成更可截图的一句话。`),
    item("Click/dwell probability", `点击/停留信号 ${scores.click}/100。用模板、案例、清单承接评论需求。`),
    item("Negative feedback risk", `负反馈风险 ${scores.risk}/100。保留争议，但补边界，避免被理解成绝对化。`),
  ].join("");

  $("advice").innerHTML = [
    ["顺着评论最高频方向发 follow-up", `下一条直接回应「${top}」，不要换主题。`, `很多人问到「${top}」，我把最关键的 3 点拆开讲。`],
    ["把争议做成边界条件", "评论区的反驳是下一条内容燃料。", "这个结论只在这 3 种场景成立，其他情况会失效。"],
    ["把求教程评论接成可保存内容", "出现模板、案例、怎么做时，发清单更容易获得收藏。", "照这个模板写开场：反常识结论 + 适用人群 + 一个例子。"],
  ]
    .map(([title, body, quote]) => `<div class="card"><b>${title}</b><p>${body}</p><p class="quote">${quote}</p></div>`)
    .join("");

  $("hooks").innerHTML = [
    "这条能火不是因为观点新，而是因为评论区给了它第二生命。",
    "如果你想复刻这种传播，不要先学文案，先学它怎么让人接话。",
    "评论区最值钱的不是点赞，而是那些反复出现的追问。",
    "我拆了这条推文的评论，发现它真正引爆的是这 3 类人。",
  ].map((hook) => item(hook, "")).join("");
}

$("demo").addEventListener("click", () => {
  $("tweet").value = demo;
  analyze();
});
$("analyze").addEventListener("click", analyze);
