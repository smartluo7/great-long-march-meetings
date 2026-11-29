# -*- coding: utf-8 -*-
"""构建单文件《伟大的长征·会议全录》HTML"""
import base64
import html
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from content_meta import (META, SERIES, STATS, RATING_NOTE, ACTS, READING_NOTES,
                          TIMELINE, SOURCES, SOURCE_NOTE, CAST)
from content_ch_a import CHAPTERS_A
from content_ch_b import CHAPTERS_B
from content_ch_c import CHAPTERS_C
from content_ch_d import CHAPTERS_D
from content_appendix import EXTRA_MEETINGS
from content_detail import DETAIL
from content_subs import SUBS

CHAPTERS = CHAPTERS_A + CHAPTERS_B + CHAPTERS_C + CHAPTERS_D
for _c in CHAPTERS:
    _c["detail"] = DETAIL.get(_c["id"], [])
    _c["subs"] = SUBS.get(_c["id"], [])
assert len(CHAPTERS) == 24, len(CHAPTERS)
DETAIL_COUNT = sum(len([l for l in c["detail"] if l.get("k") != "history"]) for c in CHAPTERS)
SUB_COUNT = sum(len(c["subs"]) for c in CHAPTERS)
SUB_CUE_COUNT = sum(sum(r.get("n", 1) for r in c["subs"]) for c in CHAPTERS)

REPO_URL = "https://github.com/smartluo7/great-long-march-meetings"
REPO_NAME = "smartluo7/great-long-march-meetings"
GITHUB_ICON = ('<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false">'
               '<path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 '
               '0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53'
               '.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 '
               '0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27s1.36.09 2 .27'
               'c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95'
               '.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8z"/></svg>')


def repo_link(cls):
    return f'''<a class="{cls}" href="{REPO_URL}" target="_blank" rel="noopener noreferrer" aria-label="在 GitHub 打开项目仓库">
  {GITHUB_ICON}<span>GitHub 仓库</span><em>{REPO_NAME}</em><i>↗</i>
</a>'''

ACT_CN = {1: "一", 2: "二", 3: "三", 4: "四", 5: "五"}
ACT_LABEL = {n: "卷" + c for n, c in ACT_CN.items()}
ACT_IMG = {1: "ep09_2.jpg", 2: "ep17_1.jpg", 3: "ep42_1.jpg", 4: "ep47_1.jpg", 5: "ep60_2.jpg"}

MEETING_NAMES = {
    "ruijin": "中华苏维埃第二次全国代表大会（二苏大）",
    "guangchang": "广昌战役检讨会议（剧中）",
    "sanrentuan": "1934年6月中央政治局扩大会议（剧中）",
    "lushan": "庐山军事会议",
    "xiangjiang": "湘江渡江决策会议（剧中）",
    "tongdao": "通道会议（紧急军事会议）",
    "liping": "黎平会议（中央政治局会议）",
    "houchang": "猴场会议（中央政治局会议）",
    "zunyi": "遵义会议（中央政治局扩大会议）",
    "jiming": "鸡鸣三省会议（中央政治局常委会议）",
    "gouba": "苟坝会议（中央政治局会议）",
    "huili": "会理会议（中央政治局扩大会议）",
    "luding": "泸定会议（中央政治局常委会议）",
    "lianghekou": "两河口会议（中央政治局扩大会议）",
    "luhua": "芦花会议（中央政治局会议）",
    "shawo": "沙窝会议（中央政治局会议）",
    "maoergai": "毛儿盖会议（中央政治局会议）",
    "baxi": "巴西会议 / 俄界会议（中央政治局会议）",
    "bangluo": "榜罗镇会议（中央政治局常委会议）",
    "xiasivan": "下寺湾会议（中央政治局会议）",
    "wayaobao": "瓦窑堡会议（中央政治局扩大会议）",
    "jinxi": "晋西会议（中央政治局会议）",
    "minzhou": "岷州会议（中共中央西北局会议）",
    "xian": "西安事变后的中央政治局会议",
}
LINE_TAG = {"quote": "剧", "summary": "纪要", "scene": "场面", "history": "史料"}
LINE_CLASS = {"quote": "quote", "summary": "summary", "scene": "scene", "history": "history"}

_cache = {}
TRANSCRIPT_B64 = ""


def esc(s):
    return html.escape(str(s), quote=True)


def data_uri(rel):
    if rel in _cache:
        return _cache[rel]
    path = os.path.join(HERE, rel)
    if not os.path.exists(path):
        raise SystemExit("missing image: " + path)
    mime = "image/png" if rel.lower().endswith(".png") else "image/jpeg"
    with open(path, "rb") as f:
        uri = "data:%s;base64,%s" % (mime, base64.b64encode(f.read()).decode("ascii"))
    _cache[rel] = uri
    return uri


