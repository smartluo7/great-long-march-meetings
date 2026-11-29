# -*- coding: utf-8 -*-
"""把逐条字幕合并成带发言人的台词本段落。

输入：
  content_subs_raw.SUBS  —— 原始字幕条（按时间顺序）
  subs_speakers.RUNS     —— 每场的发言人分段 [(start, end, speaker), ...]

输出：
  content_subs.py        —— SUBS[cid] = [{e, ms, sp, t, n}, ...]
"""
import json
import re
import sys

from content_subs_raw import SUBS as RAW
from subs_speakers import RUNS

# 同一发言人内部，超过这个间隔就另起一段
GAP_MS = 4000
# 一段台词最多合并多少字，避免出现一整页
MAX_LEN = 110


def _is_question(text):
    t = text.rstrip("。！？!?…")
    if t.endswith(("吗", "呢", "么")):
        return True
    if re.match(r"^(为什么|怎么|什么|哪里|哪儿|哪个|谁|多少|几时|是不是|有没有|能不能|可不可以|要不要|对不对|好不好|行不行|难道)", t):
        return True
    return False


def _finish(text):
    text = text.strip()
    if not text:
        return text
    if text[-1] in "。！？!?…":
        return text
    return text + ("？" if _is_question(text) else "。")


NO_COMMA_START = (
    "的", "了", "着", "过", "吗", "呢", "吧", "啊", "呀", "嘛", "么",
    "地", "得", "来", "去", "要", "能", "会", "可", "应", "该", "将",
    "把", "被", "让", "给", "对", "向", "从", "为", "以", "而", "并",
    "且", "或", "及", "之", "其", "所", "不", "没", "很", "更", "最",
    "都", "也", "就", "才", "还", "又", "再", "便", "则", "却",
)
ADDRESS = {
    "老毛", "恩来", "博古", "李德", "老彭", "主席", "总理", "同志们", "诸位",
    "泽东", "洛甫", "稼祥", "德怀", "伯承", "剑英", "国焘", "闻天", "尚昆",
    "修权", "陈诚", "辞修", "老总", "少奇", "弼时", "向前", "昌浩",
}

NO_COMMA_END = (
    "的", "地", "得", "了", "着", "过", "把", "被", "在", "和", "与",
    "跟", "对", "向", "从", "为", "以", "而", "并", "且", "或", "及",
    "之", "其", "所", "不", "没", "很", "更", "最", "都", "也", "就",
    "才", "还", "又", "再", "便", "则", "却", "是", "有",
)


def _join(cues):
    texts = [c["t"].strip() for c in cues if c["t"].strip()]
    if not texts:
        return ""
    texts = [re.sub(r"(?<=[\u4e00-\u9fa5])\s+(?=[\u4e00-\u9fa5])", "，", t) for t in texts]
    out = texts[0]
    for i in range(1, len(texts)):
        prev, cur = texts[i - 1], texts[i]
        gap = cues[i]["ms"] - cues[i - 1]["ms"]
        need = (
            len(cur) >= 3
            and (len(prev) >= 3 or prev in ADDRESS)
            and (not cur.startswith(NO_COMMA_START) or (gap >= 1200 and cur.startswith(("还", "也", "但是", "可是", "不过", "所以", "因为"))))
            and not prev.endswith(("，", "、", "：", "；"))
            and not cur.startswith(("，", "、", "：", "；"))
            and (
                (gap >= 1800 and not prev.endswith(("的", "地", "得")))
                or (not prev.endswith(NO_COMMA_END))
            )
        )
        out += ("，" if need else "") + cur
    return _finish(out)


def _blocks(cues):
    blocks = []
    cur = []
    for c in cues:
        if cur and (
            c["e"] != cur[-1]["e"]
            or c["ms"] - cur[-1]["ms"] > GAP_MS
            or sum(len(x["t"]) for x in cur) >= MAX_LEN
        ):
            blocks.append(cur)
            cur = []
        cur.append(c)
    if cur:
        blocks.append(cur)
    return blocks


def build_chapter(cid):
    cues = RAW.get(cid) or []
    runs = RUNS.get(cid)
    if not cues:
        return []
    if not runs:
        raise SystemExit("missing speaker runs: %s" % cid)
    runs = sorted(runs, key=lambda r: r[0])
    pos = 0
    out = []
    for start, end, sp in runs:
        if start != pos:
            raise SystemExit("%s: run starts at %s, expected %s" % (cid, start, pos))
        if end < start or end >= len(cues):
            raise SystemExit("%s: bad run end %s" % (cid, end))
        chunk = cues[start:end + 1]
        for b in _blocks(chunk):
            text = _join(b)
            if not text:
                continue
            out.append({
                "e": b[0]["e"],
                "ms": b[0]["ms"],
                "sp": sp,
                "t": text,
                "n": len(b),
            })
        pos = end + 1
    if pos != len(cues):
        raise SystemExit("%s: runs cover %s of %s cues" % (cid, pos, len(cues)))
    return out


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "content_subs.py"
    data = {cid: build_chapter(cid) for cid in RAW}
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# -*- coding: utf-8 -*-\n")
        f.write('"""剧集字幕原文节选（按发言人合并成台词本段落）。\n\n')
        f.write("数据来自 1080p WEB-DL 内嵌简体中文字幕轨；字幕轨无人名，\n")
        f.write("发言人按剧情上下文标注，旁白标“旁白”。\n")
        f.write('"""\n\n')
        f.write("SUBS = ")
        f.write(json.dumps(data, ensure_ascii=False, indent=1))
        f.write("\n")
    cues = sum(len(v) for v in RAW.values())
    blocks = sum(len(v) for v in data.values())
    print("wrote %s: %s chapters, %s cues -> %s blocks" % (out_path, len(data), cues, blocks))


if __name__ == "__main__":
    main()
