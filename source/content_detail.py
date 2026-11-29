# -*- coding: utf-8 -*-
"""详细发言纪要汇总"""
from content_detail_a import DETAIL_A
from content_detail_b import DETAIL_B
from content_detail_c import DETAIL_C
from content_detail_extra import EXTRA

DETAIL = {}
DETAIL.update(DETAIL_A)
DETAIL.update(DETAIL_B)
DETAIL.update(DETAIL_C)


def _merge(base, extra):
    """把补充条目并入原有 phase；同一 phase 内保持补充顺序，并跳过重复条目。"""
    order, groups = [], {}
    from difflib import SequenceMatcher
    seen = {entry.get("t", "") for entry in base}
    seen_texts = [entry.get("t", "") for entry in base]
    for entry in base:
        phase = entry.get("phase", "")
        if phase not in groups:
            order.append(phase)
            groups[phase] = []
        groups[phase].append(entry)
    for entry in extra:
        text = entry.get("t", "")
        if text in seen:
            continue
        if any(SequenceMatcher(None, text, prev).ratio() >= 0.82 for prev in seen_texts):
            continue
        seen.add(text)
        seen_texts.append(text)
        phase = entry.get("phase", "")
        if phase not in groups:
            order.append(phase)
            groups[phase] = []
        groups[phase].append(entry)
    return [entry for phase in order for entry in groups[phase]]


for _cid, _extra in EXTRA.items():
    DETAIL[_cid] = _merge(DETAIL.get(_cid, []), _extra)
