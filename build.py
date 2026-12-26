"""Build the two bilingual pages and an explicit set of public downloads."""

import argparse
import base64
import csv
import json
import shutil
from datetime import date
from html import escape
from pathlib import Path

import markdown
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "_site"
URL = "https://trinkle23897.github.io/beating-neural-nets/"
POST = "Beating Neural Nets with Code"
DATE = date(2026, 12, 24)
ARTICLE = (
    "hl",
    "why-nn",
    "evidence",
    "control",
    "imagenet",
    "imagenet-policy",
    "overfit",
    "go",
    "thoughts",
    "agi",
    "llms",
    "robotics",
    "rsi",
    "reproduce",
    "disclaimer",
    "acknowledgments",
    "citation",
    "comments",
)
GUIDE = (
    "prompts",
    "download",
    "verify",
    "control",
    "atari",
    "mujoco",
    "imagenet",
    "inference",
    "training",
    "beyond-imagenet",
    "go",
    "matches",
    "elo",
    "refit",
)
# Keep previously shared guide links and downloads working on Pages.
PREVIOUS_DIRS = {"imagenet": "vision", "beyond-imagenet": "cv"}
SHARE_CARD = "figures/code-vs-nets-card.jpeg"
DIAGRAM = "figures/imagenet-policy.webp"
GO_CHART = "figures/go19-pachi.png"
ELO_CHART = "figures/go19-elo.png"
FIGURES = {
    "figures/code-vs-nets.jpeg": (1817, 866),
    DIAGRAM: (1774, 887),
    GO_CHART: (2200, 1302),
    ELO_CHART: (2200, 1397),
    "figures/code-grows-code.webp": (1817, 866),
    SHARE_CARD: (1774, 887),
}
PUBLIC = (
    *FIGURES,
    "figures/breakout.mp4",
    "figures/breakout.png",
    "prompts/go/API.md",
    "prompts/go/prompt.txt",
    "prompts/go/skill.md",
    "prompts/imagenet/6.2/prompt.txt",
    "prompts/imagenet/6.2/task.md",
    "prompts/imagenet/6.3/base.md",
    "prompts/imagenet/6.3/extended.md",
    "prompts/imagenet/6.3/lbg.md",
    "prompts/imagenet/6.3/original/explore-policy/SKILL.md",
    "prompts/imagenet/6.3/revised.md",
    "prompts/imagenet/6.3/revised/explore-policy/SKILL.md",
    "prompts/imagenet/6.3/round-1/task.md",
    "prompts/imagenet/6.3/round-2/task.md",
    "prompts/imagenet/6.3/seed.md",
    "results/atari57.csv",
    "results/atari-openings.csv",
    "results/mujoco11.csv",
    "results/halfcheetah.csv",
    "results/go.csv",
    "results/go-direct.csv",
    "results/go-elo.csv",
    "go/leela.csv.gz",
    "go/elo.py",
    "beyond-imagenet/scores.csv",
    "results/torchvision.csv.gz",
    "imagenet/6.3/evaluation/classes.csv",
    *(f"imagenet/{v}/evaluation/valid.csv.gz" for v in ("6.2", "6.3")),
    *(
        f"go/{v}/{stage}.csv.gz"
        for v in ("6.2", "6.3")
        for stage in ("cold", "endpoint")
    ),
)