def still_uri(name):
    return data_uri(os.path.join("img", "stills", name))


def short_decision(text):
    parts = re.split(r"[。；]", text)
    return (parts[0] + "。") if parts and parts[0] else text


def download_buttons(cls):
    return f'''<div class="dl-actions {cls}">
  <button class="dl-btn" type="button" data-dl="html"><b>下载 HTML</b><span>离线全文 · 含剧照</span></button>
  <button class="dl-btn" type="button" data-dl="script"><b>下载会议台词</b><span>纯文字 · 单文件</span></button>
</div>'''


def line_parts(l):
    kind = l.get("k", "summary")
    cls = LINE_CLASS.get(kind, "summary")
    tag = LINE_TAG.get(kind, "纪要")
    text = esc(l["t"])
    if kind in ("quote", "history"):
        text = "“" + text + "”"
    note = f'<span class="lnote">{esc(l["note"])}</span>' if l.get("note") else ""
    return kind, cls, tag, text, note


def render_detail(c):
    entries = c.get("detail") or c["lines"]
    spoken = [l for l in entries if l.get("k") != "history"]
    history = [l for l in entries if l.get("k") == "history"]
    rows = []
    last_phase = None
    for i, l in enumerate(spoken, 1):
        phase = l.get("phase")
        if phase and phase != last_phase:
            rows.append(f'<div class="screen-phase"><span>{esc(phase)}</span></div>')
            last_phase = phase
        kind, cls, tag, text, note = line_parts(l)
        rows.append(f'''<div class="screen-line {cls}">
  <div class="screen-cue"><span class="screen-no">{i:02d}</span><span class="screen-speaker">{esc(l["s"])}</span><span class="tag">{tag}</span></div>
  <div class="screen-said">{text}{note}</div>
</div>''')
    hist = ""
    if history:
        items = "".join(
            f'<p>{line_parts(l)[3]}<span class="lnote">{esc(l["note"])}</span></p>' if l.get("note")
            else f'<p>{line_parts(l)[3]}</p>'
            for l in history)
        hist = f'<div class="screen-history"><h4>史料对照</h4>{items}</div>'
    after = ""
    if len(c["scene"]) > 1:
        after = f'<div class="screen-after"><b>会后</b>{esc(c["scene"][-1])}</div>'
    return f'''<div class="screen">
  <div class="screen-meta"><span>{esc(c["ep_label"])}</span><span>{esc(c["date"])}</span><span>{esc(c["place"])}</span></div>
  <p class="screen-hint">按会议进程整理的逐场明细 · 发言为剧情转述，非逐字台本</p>
  <div class="screen-context"><b>剧情</b>{esc(c["scene"][0])}</div>
  <div class="screen-lines">{''.join(rows)}</div>
  {after}
  {hist}
  <div class="screen-decision"><b>会议决定</b>{esc(c["decision"])}</div>
</div>'''


