# -*- coding: utf-8 -*-
"""从 lessons/*.md 生成结构化块与检索分片。

只做可复现的机械转换：
- 块边界 = 正文的 "## Bxx" 标题；
- 块类型 = 固定的 B01–B21 语义映射；
- 分片边界 = 段落（连续散文）或整块（公式/推导/表格/例题/解题）；
不做语义改写，不改动 lessons 原文。

契约状态说明：GAP-01（blocks 无结构契约）未关闭，本文件字段仅为
CANDIDATE，不是已批准的导入协议。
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

# 不可按段落机械切分的块：整体成片，保留完整条件/题干/表格
WHOLE_BLOCK_TYPES = {
    "formula",
    "derivation",
    "conditions",
    "example",
    "solution",
    "comparison",
    "exam_map",
    "source",
    "media",
}

CHUNK_MIN = 200
CHUNK_MAX = 620
OVERLAP_RATIO = 0.12


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def est_tokens(text: str) -> int:
    """粗略 token 估计：汉字约 0.7 token，其他字符约 0.32 token。

    仅用于分片长度参考，不宣称与任何具体 tokenizer 一致。
    """
    han = len(re.findall(r"[\u4e00-\u9fff]", text))
    other = len(text) - han
    return max(1, math.ceil(han * 0.7 + other * 0.32))


def split_blocks(md: str):
    parts = re.split(r"^## (B\d{2}) ", md, flags=re.MULTILINE)
    # parts: [前言, "B01", title..., "B02", ...]
    head = parts[0]
    out = []
    for i in range(1, len(parts), 2):
        code = parts[i]
        rest = parts[i + 1]
        lines = rest.split("\n")
        title = lines[0].strip()
        body = "\n".join(lines[1:]).strip("\n")
        out.append((code, title, body))
    return head, out


def paras(body: str):
    """按空行切段，表格/公式行不拆。"""
    raw = [p.strip("\n") for p in re.split(r"\n\s*\n", body) if p.strip()]
    return raw


def chunk_block(text: str, whole: bool, btype: str = ""):
    if btype == "example":
        # 例题块按"例 N"边界切，单题不拆
        pieces = [p.strip() for p in re.split(r"(?=【[ETX]】\*\*例)", text) if p.strip()]
        return pieces if pieces else [text]
    if whole:
        return [text]
    ps = paras(text)
    chunks, cur = [], ""
    for p in ps:
        if not cur:
            cur = p
        elif len(cur) + len(p) <= CHUNK_MAX:
            cur += "\n\n" + p
        else:
            chunks.append(cur)
            # 连续散文保留少量重叠，帮助跨片指代
            tail = cur[-int(len(cur) * OVERLAP_RATIO):]
            cur = (tail + "\n\n" + p) if tail else p
    if cur:
        chunks.append(cur)
    # 过短的尾片并入前片（不越过上限太多）
    if len(chunks) >= 2 and len(chunks[-1]) < CHUNK_MIN and len(chunks[-2]) + len(chunks[-1]) <= CHUNK_MAX + 120:
        chunks[-2] = chunks[-2] + "\n\n" + chunks[-1]
        chunks.pop()
    return chunks


def main() -> None:
    blocks, chunks = [], []
    for path in sorted(LESSONS.glob("K-OS01-*.md")):
        kid = re.match(r"(K-OS01-\d{3})", path.name).group(1)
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
                "formula_refs": sorted(set(re.findall(r"F-OS01-\d{3}", body))),
                "example_refs": sorted(set(re.findall(r"E-OS01-\d{3}-\d{2}", body))),
                "source_refs": sorted(set(re.findall(r"SRC-\d{3}", body))),
                "review_state": "NOT_REVIEWED",
                "content_state": "DRAFT",
                "source_state": "PARTIAL",
            }
            blocks.append(block)

            ci = 0
            for piece in chunk_block(body, btype in WHOLE_BLOCK_TYPES, btype):
                ci += 1
                chunks.append(
                    {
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
                        "chunk_policy": ("WHOLE_BLOCK" if btype in WHOLE_BLOCK_TYPES else "PARAGRAPH_GROUP") if btype != "example" else "SINGLE_EXAMPLE",
                        "overlap_prev_chars": 0 if ci == 1 or btype in WHOLE_BLOCK_TYPES else int(len(piece) * OVERLAP_RATIO),
                        "anchor": f"lessons/{path.name}#{code}",
                        "layer_tags": block["layer_tags"],
                        "review_state": "NOT_REVIEWED",
                    }
                )

    with BLOCKS_OUT.open("w", encoding="utf-8", newline="\n") as f:
        for b in blocks:
            f.write(json.dumps(b, ensure_ascii=False) + "\n")
    with CHUNKS_OUT.open("w", encoding="utf-8", newline="\n") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    print(f"blocks={len(blocks)} chunks={len(chunks)}")
    lens = sorted(c["char_count"] for c in chunks)
    print(f"chunk chars: min={lens[0]} p50={lens[len(lens)//2]} max={lens[-1]}")
    tl = sorted(c["est_tokens"] for c in chunks)
    print(f"chunk est tokens: min={tl[0]} p50={tl[len(tl)//2]} max={tl[-1]}")


if __name__ == "__main__":
    main()