def render(md, language, guide, layout):
    zh = language == "zh"
    if not guide:
        label = "评论" if zh else "Comments"
        hint = "启用 JavaScript 查看评论。" if zh else "Enable JavaScript to view comments."
        md += (
            f'\n\n## {label}\n\n<div class="comments" lang="{language}">'
            f'<div role="status"><noscript>{hint}</noscript></div></div>'
        )
    html = markdown.markdown(
        md, extensions=["tables", "fenced_code", "sane_lists", "md_in_html"]
    )
    doc = BeautifulSoup(html, "html.parser")
    title = doc.h1
    byline = doc.select_one(
        'h1 + blockquote:has(a[href="https://trinkle23897.github.io/cv/"])'
    )
    if byline:
        byline.decompose()
    title.extract()
    items = []
    sections = doc.find_all(["h2", "h3", "h4"])
    for slug, heading in zip(GUIDE if guide else ARTICLE, sections, strict=True):
        name = heading.get_text()
        ident = language + "-" + slug
        heading["id"] = ident
        anchor = doc.new_tag(
            "a", href="#" + ident, attrs={"class": "section-link", "aria-label": name}
        )
        if guide and slug in PREVIOUS_DIRS:
            anchor["id"] = language + "-" + PREVIOUS_DIRS[slug]
        anchor.string = "#"
        heading.insert(0, anchor)
        items.append(
            f'<li class="toc-level-{heading.name[-1]}"><a href="#{ident}">{escape(name)}</a></li>'
        )
    back = ""
    if guide:
        text = "← 返回正文" if zh else "← Back to the article"
        back = f'<p class="back"><a href="index.html#{language}">{text}</a></p>'
    for table in doc.find_all("table"):
        table.wrap(
            doc.new_tag(
                "div",
                attrs={
                    "class": "table-scroll",
                    "tabindex": "0",
                    "role": "region",
                    "aria-label": table.th.get_text(" ", strip=True),
                },
            )
        )
        for th in table.select("thead th"):
            th["scope"] = "col"
    for a in doc.select("a[href]"):
        href = a["href"]
        if href.startswith(URL):
            a["href"] = href[len(URL) :] or "index.html"
        if a["href"].endswith((".csv", ".csv.gz")):
            a["download"] = ""
    for img in doc.find_all("img"):
        path = img["src"]
        img["width"], img["height"] = map(str, FIGURES[path])
        data = base64.b64encode((ROOT / path).read_bytes()).decode()
        img["src"] = f"data:image/{Path(path).suffix[1:]};base64,{data}"
        if path not in (GO_CHART, ELO_CHART):
            img["class"] = "sketch"
            if path == DIAGRAM:
                img.parent["class"] = "diagram"
            continue
        figure = BeautifulSoup(
            (ROOT / "site/go-chart.html").read_text(), "html.parser"
        ).figure
        img.parent.replace_with(figure)
        figure.insert(0, img)
        metric = "elo" if path == ELO_CHART else "wins"
        figure["data-metric"] = metric
        if metric == "elo":
            legend = figure.select_one(".go-key").extract()
            figure.select_one(".go-test").replace_with(legend)
            figure["id"] = language + "-go-elo"
            figure.select_one(".go-header span").string = "· Elo"
            figure.figcaption.string = (
                "曲线按最近 10 轮估分，全负或全胜时留空。图例里的分数来自终版独立测试和 6.3 Astra 裸下的战绩。"
                if zh
                else "Curves use the last 10 iterations, with gaps for all wins or all losses. The legend shows the selected policies’ held-out ratings and 6.3 Astra’s direct rating."
            )
            continue
        figure.figcaption.string = (
            "浅色线是每轮 32 盘的胜率，粗线是最近 10 轮的均值。点对手名切换，点曲线看胜局数。"
            if zh
            else "Faint lines show 32-game rounds. Bold lines average the last 10 rounds. Pick an opponent, then tap or hover for wins."
        )
    words = sum(
        1 if w.isascii() else len(w) for w in doc.get_text(" ", strip=True).split()
    )
    minutes = max(1, (words + 499) // 500 if zh else (words + 249) // 250)
    read_time = f"约 {minutes} 分钟" if zh else f"{minutes} min read"
    switch = (
        '<a class="switch-language" href="#en" lang="en">English</a>'
        if zh
        else '<a class="switch-language" href="#zh" lang="zh-CN">中文</a>'
    )
    return layout.format(
        lang=language,
        locale="zh-CN" if zh else "en",
        heading=back + str(title),
        date=DATE,
        read_time=read_time,
        views="次阅读" if zh else "views",
        contents="文章目录" if zh else "Contents",
        skip="跳到正文 ↓" if zh else "Skip to text ↓",
        switch=switch,
        items="\n".join(items),
        body=doc,
    )


def go_results():
    def read(name):
        with (ROOT / "results" / name).open() as f:
            return list(csv.DictReader(f))

    def values(row):
        return {
            "wins": int(row["wins"]),
            "games": int(row["games"]),
            "elo": int(row["elo"]) if row.get("elo") else None,
        }

    players = ("6.3 Astra", "6.2 Astra")
    scores = read("go-elo.csv")

    def panels(rows, direct, stage, field):
        rounds = {
            (r["opponent"], r["author"], int(r["round"])): values(r)[field]
            for r in rows
            if r["evaluation"] == stage
        }
        final = {
            (r["opponent"], r["author"]): values(r)
            for r in rows
            if r["evaluation"] == "held_out" and r["round"] == "300"
        }
        return {
            name: {
                "direct": direct[name],
                "series": [
                    {
                        "values": [rounds[name, author, n] for n in range(301)],
                        "test": final[name, author],
                    }
                    for author in players
                ],
            }
            for name in direct
        }

    direct = {r["opponent"]: values(r) for r in read("go-direct.csv")}
    elo = {r["opponent"]: values(r) for r in scores if r["evaluation"] == "direct"}
    return {
        "wins": panels(read("go.csv"), direct, "development", "wins"),
        "elo": panels(
            scores, {"All three": elo["All three"], **elo}, "trailing_10", "elo"
        ),
        "opponentElo": {
            r["opponent"]: int(r["opponent_elo"])
            for r in scores
            if r["evaluation"] in ("calibration", "direct") and r["opponent_elo"]
        },
    }


def generate(dest, guide):
    folder = ROOT / "site"
    out = "reproduce.html" if guide else "index.html"
    image = GO_CHART if guide else SHARE_CARD
    width, height = FIGURES[image]
    before, layout, after = (
        (folder / "template.html").read_text().split("<!-- article -->")
    )
    values = {
        "META": (folder / "social.html").read_text().strip(),
        "LANG": "en",
        "TITLE": ("Reproducing the experiments · " if guide else "") + POST,
        "DESCRIPTION": (
            "Code, trained models, match records and instructions for reproducing the experiments."
            if guide
            else "No neural nets. Nearly 10 points ahead of AlexNet on ImageNet."
        ),
        "URL": URL + (out if guide else ""),
        "IMAGE": URL + image,
        "IMAGE_WIDTH": str(width),
        "IMAGE_HEIGHT": str(height),
        "IMAGE_ALT": (
            "Win rates against Pachi over 300 iterations of self-play on a 19×19 Go board."
            if guide
            else "A smiling piece of code punches AlexNet and kicks Deep RL in one move."
        ),
        "STYLE": (folder / "style.css").read_text(),
        "EXTRA": ""
        if guide
        else (
            '<script type="application/json" id="rounds">'
            + json.dumps(go_results(), separators=(",", ":"))
            + "</script>"
        ),
        "SCRIPT": "" if guide else (folder / "chart.js").read_text(),
    }
    if not guide:
        values["STYLE"] += "\n" + (folder / "comments.css").read_text()
        values["SCRIPT"] += "\n" + (folder / "comments.js").read_text()
    articles = []
    for lang in ("en", "zh"):
        name = (
            ("REPRODUCE.md" if lang == "en" else "REPRODUCE.zh.md")
            if guide
            else (
                "beating-neural-nets.en.md"
                if lang == "en"
                else "beating-neural-nets.md"
            )
        )
        articles.append(render((ROOT / name).read_text(), lang, guide, layout))
    template = before + "__ARTICLES__" + after
    values["ARTICLES"] = "".join(articles)
    for key, value in values.items():
        template = template.replace("__" + key + "__", value)
    (dest / out).write_text(template)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--publish",
        action="store_true",
        help="Assemble the Pages artifact in a fresh _site",
    )
    args = p.parse_args()
    dest = SITE if args.publish else ROOT
    if args.publish:
        SITE.mkdir()
        for path in PUBLIC:
            (dest / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, dest / path)
        for current, previous in PREVIOUS_DIRS.items():
            shutil.copytree(dest / current, dest / previous)
    for guide in [False, True]:
        generate(dest, guide)


if __name__ == "__main__":
    main()