def fmt_ms(ms):
    return "%d:%02d" % (ms // 60000, ms // 1000 % 60)


def subs_range_text(rows):
    groups = {}
    for r in rows:
        groups.setdefault(r["e"], []).append(r["ms"])
    parts = []
    for ep in sorted(groups):
        ms = groups[ep]
        parts.append(f'第 {ep} 集 {fmt_ms(min(ms))}–{fmt_ms(max(ms))}')
    return " · ".join(parts)


SPEAKER_ALIASES = {
    "画外音": "旁白", "画外": "旁白", "解说": "旁白", "旁白/画外音": "旁白",
    "群声": "众人", "众声": "众人", "众人（齐声）": "众人", "齐声": "众人",
    "与会者": "会场", "与会人员": "会场", "会议": "会场",
}


def normalize_speaker(sp):
    sp = (sp or "").strip()
    return SPEAKER_ALIASES.get(sp, sp or "未标明")


def subs_time_label(c, r):
    eps = sorted({x.get("e") for x in (c.get("subs") or []) if x.get("e")})
    prefix = f'第{r["e"]}集 ' if len(eps) > 1 else ""
    return prefix + fmt_ms(r["ms"])


def render_subs(c):
    rows = c.get("subs") or []
    if not rows:
        return '<div class="screen"><p class="screen-hint">本场暂无字幕节选。</p></div>'
    meta = subs_range_text(rows)
    blocks = []
    for r in rows:
        sp = normalize_speaker(r.get("sp"))
        cls = " narration" if sp == "旁白" else (" crowd" if sp == "众人" else (" meta" if sp in ("会场", "未标明") else ""))
        blocks.append(f'''<div class="script-block{cls}">
  <div class="script-who"><span class="script-name">{esc(sp)}</span><span class="script-time">{subs_time_label(c, r)}</span></div>
  <p class="script-said">{esc(r["t"])}</p>
</div>''')
    return f'''<div class="screen screen-subs">
  <div class="screen-meta"><span>台词原文 · {meta}</span><span>字幕节选</span></div>
  <p class="screen-hint">按剧情上下文标注发言人，并把字幕碎句合并成台词段落；字幕轨本身不带人名，旁白标“旁白”，群声标“众人”。</p>
  <div class="script">{''.join(blocks)}</div>
  <p class="sub-source">字幕来源：剧集 1080p WEB-DL 内嵌简体中文字幕轨。仅作评论、研究与对照之用。</p>
</div>'''


def render_subs_text(c):
    rows = c.get("subs") or []
    if not rows:
        return ""
    blocks = []
    for r in rows:
        sp = normalize_speaker(r.get("sp"))
        cls = " narration" if sp == "旁白" else (" crowd" if sp == "众人" else (" meta" if sp in ("会场", "未标明") else ""))
        blocks.append(f'''<div class="s-block{cls}">
  <div class="s-who"><span class="s-speaker">{esc(sp)}</span><span class="s-time">{subs_time_label(c, r)}</span></div>
  <p class="s-said">{esc(r["t"])}</p>
</div>''')
    return f'''<div class="m-subs">
  <h3>台词原文（字幕节选）</h3>
  <p class="m-subnote">{subs_range_text(rows)} · 按剧情上下文标注发言人，碎句已合并为台词段落；字幕轨本身不带人名。</p>
  <div class="s-script">{''.join(blocks)}</div>
</div>'''


# ---------------------------------------------------------------- fragments
def render_nav():
    out = ['<nav class="side-nav" aria-label="章节导航">',
           '<a class="nav-top" href="#top"><span class="tick"></span>卷首 · 阅读说明</a>']
    for act in ACTS:
        chs = [c for c in CHAPTERS if c["act"] == act["n"]]
        out.append('<div class="nav-act"><span>%s · %s</span><em>%d 场</em></div>'
                   % (ACT_LABEL[act["n"]], esc(act["title"]), len(chs)))
        for c in chs:
            out.append('<a class="nav-link" data-target="%s" href="#%s"><span class="n">%s</span>%s</a>'
                       % (c["id"], c["id"], c["no"], esc(c["name"])))
    out.append('<div class="nav-act"><span>附录</span><em>Appendix</em></div>')
    for sid, label in [("timeline", "关键时间线"), ("appendix", "其他会场"),
                       ("cast", "人物表"), ("sources", "资料与方法")]:
        out.append('<a class="nav-link nav-sub" data-target="%s" href="#%s"><span class="n">·</span>%s</a>'
                   % (sid, sid, label))
    out.append("</nav>")
    return "\n".join(out)


def render_hero():
    hero_img = still_uri("ep17_1.jpg")
    return f'''<header class="hero" id="hero">
  <div class="hero-bg" style="background-image:url('{hero_img}')"></div>
  <div class="hero-veil"></div>
  <div class="hero-inner">
    <p class="hero-kicker">会议全录 · THE GREAT LONG MARCH · 1934—1937</p>
    <h1 class="hero-title">伟大的长征</h1>
    <div class="hero-sub">
      <div class="hero-seal" aria-hidden="true"><span>会</span><span>议</span><span>全</span><span>录</span></div>
      <div>
        <h2>所有开会的戏</h2>
        <p>24 场会议 · 纪要 / 明细 / 台词原文 · 剧照索引</p>
      </div>
    </div>
    {download_buttons("hero-actions")}
    {repo_link("repo-link hero-repo")}
  </div>
  <div class="hero-meta" aria-hidden="true">THE GREAT LONG MARCH · 60 EPISODES · 2026</div>
  <div class="hero-scroll" aria-hidden="true">向下</div>
</header>'''


def render_intro():
    notes = []
    for i, n in enumerate(READING_NOTES, 1):
        notes.append(f'''<div class="note">
  <div class="idx">0{i}</div>
  <h3>{esc(n["h"])}</h3>
  <p>{esc(n["p"])}</p>
</div>''')
    stats = "".join(
        f'<div class="stat"><b>{esc(v)}<i>{esc(u)}</i></b><span>{esc(l)}</span></div>'
        for v, u, l in STATS)
    return f'''<section class="section" id="top">
  <div class="wrap">
    <div class="intro-top reveal">
      <div>
        <p class="kicker">卷首</p>
        <h2 class="section-title">整理说明</h2>
        <p class="lead">《伟大的长征》共六十集，时间从1934年的瑞金到1937年的延安。这份文档按剧中顺序整理二十四场会议：时间、地点、在场者、议题、决定，以及剧中出现的发言、剧照和可对照的史实。</p>
      </div>
      <div class="intro-quote">
        <b>缘起</b>“谁去把《伟大的长征》里面所有开会的戏混剪到一起吧，或者台词整理成一个文档。”<br>—— 一位朋友，朋友圈
      </div>
    </div>
    <div class="notes reveal">{''.join(notes)}</div>
    <div class="stats reveal">{stats}</div>
    <p class="stats-note">评分与评价人数截至 2026 年 11 月 29 日。剧集为文艺创作，本文档中的“史实坐标”仅作对照。</p>
  </div>
</section>'''


def render_series():
    rows = [
        ("剧名", SERIES["name"]),
        ("类型", SERIES["type"]),
        ("体量", "%s · %s" % (SERIES["episodes"], SERIES["duration"])),
        ("首播", SERIES["premiere"] + "（" + SERIES["status"] + "）"),
        ("播出", SERIES["platforms"]),
        ("导演", SERIES["director"]),
        ("编剧", SERIES["writers"]),
        ("主演", SERIES["cast"]),
        ("拍摄", SERIES["shoot"]),
        ("出品", SERIES["production"]),
    ]
    facts = "".join(
        f'<dt>{esc(k)}</dt><dd>{esc(v)}</dd>' for k, v in rows)
    return f'''<section class="series" id="series">
  <div class="wrap">
    <p class="kicker">剧集档案</p>
    <div class="series-grid">
      <figure class="poster reveal">
        <img src="{data_uri("img/poster_270.jpg")}" alt="《伟大的长征》官方海报" title="点击放大" loading="lazy" decoding="async">
        <figcaption>官方海报</figcaption>
      </figure>
      <div class="reveal">
        <h2 class="section-title">剧集基本信息</h2>
        <dl class="facts">{facts}</dl>
      </div>
    </div>
    <p class="stats-note">{esc(RATING_NOTE)}</p>
  </div>
</section>'''


def render_index():
    rows = []
    for c in CHAPTERS:
        rows.append(f'''<a class="index-row" href="#{c["id"]}">
  <span class="idx-no">{ACT_LABEL[c["act"]]}</span>
  <span class="idx-main"><b>{esc(c["name"])}</b><span>{esc(c["place"])}<em class="m-date"> · {esc(c["date"])}</em></span></span>
  <span class="idx-date">{esc(c["date"])}</span>
  <span class="idx-decision">{esc(short_decision(c["decision"]))}</span>
</a>''')
    return f'''<section class="section" id="meetings">
  <div class="wrap">
    <p class="kicker">速查</p>
    <h2 class="section-title">会议速查表</h2>
    <p class="lead">按剧中时间排序。点击任意一行，跳到那一场的档案、台词与剧照。表中“决定了什么”只取每场会议的核心结论。</p>
    <div style="height:36px"></div>
    <div class="index-head"><span>幕</span><span>会议</span><span>时间</span><span>决定了什么</span></div>
    {''.join(rows)}
  </div>
</section>'''


def render_act(act):
    chs = [c for c in CHAPTERS if c["act"] == act["n"]]
    bg = still_uri(ACT_IMG[act["n"]])
    return f'''<section class="act" id="{act["id"]}">
  <div class="act-bg" style="background-image:url('{bg}')"></div>
  <div class="wrap">
    <p class="act-kicker">{ACT_LABEL[act["n"]]} · ACT {["I","II","III","IV","V"][act["n"]-1]}</p>
    <h2 class="act-title">{esc(act["title"])}</h2>
    <p class="act-range">{esc(act["range"])}</p>
    <p class="act-lead">{esc(act["lead"])}</p>
    <p class="act-count"><b>{len(chs):02d}</b>场会议</p>
  </div>
</section>'''


def render_chapter(c, prev_c, next_c):
    chips = "".join(f'<span class="chip">{esc(x)}</span>' for x in c["chips"])
    dossier = "".join(
        f'<div class="d-row"><div class="d-label">{esc(k)}</div><div class="d-val">{esc(v)}</div></div>'
        for k, v in [("会议", MEETING_NAMES[c["id"]])] + list(c["dossier"]))
    scene = "".join(f"<p>{esc(p)}</p>" for p in c["scene"])
    lines = []
    for l in c["lines"]:
        kind, cls, tag, text, note = line_parts(l)
        lines.append(f'''<div class="line {cls}">
  <div class="speaker">{esc(l["s"])}<span class="tag">{tag}</span></div>
  <div class="said">{text}{note}</div>
</div>''')
    gallery = "".join(
        f'''<figure class="still"><img src="{still_uri(s["f"])}" alt="{esc(s["cap"])}" title="点击放大" loading="lazy" decoding="async"><figcaption><b>剧照</b>{esc(s["cap"])}</figcaption></figure>'''
        for s in c["stills"])
    gclass = {2: "g2", 3: "g3", 4: "g4"}.get(len(c["stills"]), "g2")
    prev_link = ""
    if prev_c:
        prev_link = f'<a class="prev" href="#{prev_c["id"]}"><span>上一场</span>{prev_c["no"]} · {esc(prev_c["name"])}</a>'
    next_link = ""
    if next_c:
        next_link = f'<a class="next" href="#{next_c["id"]}"><span>下一场</span>{next_c["no"]} · {esc(next_c["name"])}</a>'
    cid = c["id"]
    tabs = f'''<div class="t-tabs" role="tablist" aria-label="台词视图">
      <button class="t-tab is-active" type="button" role="tab" id="tab-{cid}-summary" aria-controls="pane-{cid}-summary" aria-selected="true" data-tab="summary">台词纪要</button>
      <button class="t-tab" type="button" role="tab" id="tab-{cid}-detail" aria-controls="pane-{cid}-detail" aria-selected="false" tabindex="-1" data-tab="detail">逐场明细</button>
      <button class="t-tab" type="button" role="tab" id="tab-{cid}-subs" aria-controls="pane-{cid}-subs" aria-selected="false" tabindex="-1" data-tab="subs">台词原文</button>
    </div>'''
    return f'''<section class="chapter" id="{cid}">
  <div class="wrap">
    <header class="ch-head reveal">
      <p class="ch-kicker">第 {c["no"]} 场 · {esc(c["ep_label"])}</p>
      <h2 class="ch-title">{esc(c["name"])}</h2>
      <div class="chips"><span class="chip red">{esc(c["ep_label"])}</span><span class="chip">{esc(c["date"])}</span><span class="chip">{esc(c["place"])}</span>{chips}</div>
    </header>
    <div class="dossier reveal">
      {dossier}
      <div class="decision"><b>会议决定</b>{esc(c["decision"])}</div>
    </div>
    <div class="scene reveal">{scene}</div>
    <div class="transcript reveal" data-transcript>
      <div class="t-head">
        <div class="t-title"><h3>台词 · TRANSCRIPT</h3><span>纪要=发言转述 · 明细=逐场展开 · 台词=字幕原文 · 剧=剧集原话 · 史料=党史引文</span></div>
        {tabs}
      </div>
      <div class="t-pane is-active" id="pane-{cid}-summary" data-pane="summary" role="tabpanel" aria-labelledby="tab-{cid}-summary">
        <div class="t-body">{''.join(lines)}</div>
      </div>
      <div class="t-pane" id="pane-{cid}-detail" data-pane="detail" role="tabpanel" aria-labelledby="tab-{cid}-detail" hidden>
        {render_detail(c)}
      </div>
      <div class="t-pane" id="pane-{cid}-subs" data-pane="subs" role="tabpanel" aria-labelledby="tab-{cid}-subs" hidden>
        {render_subs(c)}
      </div>
    </div>
    <div class="gallery {gclass} reveal">{gallery}</div>
    <div class="history-note reveal"><h4>史实坐标</h4><p>{esc(c["history"])}</p></div>
    <div class="pull reveal"><p>{esc(c["pull"])}</p></div>
    <nav class="ch-nav" aria-label="章节翻页">{prev_link}{next_link}</nav>
  </div>
</section>'''


def render_chapters():
    out = []
    for act in ACTS:
        out.append(render_act(act))
        chs = [c for c in CHAPTERS if c["act"] == act["n"]]
        for c in chs:
            i = CHAPTERS.index(c)
            prev_c = CHAPTERS[i - 1] if i > 0 else None
            next_c = CHAPTERS[i + 1] if i < len(CHAPTERS) - 1 else None
            out.append(render_chapter(c, prev_c, next_c))
    return "\n".join(out)


def render_timeline():
    items = []
    for t in TIMELINE:
        cls = "tl-item meeting" if t["m"] else "tl-item"
        inner = f'''<div class="tl-date">{esc(t["d"])}</div>
<div class="tl-axis"><span class="tl-dot"></span></div>
<div class="tl-content"><div class="tl-title">{esc(t["t"])}<span class="tl-place">{esc(t["s"])}</span>{'<span class="tl-badge">会议</span>' if t["m"] else ''}</div></div>'''
        if t["m"] and t.get("ch"):
            items.append(f'<a class="{cls}" href="#{t["ch"]}">{inner}</a>')
        else:
            items.append(f'<div class="{cls}">{inner}</div>')
    return f'''<section class="section" id="timeline">
  <div class="wrap">
    <p class="kicker">附录一</p>
    <h2 class="section-title">关键时间线</h2>
    <p class="lead">从1934年1月的六届五中全会，到1937年1月中央机关迁驻延安。红点为会议节点，点击可跳到对应章节；非会议的军事与政治节点以空心点标出。</p>
    <div class="timeline">{''.join(items)}</div>
  </div>
</section>'''


def render_appendix():
    cards = "".join(
        f'''<div class="extra">
  <div class="ep">{esc(x["ep"])}</div>
  <h3>{esc(x["name"])}</h3>
  <p>{esc(x["note"])}</p>
</div>''' for x in EXTRA_MEETINGS)
    return f'''<section class="section" id="appendix">
  <div class="wrap">
    <p class="kicker">附录二</p>
    <h2 class="section-title">其他会场</h2>
    <p class="lead">剧中还出现了这些会议场景。它们不在主线二十四场之内，但也是剧中的重要会议。</p>
    <div class="extra-grid">{cards}</div>
  </div>
</section>'''


def render_cast():
    cards = "".join(
        f'''<div class="cast-card">
  <div class="cast-actor">{esc(a)}</div>
  <div class="cast-role">{esc(r)}</div>
  <p class="cast-note">{esc(n)}</p>
</div>''' for a, r, n in CAST)
    return f'''<section class="section" id="cast">
  <div class="wrap">
    <p class="kicker">附录三</p>
    <h2 class="section-title">人物表</h2>
    <p class="lead">这里列出与二十四场会议关系较密的主要人物，以及剧中的扮演者。</p>
    <div class="cast-grid">{cards}</div>
    <p class="cast-hint">据电视猫演员表整理，全剧共 187 组角色；此处只取与会议场景直接相关者。</p>
  </div>
</section>'''


def render_sources():
    items = "".join(
        f'''<div class="source">
  <div class="no">{i:02d}</div>
  <div><a href="{esc(s["u"])}" target="_blank" rel="noopener noreferrer">{esc(s["n"])}</a><p>{esc(s["d"])}</p><span class="url">{esc(s["u"])}</span></div>
</div>''' for i, s in enumerate(SOURCES, 1))
    return f'''<section class="section" id="sources">
  <div class="wrap">
    <p class="kicker">附录四</p>
    <h2 class="section-title">资料与方法</h2>
    <p class="lead">剧集官方台本未公开。以下是整理时使用的资料和方法。</p>
    <div class="sources">{items}</div>
    <div class="method">
      <h3>整理方法</h3>
      <p>先按六十集分集剧情逐集标出会议场景，确定“第几集、谁在场、争论什么”；再摘录剧集内嵌字幕轨中会议戏的对白，按剧情上下文标注发言人并合并碎句；最后用党史资料核对会议时间、地点、参会人与决议。三者不一致时，以史实为准，并在“史实坐标”中注明。</p>
      <p>台词分五类：标“台词”的，是剧集内嵌字幕轨的原文节选，已按发言人合并成段落；带引号并标“剧”的，是分集剧情或剧照字幕中出现的剧集原话；标“纪要”的，是按剧情整理的发言转述；标“场面”的，是镜头里的动作与场面；标“史料”的，引自党史文献。剧集台本未公开，逐字台词请以剧集为准。</p>
      <p>部分会议在剧中只有一两句台词或一个过场，档案卡中的“在场”按史实补全；剧集为文艺创作，人物、台词与细节有艺术加工。若你手上有剧集字幕或更准确的资料，这份文档可以继续校对。</p>
    </div>
    <p class="disclaimer">{esc(SOURCE_NOTE)}</p>
  </div>
</section>'''


def render_footer():
    return f'''<footer class="footer">
  <div class="wrap">
    <div class="footer-top">
      <div>
        <p class="footer-title">伟大的长征 · 会议全录</p>
        <p class="footer-sub">所有开会的戏 · 24 场 · 1934—1937 · 单文件离线版</p>
      </div>
      <div class="footer-mark" aria-hidden="true"><span>会</span><span>议</span><span>全</span><span>录</span></div>
    </div>
    <div class="footer-rule"></div>
    <div class="footer-dl">
      <div class="footer-dl-copy">
        <p class="footer-dl-kicker">下载</p>
        <h3>下载这份文档</h3>
        <p>全文 HTML 含全部剧照；台词明细为纯文字版，适合打印和引用。</p>
        {repo_link("repo-link footer-repo")}
      </div>
      {download_buttons("footer-actions")}
    </div>
    <div class="footer-dl-rule"></div>
    <div class="footer-foot">
      <span>整理：Claude · {esc(META["compiled"])}</span>
      <span>剧照与字幕版权归中央广播电视总台及剧方所有 · 字幕为节选，仅供评论、研究与对照</span>
      <a href="#top">回到开头 ↑</a>
    </div>
  </div>
</footer>'''


def render_transcript_doc():
    css = open(os.path.join(HERE, "assets", "transcript.css"), encoding="utf-8").read()
    toc = "".join(
        f'<li><a href="#m-{c["id"]}"><span class="n">{c["no"]}</span><span>{esc(c["name"])}</span><span class="ep">{esc(c["ep_label"])}</span></a></li>'
        for c in CHAPTERS)
    sections = []
    for c in CHAPTERS:
        meta = "".join(
            f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in c["dossier"])
        entries = c.get("detail") or c["lines"]
        spoken = [l for l in entries if l.get("k") != "history"]
        history = [l for l in entries if l.get("k") == "history"]
        rows = []
        last_phase = None
        for i, l in enumerate(spoken, 1):
            phase = l.get("phase")
            if phase and phase != last_phase:
                rows.append(f'<li class="t-phase">{esc(phase)}</li>')
                last_phase = phase
            kind, cls, tag, text, note = line_parts(l)
            rows.append(f'''<li class="t-line {cls}">
  <div class="t-cue"><span class="t-no">{i:02d}</span><span class="t-speaker">{esc(l["s"])}</span><span class="t-tag">{tag}</span></div>
  <div class="t-said">{text}{note}</div>
</li>''')
        hist = ""
        if history:
            items = "".join(
                f'<p>{line_parts(l)[3]}<span class="t-note">{esc(l["note"])}</span></p>' if l.get("note")
                else f'<p>{line_parts(l)[3]}</p>' for l in history)
            hist = f'<div class="t-history"><h3>史料对照</h3>{items}</div>'
        after = ""
        if len(c["scene"]) > 1:
            after = f'<p class="m-after"><b>会后</b>　{esc(c["scene"][-1])}</p>'
        sections.append(f'''<section class="meeting" id="m-{c["id"]}">
  <p class="m-kicker">第 {c["no"]} 场 · {esc(c["ep_label"])}</p>
  <h2>{esc(c["name"])}</h2>
  <p class="m-formal">{esc(MEETING_NAMES[c["id"]])}</p>
  <dl class="m-meta">{meta}</dl>
  <p class="m-decision"><b>会议决定</b>{esc(c["decision"])}</p>
  <p class="m-context"><b>剧情</b>　{esc(c["scene"][0])}</p>
  <ol class="t-list">{''.join(rows)}</ol>
  {render_subs_text(c)}
  {after}
  {hist}
</section>''')
    sources = "".join(
        f'<p><a href="{esc(s["u"])}" target="_blank" rel="noopener noreferrer">{esc(s["n"])}</a>　{esc(s["d"])}</p>'
        for s in SOURCES)
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>伟大的长征 · 会议台词与明细</title>
<meta name="description" content="《伟大的长征》24 场会议台词明细，纯文字单文件，可打印。">
<meta name="color-scheme" content="light">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' fill='%239C2B20'/%3E%3Ctext x='32' y='45' font-size='36' text-anchor='middle' fill='%23F4EEE2' font-family='serif'%3E%E5%8F%B0%3C/text%3E%3C/svg%3E">
<style>{css}</style>
</head>
<body>
<main class="wrap">
  <header class="cover">
    <p class="cover-kicker">THE GREAT LONG MARCH · TRANSCRIPT · 1934—1937</p>
    <h1>伟大的长征</h1>
    <h2>会议台词与明细</h2>
    <p class="cover-lead">二十四场会议，按剧中时间顺序整理。每一场保留会议档案、会议进程、逐条发言与会议决定；{SUB_CUE_COUNT} 条字幕整理为 {SUB_COUNT} 段带发言人的台词，{DETAIL_COUNT} 条逐场明细按报告、交锋、表决和会后展开。纯文字排版，不含剧照，便于阅读、打印与引用。</p>
    <div class="cover-meta">
      <span><b>24</b> 场会议</span>
      <span><b>{SUB_COUNT}</b> 段台词</span>
      <span><b>{DETAIL_COUNT}</b> 条明细</span>
      <span><b>60</b> 集剧集</span>
      <span><b>1934.1—1937.1</b></span>
      <span>整理于 {esc(META["compiled"])}</span>
    </div>
    <div class="cover-actions">
      <button class="solid" type="button" onclick="window.print()">打印 / 存为 PDF</button>
      <a href="index.html">返回全文版</a>
      <a href="{REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub 仓库 ↗</a>
    </div>
  </header>

  <nav class="toc" id="toc">
    <h2>目录</h2>
    <p>点击任意一场，跳到该场明细。文中“字幕”为剧集字幕原文节选并经合并，“剧”为其他可核对的短引文，“纪要”为按会议进程整理的发言转述，“场面”为镜头动作，“史料”引自党史文献。</p>
    <ol class="toc-list">{toc}</ol>
  </nav>

  {''.join(sections)}

  <footer class="colophon">
    <h2>整理说明</h2>
    <p>这份文件是《伟大的长征》会议台词的纯文字整理，不是剧集官方台本。标“字幕/台词”的，是剧集 1080p WEB-DL 内嵌简体中文字幕轨的原文节选，已按发言人合并成段落；标“剧”的，是其他可核对的短引文；标“纪要”的，是按剧情整理的发言转述；标“场面”的，是镜头里的动作与场面；标“史料”的，引自党史文献。字幕为节选，未收录全剧台词；字幕轨本身不带人名，发言人按剧情上下文标注，旁白标“旁白”。</p>
    <p>部分会议在剧中以旁白带过，字幕节选会保留这些旁白；也有部分会议只呈现一两句台词或一个过场，明细按剧中呈现整理，未虚构对白。会议时间、地点、在场与决议参考公开党史资料核对。</p>
    <p>{esc(SOURCE_NOTE)}</p>
    <p>项目仓库：<a href="{REPO_URL}" target="_blank" rel="noopener noreferrer">{REPO_NAME}</a></p>
    <h2>主要来源</h2>
    {sources}
    <p style="margin-top:22px">整理：Claude · {esc(META["compiled"])} · 单文件纯文字版</p>
  </footer>
</main>
<a class="to-top" href="#toc" aria-label="回到目录">↑</a>
</body>
</html>'''


def build():
    global TRANSCRIPT_B64
    css = open(os.path.join(HERE, "assets", "style.css"), encoding="utf-8").read()
    js = open(os.path.join(HERE, "assets", "app.js"), encoding="utf-8").read()
    transcript = render_transcript_doc()
    tpath = os.path.join(ROOT, "伟大的长征·台词明细.html")
    with open(tpath, "w", encoding="utf-8") as f:
        f.write(transcript)
    TRANSCRIPT_B64 = base64.b64encode(transcript.encode("utf-8")).decode("ascii")
    favicon = ("data:image/svg+xml,"
               "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
               "%3Crect width='64' height='64' fill='%239C2B20'/%3E"
               "%3Ctext x='32' y='45' font-size='36' text-anchor='middle' fill='%23F4EEE2'"
               " font-family='serif'%3E%E9%95%BF%3C/text%3E%3C/svg%3E")
    doc = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>伟大的长征 · 会议全录</title>
<meta name="description" content="《伟大的长征》24 场会议场景全录：档案、台词纪要、逐场明细、台词原文（字幕节选，带发言人）、剧照与史实对照。">
<meta name="color-scheme" content="light">
<link rel="icon" href="{favicon}">
<style>{css}</style>
<noscript><style>.reveal{{opacity:1;transform:none}}</style></noscript>
</head>
<body>
<a class="skip" href="#top">跳到正文</a>
<div class="progress" aria-hidden="true"><i id="progressBar"></i></div>
<header class="topbar">
  <span class="topbar-title">伟大的长征 · 会议全录</span>
  <button class="menu-btn" id="menuBtn" aria-label="打开目录" aria-expanded="false" aria-controls="sidebar"><span></span><span></span><span></span></button>
</header>
<div class="backdrop" id="backdrop"></div>
<aside class="sidebar" id="sidebar">
  <div class="side-head">
    <p class="side-kicker">MEETINGS · 1934—1937</p>
    <h2 class="side-title">伟大的长征</h2>
    <p class="side-sub">所有开会的戏</p>
    <div class="side-rule"></div>
  </div>
  {render_nav()}
  <div class="side-foot">会议全录 · 24 场<br>整理于 {esc(META["compiled"])}</div>
</aside>
<main class="main" id="main">
{render_hero()}
{render_intro()}
{render_series()}
{render_index()}
{render_chapters()}
{render_timeline()}
{render_appendix()}
{render_cast()}
{render_sources()}
{render_footer()}
</main>
<script type="text/plain" id="transcriptB64">{TRANSCRIPT_B64}</script>
<div class="lightbox" id="lightbox" hidden>
  <button class="lb-close" id="lbClose" type="button" aria-label="关闭大图">×</button>
  <figure class="lb-figure"><img id="lbImg" alt=""><figcaption id="lbCap"></figcaption></figure>
</div>
<script>{js}</script>
</body>
</html>'''
    out = os.path.join(ROOT, "伟大的长征·会议全录.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)
    shutil.copyfile(out, os.path.join(ROOT, "index.html"))
    shutil.copyfile(tpath, os.path.join(ROOT, "transcript.html"))
    size = os.path.getsize(out) / 1024 / 1024
    tsize = os.path.getsize(tpath) / 1024
    print("built:", out)
    print("size: %.2f MB" % size)
    print("transcript: %.0f KB" % tsize)
    print("images embedded:", len(_cache))


if __name__ == "__main__":
    build()
