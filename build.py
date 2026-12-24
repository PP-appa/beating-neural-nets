"""Build the two bilingual pages and an explicit set of public downloads."""

import argparse
import base64
import csv
import json
import shutil
from pathlib import Path

import markdown
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "_site"
URL = "https://trinkle23897.github.io/beating-neural-nets/"
POST = "Beating Neural Networks with Code"
ARTICLE = (
    "hl",
    "evidence",
    "control",
    "imagenet",
    "go",
    "thoughts",
    "agi",
    "llms",
    "rsi",
    "robotics",
    "reproduce",
    "disclaimer",
    "acknowledgments",
    "citation",
)
GUIDE = (
    "download",
    "verify",
    "control",
    "atari",
    "mujoco",
    "vision",
    "inference",
    "training",
    "cv",
    "go",
    "matches",
    "refit",
)
SHARE_CARD = "figures/code-vs-nets-card.jpeg"
DIAGRAM = "figures/imagenet-policy.webp"
GO_CHART = "figures/go19-pachi.png"
FIGURES = {
    "figures/code-vs-nets.jpeg": (1817, 866),
    DIAGRAM: (1774, 887),
    GO_CHART: (2200, 1302),
    "figures/code-grows-code.webp": (1817, 866),
    SHARE_CARD: (1774, 887),
}
PUBLIC = (
    *FIGURES,
    "results/atari57.csv",
    "results/mujoco11.csv",
    "results/halfcheetah.csv",
    "results/go.csv",
    "cv/scores.csv",
    "results/torchvision.csv.gz",
    "vision/6.3/evaluation/classes.csv",
    *(f"vision/{v}/evaluation/valid.csv.gz" for v in ("6.2", "6.3")),
    *(
        f"go/{v}/{stage}.csv.gz"
        for v in ("6.2", "6.3")
        for stage in ("cold", "endpoint")
    ),
)


def render(md, language, guide):
    zh = language == "zh"
    html = markdown.markdown(
        md, extensions=["tables", "fenced_code", "sane_lists", "md_in_html"]
    )
    doc = BeautifulSoup(html, "html.parser")
    nav = doc.new_tag("nav", attrs={"class": "toc"})
    label = doc.new_tag("div", attrs={"class": "toc-title"})
    label.string = "目录" if zh else "Contents"
    nav.append(label)
    toc = doc.new_tag("ol")
    nav.append(toc)
    doc.h2.insert_before(nav)
    sections = doc.find_all(["h2", "h3"])
    for slug, heading in zip(GUIDE if guide else ARTICLE, sections, strict=True):
        name = heading.get_text()
        ident = language + "-" + slug
        heading["id"] = ident
        anchor = doc.new_tag(
            "a", href="#" + ident, attrs={"class": "section-link", "aria-label": name}
        )
        anchor.string = "#"
        heading.insert(0, anchor)
        entry = doc.new_tag("li", attrs={"class": "toc-level-" + heading.name[-1]})
        link = doc.new_tag("a", href="#" + ident)
        link.string = name
        entry.append(link)
        toc.append(entry)
    if guide:
        back = doc.new_tag("p", attrs={"class": "back"})
        link = doc.new_tag("a", href="index.html#" + language)
        link.string = "← 返回正文" if zh else "← Back to the article"
        back.append(link)
        doc.h1.insert_before(back)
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
        if path != GO_CHART:
            img["class"] = "sketch"
            if path == DIAGRAM:
                img.parent["class"] = "diagram"
            continue
        slider = BeautifulSoup(
            """
        <figure class="go-figure"><div class="inspect" tabindex="0" role="slider"
        aria-valuemin="0" aria-valuemax="300" aria-valuenow="100">
        <output hidden><div><b></b><span>Astra 6.3 <strong></strong></span>
        <span>Astra 6.2 <strong></strong></span></div><i></i><i></i></output></div></figure>
        """,
            "html.parser",
        ).figure
        slider.div["aria-label"] = (
            "逐轮查看对 Pachi 的胜局数" if zh else "Pachi wins by iteration"
        )
        img.parent.replace_with(slider)
        slider.insert(0, img)
        note = doc.new_tag("p", attrs={"class": "go-chart-note"})
        note.string = (
            "在图上移动、轻触，或用方向键查看每轮 32 盘里赢了几盘。"
            if zh
            else "Hover, tap or use the arrow keys to see wins out of 32 games per iteration."
        )
        slider.insert_after(note)
    return str(doc)


def generate(dest, guide):
    folder = ROOT / "site"
    out = "reproduce.html" if guide else "index.html"
    image = GO_CHART if guide else SHARE_CARD
    width, height = FIGURES[image]
    template = (folder / "template.html").read_text()
    counts = []
    if not guide:
        with (ROOT / "results/go.csv").open() as f:
            rows = list(csv.DictReader(f))
        for v in ("6.3", "6.2"):
            data = {
                int(r["round"]): int(r["wins"])
                for r in rows
                if r["author"] == "Astra " + v
                and r["evaluation"] == "development"
                and r["opponent"] == "Pachi 500"
            }
            counts.append([data[n] for n in range(301)])
    values = {
        "TITLE": ("Reproducing the experiments · " if guide else "") + POST,
        "DESCRIPTION": (
            "Code, trained models, match records and instructions for reproducing the experiments."
            if guide
            else "How far can a coding agent take a policy made of code? Three experiments in control, ImageNet classification and 19×19 Go. By Jiayi Weng."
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
        "ROUNDS": json.dumps(counts, separators=(",", ":")),
        "SCRIPT": (folder / "reader.js").read_text()
        + ("" if guide else (folder / "chart.js").read_text()),
    }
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
        values[lang.upper()] = render((ROOT / name).read_text(), lang, guide)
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
    for guide in [False, True]:
        generate(dest, guide)


if __name__ == "__main__":
    main()
