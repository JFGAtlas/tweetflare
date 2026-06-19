const demoText = `Most people think viral posts are about having a hot take.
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
不是所有争议都值得接，有些会带偏。
我想看评论画像，感觉评论比正文更有价值。`;

let topicChart;
let intentChart;

function $(id) {
  return document.getElementById(id);
}

function item(text, small = "") {
  return `<div class="item"><div>${text}</div>${small ? `<small>${small}</small>` : ""}</div>`;
}

function renderList(id, rows) {
  $(id).innerHTML = rows.length ? rows.join("") : item("暂无足够数据");
}

function chart(canvasId, existing, labels, data, colors) {
  if (existing) existing.destroy();
  return new Chart($(canvasId), {
    type: "doughnut",
    data: {
      labels,
      datasets: [{ data, backgroundColor: colors, borderWidth: 0 }],
    },
    options: {
      responsive: true,
      plugins: { legend: { position: "bottom" } },
      cutout: "58%",
    },
  });
}

function render(result) {
  $("viralScore").textContent = result.virality_score;
  $("hookScore").textContent = result.hook_score;
  $("debateScore").textContent = result.debate_score;
  $("clarityScore").textContent = result.clarity_score;
  $("emotionScore").textContent = result.emotional_score;
  $("summary").textContent = result.summary;

  const topicLabels = result.comment_topics.map((topic) => topic.name);
  const topicData = result.comment_topics.map((topic) => topic.count);
  topicChart = chart("topicChart", topicChart, topicLabels, topicData, [
    "#0f766e",
    "#b45309",
    "#334155",
    "#7c3aed",
    "#be123c",
    "#2563eb",
    "#15803d",
  ]);
  renderList(
    "topicList",
    result.comment_topics.map((topic) =>
      item(`<b>${topic.name}</b> ${topic.count} 条`, `${topic.meaning}<br>例：${topic.examples[0] || ""}`)
    )
  );

  const intentEntries = Object.entries(result.intent).filter((entry) => entry[1] > 0);
  intentChart = chart(
    "intentChart",
    intentChart,
    intentEntries.map((entry) => entry[0]),
    intentEntries.map((entry) => entry[1]),
    ["#0f766e", "#b45309", "#334155", "#be123c", "#2563eb", "#15803d"]
  );
  renderList(
    "segmentList",
    result.audience_segments.map((segment) =>
      item(`<b>${segment.name}</b> ${(segment.share * 100).toFixed(1)}%`, segment.content_angle)
    )
  );

  renderList("whyList", result.why_it_spread.map((text) => item(text)));
  renderList("hookList", result.hook_breakdown.map((text) => item(text)));
  $("algorithmList").innerHTML = result.algorithm_signals
    .map(
      (signal) => `
      <div class="signal">
        <b>${signal.name}</b>
        <strong>${signal.score}</strong>
        <p>${signal.evidence.join("<br>")}</p>
        <p class="quote">${signal.recommendation}</p>
      </div>`
    )
    .join("");
  $("adviceList").innerHTML = result.next_posts
    .map(
      (advice) => `
      <div class="strategy">
        <b>${advice.title}</b>
        <p>${advice.body}</p>
        <p class="quote">${advice.example}</p>
      </div>`
    )
    .join("");
  renderList("hooksList", result.hooks.map((text) => item(text)));
  $("phraseList").innerHTML = result.top_phrases
    .map(([phrase, count]) => `<span class="chip">${phrase} · ${count}</span>`)
    .join("");
  renderList("riskList", result.risks.map((text) => item(text)));
}

async function analyze() {
  $("analyzeBtn").disabled = true;
  $("analyzeBtn").textContent = "分析中";
  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        tweet_url: $("tweetUrl").value,
        pasted_text: $("pastedText").value,
        max_replies: 300,
      }),
    });
    render(await response.json());
  } finally {
    $("analyzeBtn").disabled = false;
    $("analyzeBtn").textContent = "分析";
  }
}

$("analyzeBtn").addEventListener("click", analyze);
$("demoBtn").addEventListener("click", () => {
  $("pastedText").value = demoText;
  analyze();
});
