# -*- coding: utf-8 -*-
"""从 lessons/*.md 生成 W03a 的结构化块与检索分片。

机械转换，不做语义改写：
- 块边界 = "## Bxx" 标题；
- 块类型 = B01–B21 固定映射；
- 分片：公式/推导/条件/例题/解题/对比/考点/来源/媒体整块保留，
  散文按段落聚合，目标区间 200–620 token（硬上限 1100）。

契约状态：blocks/chunks 仍为 CANDIDATE_UNPUBLISHED，不是已批准导入协议。
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LESSONS = ROOT / "lessons"
BLOCKS_OUT = ROOT / "knowledge" / "structured-blocks.jsonl"
CHUNKS_OUT = ROOT / "knowledge" / "retrieval-chunks.jsonl"

BLOCK_TYPES = {
    "B01": ("objective", "学习目标与知识边界"),
    "B02": ("prerequisite", "前置知识"),
    "B03": ("definition", "核心定义"),
    "B04": ("lay_explanation", "通俗解释"),
    "B05": ("rigorous_explanation", "严谨的专业解释"),
    "B06": ("mechanism", "工作原理及内部机制"),
    "B07": ("formula", "公式与变量定义"),
    "B08": ("derivation", "公式推导或理论依据"),
    "B09": ("conditions", "适用与不适用条件"),
    "B10": ("example", "典型原创例题"),
    "B11": ("solution", "解题过程"),
    "B12": ("exam_map", "常见考查方式"),
    "B13": ("misconception", "易错点及错误原因"),
    "B14": ("positive_negative", "正例与反例"),
    "B15": ("distinction", "易混概念辨析"),
    "B16": ("comparison", "知识对比表"),
    "B17": ("relation", "相关知识及跨章节引用"),
    "B18": ("summary", "章节总结"),
    "B19": ("self_explanation", "自我解释问题"),
    "B20": ("source", "来源、版本及审核状态"),
    "B21": ("media", "与后续动画、实验及题库的关联建议"),
}

WHOLE_BLOCK_TYPES = {
    "formula", "derivation", "conditions", "example", "solution",
    "comparison", "exam_map", "source", "media",
}

CHUNK_MIN = 200
CHUNK_TARGET = 440
CHUNK_HARD_MAX = 1100
OVERLAP_RATIO = 0.12


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def est_tokens(text: str) -> int:
    """粗略估计：汉字 0.7 token，其他字符 0.32 token；不等同任何具体 tokenizer。"""
    han = len(re.findall(r"[\u4e00-\u9fff]", text))
    other = len(text) - han
    return max(1, math.ceil(han * 0.7 + other * 0.32))


def split_blocks(md: str):
    parts = re.split(r"^## (B\d{2}) ", md, flags=re.MULTILINE)
    head = parts[0]
    out = []
    for i in range(1, len(parts), 2):
        code = parts[i]
        rest = parts[i + 1]
        title = rest.split("\n", 1)[0].strip()
        body = rest.split("\n", 1)[1].strip("\n") if "\n" in rest else ""
        out.append((code, title, body))
    return head, out


def paras(body: str):
    return [p.strip("\n") for p in re.split(r"\n\s*\n", body) if p.strip()]


def chunk_block(text: str, btype: str):
    if btype == "example":
        pieces = [p.strip() for p in re.split(r"(?=【[ETX]】\*\*例)", text) if p.strip()]
        # 例题编号索引行很短，并入第一题，避免产生无意义碎片
        if len(pieces) >= 2 and len(pieces[0]) < 120:
            pieces[1] = pieces[0] + "\n\n" + pieces[1]
            pieces.pop(0)
        # 单题过短时合并相邻题，保证分片可检索。
        j = 0
        while len(pieces) > 1 and j < len(pieces):
            if est_tokens(pieces[j]) < 40:
                k = j + 1 if j + 1 < len(pieces) else j - 1
                merged = pieces[k] + "\n\n" + pieces[j] if k > j else pieces[j] + "\n\n" + pieces[k]
                if len(merged) <= CHUNK_HARD_MAX:
                    pieces[k] = merged
                    pieces.pop(j)
                    j = max(0, k - 1)
                    continue
            j += 1
        return pieces or [text]
    if btype in WHOLE_BLOCK_TYPES and btype != "media":
        return [text]
    ps = paras(text)
    chunks, cur = [], ""
    for p in ps:
        if not cur:
            cur = p
        elif len(cur) + len(p) <= CHUNK_TARGET:
            cur += "\n\n" + p
        else:
            chunks.append(cur)
            tail = cur[-int(len(cur) * OVERLAP_RATIO):] if len(cur) > 40 else ""
            cur = (tail + "\n\n" + p) if tail else p
    if cur:
        chunks.append(cur)
    if len(chunks) >= 2 and len(chunks[-1]) < CHUNK_MIN and len(chunks[-2]) + len(chunks[-1]) <= CHUNK_HARD_MAX:
        chunks[-2] = chunks[-2] + "\n\n" + chunks[-1]
        chunks.pop()
    # 保证每个分片至少 40 est_tokens；短片段与相邻片段合并（硬上限内）。
    def too_small(s):
        return est_tokens(s) < 40
    i = 0
    while len(chunks) > 1 and i < len(chunks):
        if too_small(chunks[i]):
            j = i + 1 if i + 1 < len(chunks) else i - 1
            merged = chunks[j] + "\n\n" + chunks[i] if j > i else chunks[i] + "\n\n" + chunks[j]
            if len(merged) <= CHUNK_HARD_MAX:
                chunks[j] = merged
                chunks.pop(i)
                i = max(0, j - 1)
                continue
        i += 1
    return chunks


def main() -> None:
    blocks, chunks = [], []
    for path in sorted(LESSONS.glob("K-DS01-*.md")):
        m = re.match(r"(K-DS01-\d{3})", path.name)
        if not m:
            continue
        kid = m.group(1)
        md = path.read_text(encoding="utf-8")
        head, parts = split_blocks(md)
        lesson_title = head.splitlines()[0].lstrip("# ").strip()
        order = 0
        for code, title, body in parts:
            order += 1
            btype = BLOCK_TYPES[code][0]
            layer_counts = {k: body.count(f"【{k}】") for k in ("E", "T", "X")}
            block_id = f"{kid}-{code}"
            block = {
                "schema": "sw.block.v0-candidate",
                "contract_status": "CANDIDATE_UNPUBLISHED",
                "block_id": block_id,
                "knowledge_id": kid,
                "lesson_title": lesson_title,
                "seq": order,
                "block_code": code,
                "block_type": btype,
                "title": f"{code} {title}",
                "body_md": body,
                "char_count": len(body),
                "est_tokens": est_tokens(body),
                "content_sha256": sha256_text(body)[:32],
                "layer_tags": [k for k, v in layer_counts.items() if v],
                "layer_marker_counts": layer_counts,
                "formula_refs": sorted(set(re.findall(r"F-OS04-\d{3}[a-z]?", body))),
                "example_refs": sorted(set(re.findall(r"E-OS04-\d{3}-\d{2}", body))),
                "source_refs": sorted(set(re.findall(r"SRC-\d{3}", body))),
                "review_state": "NOT_REVIEWED",
                "content_state": "DRAFT",
                "source_state": "PARTIAL",
            }
            blocks.append(block)
            for ci, piece in enumerate(chunk_block(body, btype), 1):
                chunks.append({
                    "schema": "sw.retrieval_chunk.v0-candidate",
                    "contract_status": "CANDIDATE_UNPUBLISHED",
                    "chunk_id": f"{block_id}-C{ci:02d}",
                    "knowledge_id": kid,
                    "parent_block_id": block_id,
                    "block_type": btype,
                    "seq_in_block": ci,
                    "text": piece,
                    "char_count": len(piece),
                    "est_tokens": est_tokens(piece),
                    "chunk_policy": ("WHOLE_BLOCK" if btype in WHOLE_BLOCK_TYPES else "PARAGRAPH_GROUP")
                    if btype != "example" else "SINGLE_EXAMPLE",
                    "overlap_prev_chars": 0 if (ci == 1 or btype in WHOLE_BLOCK_TYPES) else int(len(piece) * OVERLAP_RATIO),
                    "anchor": f"lessons/{path.name}#{code}",
                    "layer_tags": block["layer_tags"],
                    "review_state": "NOT_REVIEWED",
                })
    with BLOCKS_OUT.open("w", encoding="utf-8", newline="\n") as f:
        for b in blocks:
            f.write(json.dumps(b, ensure_ascii=False) + "\n")
    with CHUNKS_OUT.open("w", encoding="utf-8", newline="\n") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(f"blocks={len(blocks)} chunks={len(chunks)}")
    for name, arr, key in (("block", blocks, "est_tokens"), ("chunk", chunks, "est_tokens")):
        vals = sorted(x[key] for x in arr)
        print(f"{name} tokens min={vals[0]} p50={vals[len(vals)//2]} max={vals[-1]}")


if __name__ == "__main__":
    main()
