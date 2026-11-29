#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Weekly IVAD Journal Harvest — 2026-11-29
Coverage window: 2026-11-23 to 2026-11-29

Target journals searched:
  IEEE TPAMI, IEEE TII, IEEE TNNLS, IEEE TIP, IEEE TCSVT,
  Pattern Recognition, IJCV, Computers in Industry,
  Information Fusion, Knowledge-Based Systems,
  Information Sciences, Neural Networks

Network access this run:
  - arXiv.org HTML:   BLOCKED by environment proxy (consistent with prior weeks)
  - IEEE Xplore:      BLOCKED by environment proxy
  - ScienceDirect:    BLOCKED by environment proxy
  - GitHub:           ACCESSIBLE (raw.githubusercontent.com — metric verification)
  - Web search:       ACCESSIBLE (Google snippets via WebSearch tool)

Coverage note (Nov 23–29, 2026):
  arXiv IDs for the Nov 23–29 window are approximately 2611.29xxx–2611.40xxx.

  *** KEY FINDING THIS WEEK ***
  HiAD (arXiv 2508.12931) accepted to IEEE TIP (Nov 2026):
    GitHub README (cnulab/HiAD, [11.2026] News entry) confirms:
    "We have updated our paper, which has been accepted by IEEE
     Transactions on Image Processing (T-IP)."
    — IEEE TIP is a priority target journal for this harvest.
    — GitHub README has no numeric results table (only run commands).
    — Datasets: MVTec-2K, VisA-2K, MVTec-4K (high-res variants of
      standard benchmarks) and MVTec AD 2.
    — Status: ⏳ Pending for metrics.

  New arXiv preprints this week:
    ADClaw (2611.34591): submitted Nov 25; MVTec 3D-AD + Real3D-AD + MMAD.
    EVAD   (2611.29551): submitted Nov 22 (boundary); MMAD benchmark.

  No new journal-confirmed papers found in IEEE TII, TPAMI, TNNLS, TCSVT,
  Pattern Recognition, IJCV, Computers in Industry, Information Fusion,
  Knowledge-Based Systems, Information Sciences, or Neural Networks
  beyond HiAD (IEEE TIP).

Pending backlog retried this run (2026-11-29):
  - FATE (2611.08140):        No GitHub found; arXiv HTML blocked → still ⏳ Pending
  - TIRAD (2611.12023):       No GitHub found; arXiv HTML blocked → still ⏳ Pending
  - PRISM (2611.08136):       No GitHub found; arXiv HTML blocked → still ⏳ Pending
  - DART (2611.08271):        NeurIPS 2026 venue confirmed; no code yet → still ⏳ Pending
  - FoundAD (2510.01934):     No GitHub found; arXiv HTML blocked → still ⏳ Pending
  - Robust-FSAD (2510.13643): GitHub README (search/Robust-FSAD) 404; still ⏳ Pending

New entries this week:
  HiAD   → MVTec AD2 sheet + 總覽 All Papers (IEEE TIP 2026, ⏳ Pending metrics)
  ADClaw → MVTec 3D sheet + 總覽 All Papers (arXiv preprint, ⏳ Pending)
  EVAD   → 總覽 All Papers only (MMAD multi-dataset benchmark, ⏳ Pending)
"""

from pathlib import Path
import sys

sys.path.insert(0, '/usr/local/lib/python3.13/site-packages')
import openpyxl

AD_XLSX = Path(__file__).resolve().parent.parent / 'AnomalyDetection_Papers_Summary_v10_20260425.xlsx'

# ---------------------------------------------------------------------------
# Row format (15 cols):
# (資料集, 類別, 方法, 作者, 發表, 年月, 狀態,
#  I-AUROC, P-AUROC, P-AP, P-PRO, FPS, 備註(特色/based), 連結, GitHub)
# ---------------------------------------------------------------------------

# ===========================================================================
# 1. HiAD (arXiv 2508.12931, IEEE TIP 2026)
#    "Towards High-Resolution Industrial Image Anomaly Detection"
#    Authors: Ximiao Zhang, Min Xu, Xiuzhuang Zhou
#    Dataset: MVTec-2K, VisA-2K, MVTec-4K, MVTec AD 2
#    Venue: IEEE Transactions on Image Processing (T-IP), confirmed from
#           GitHub README cnulab/HiAD: "[11.2026] We have updated our paper,
#           which has been accepted by IEEE Transactions on Image Processing (T-IP)."
#    GitHub: https://github.com/cnulab/HiAD
#    GitHub README has no numeric results table (setup/inference commands only).
#    arXiv HTML: BLOCKED.
#    Status: ⏳ Pending for metrics.
#    Note: Evaluates on high-resolution variants (MVTec-2K, VisA-2K, MVTec-4K)
#          and MVTec AD 2. Protocol: standard unsupervised AD at higher resolution.
#          Not directly comparable to standard low-resolution AD results.
# ===========================================================================

HIAD_AD2 = (
    'MVTec AD 2 (also MVTec-2K / VisA-2K / MVTec-4K high-resolution variants; '
    'NOT directly comparable to standard low-res MVTec AD / VisA)',
    '效率/即時 (Efficiency / Real-time-based) / 高解析度 (High-Resolution-based) '
    '/ 記憶庫 (Memory Bank-based) / 鄰近搜尋 (Nearest Neighbor-based)',
    'HiAD (Towards High-Resolution Industrial Image Anomaly Detection)',
    'Ximiao Zhang, Min Xu, Xiuzhuang Zhou',
    'IEEE Transactions on Image Processing (T-IP) 2026 / arXiv 2508.12931',
    '2026-11',
    '⏳ Pending',
    None, None, None, None, None,
    '⏳ Pending — IEEE Transactions on Image Processing (T-IP) 2026 (venue confirmed: '
    'GitHub README cnulab/HiAD, [11.2026] News entry: "accepted by IEEE Transactions '
    'on Image Processing (T-IP)"). arXiv: 2508.12931 (first posted Aug 2025, accepted '
    'TIP Nov 2026). GitHub README has no numeric results table (setup/run commands '
    'only). arXiv HTML blocked. Method: High-resolution framework for AD at 1K–4K '
    'resolution; addresses large-image small-defect challenge. Evaluates on new '
    'MVTec-2K, VisA-2K, MVTec-4K benchmarks (upscaled) and MVTec AD 2. Reports '
    '~10% I-AUROC improvement on MVTec AD 2 vs low-res counterparts (from web '
    'snippet — NOT from accessible authoritative table, NOT ranked). NOT comparable '
    'to standard low-resolution MVTec AD / VisA results without explicit protocol note. '
    'Code: https://github.com/cnulab/HiAD (pip install hiad). '
    'Journal harvest 2026-11-29. [High-Resolution / Memory Bank / IEEE TIP 2026]',
    'https://arxiv.org/abs/2508.12931',
    'https://github.com/cnulab/HiAD',
)

HIAD_TOTAL = (
    'MVTec AD 2, MVTec-2K, VisA-2K, MVTec-4K (high-res AD; NOT standard low-res)',
    '效率/即時 (Efficiency / Real-time-based) / 高解析度 (High-Resolution-based) '
    '/ 記憶庫 (Memory Bank-based) / 鄰近搜尋 (Nearest Neighbor-based)',
    'HiAD (Towards High-Resolution Industrial Image Anomaly Detection)',
    'Ximiao Zhang, Min Xu, Xiuzhuang Zhou',
    'IEEE Transactions on Image Processing (T-IP) 2026 / arXiv 2508.12931',
    '2026-11',
    '⏳ Pending',
    None, None, None, None, None,
    '⏳ Pending — IEEE Transactions on Image Processing (T-IP) 2026 (venue confirmed: '
    'GitHub README cnulab/HiAD [11.2026] News). GitHub README has no numeric results '
    'table. arXiv HTML blocked. Method: Framework for detecting subtle defects in '
    '1K–4K resolution industrial images; proposes MVTec-2K, VisA-2K, MVTec-4K '
    'benchmarks (upscaled from standard datasets) and also evaluates on MVTec AD 2. '
    'NOT ranked. NOT comparable to standard low-res AD results. '
    'Journal harvest 2026-11-29. [High-Resolution / Memory Bank / IEEE TIP 2026]',
    'https://arxiv.org/abs/2508.12931',
    'https://github.com/cnulab/HiAD',
)

# ===========================================================================
# 2. ADClaw (arXiv 2611.34591, submitted Nov 25, 2026)
#    "ADClaw: A Programmable Visual Agent for Industrial Anomaly Detection
#     and Understanding"
#    Authors: Xinyi Wu et al. (10 authors)
#    Dataset: MVTec 3D-AD, Real3D-AD (3D detection), MMAD (understanding)
#    Venue: arXiv preprint (not confirmed); submitted 2026-11-25
#    GitHub: not found
#    Status: ⏳ Pending (no GitHub; arXiv HTML blocked; metrics not from
#            accessible authoritative table)
#    Note: Uses Qwen3.5-9B backbone (frozen). Agentic, training-free.
#          3D benchmarks: MVTec 3D-AD + Real3D-AD (Table 2 in paper).
#          2D + understanding: MMAD benchmark.
#          Protocol: training-free agentic framework — NON-STANDARD.
# ===========================================================================

ADCLAW_3D = (
    'MVTec 3D-AD, Real3D-AD (training-free agentic; NON-STANDARD protocol)',
    'VLM/MLLM-based (VLM / Multimodal LLM-based) / 訓練免費 (Training-Free) '
    '/ 程式化視覺代理 (Programmable Visual Agent) / 多模態 (Multimodal 3D)',
    'ADClaw (A Programmable Visual Agent for Industrial Anomaly Detection and Understanding)',
    'Xinyi Wu et al. (10 authors)',
    'arXiv 2611.34591 (2026-11)',
    '2026-11',
    '⏳ Pending',
    None, None, None, None, None,
    '⏳ Pending — arXiv 2611.34591 (submitted 2026-11-25). No GitHub found. '
    'arXiv HTML blocked. Method: Programmable visual agent using Qwen3.5-9B '
    '(all params frozen); tests anomaly hypotheses via executable code without '
    'task-specific fine-tuning. 3D benchmarks: MVTec 3D-AD and Real3D-AD (Table 2). '
    '2D + understanding: MMAD benchmark. Protocol: training-free agentic — '
    'NON-STANDARD, NOT comparable to standard supervised 3D AD. NOT ranked. '
    'Journal harvest 2026-11-29. [VLM / Programmable Agent / Training-Free / '
    'Multimodal 3D / arXiv 2026-11]',
    'https://arxiv.org/abs/2611.34591',
    None,
)

ADCLAW_TOTAL = (
    'MVTec 3D-AD, Real3D-AD, MMAD (training-free agentic; NON-STANDARD)',
    'VLM/MLLM-based (VLM / Multimodal LLM-based) / 訓練免費 (Training-Free) '
    '/ 程式化視覺代理 (Programmable Visual Agent)',
    'ADClaw (A Programmable Visual Agent for Industrial Anomaly Detection and Understanding)',
    'Xinyi Wu et al. (10 authors)',
    'arXiv 2611.34591 (2026-11)',
    '2026-11',
    '⏳ Pending',
    None, None, None, None, None,
    '⏳ Pending — arXiv 2611.34591 (submitted 2026-11-25). No GitHub found. '
    'arXiv HTML blocked. Method: Training-free programmable visual agent (Qwen3.5-9B '
    'backbone) that runs executable code to test anomaly hypotheses. Evaluates on '
    'MVTec 3D-AD, Real3D-AD (3D), and MMAD (multi-dataset understanding benchmark). '
    'Protocol: training-free agentic — NON-STANDARD. NOT ranked. '
    'Journal harvest 2026-11-29. [VLM / Programmable Agent / Training-Free / '
    'arXiv 2026-11]',
    'https://arxiv.org/abs/2611.34591',
    None,
)

# ===========================================================================
# 3. EVAD (arXiv 2611.29551, submitted Nov 22, 2026)
#    "Inspect Before You Decide: Evidence-Guided Visual Search for Industrial
#     Anomaly Detection"
#    Authors: Peng Chen, Chao Huang, Yangyang Liu, Maodong Wu, Jinyi Xu,
#             Mingbo Yang, Yunkang Cao, Fangjun Huang
#    Dataset: MMAD benchmark (draws from MVTec-AD, VisA, MVTec-LOCO, GoodsAD)
#    Venue: arXiv preprint (not confirmed); submitted 2026-11-22
#    GitHub: not found
#    Status: ⏳ Pending
#    Note: Training-free MLLM framework (EVAD) for active visual evidence search.
#          Reports anomaly discrimination on MVTec-AD (86.9→91.0) and VisA
#          (82.4→80.8) — from search snippet of MMAD benchmark, NOT from
#          standard per-dataset protocol. NOT ranked on standard datasets.
# ===========================================================================

EVAD_TOTAL = (
    'MMAD (multi-dataset benchmark: MVTec-AD / VisA / MVTec-LOCO / GoodsAD; '
    'training-free; NON-STANDARD protocol)',
    'VLM/MLLM-based (VLM / Multimodal LLM-based) / 訓練免費 (Training-Free) '
    '/ 主動視覺搜尋 (Active Visual Evidence Search)',
    'EVAD (Inspect Before You Decide: Evidence-Guided Visual Search for '
    'Industrial Anomaly Detection)',
    'Peng Chen, Chao Huang, Yangyang Liu, Maodong Wu, Jinyi Xu, Mingbo Yang, '
    'Yunkang Cao, Fangjun Huang',
    'arXiv 2611.29551 (2026-11)',
    '2026-11',
    '⏳ Pending',
    None, None, None, None, None,
    '⏳ Pending — arXiv 2611.29551 (submitted 2026-11-22). No GitHub found. '
    'arXiv HTML blocked. Method: EVAD is a training-free framework that enables '
    'MLLMs to actively seek and examine diagnostically informative visual evidence '
    'before deciding. Evaluated on MMAD benchmark (draws from MVTec-AD, VisA, '
    'MVTec-LOCO, GoodsAD). Reports MMAD anomaly discrimination: MVTec-AD 91.0 '
    '(+4.1 from 86.9 baseline) and VisA 80.8 (−1.6 from 82.4) — from web search '
    'snippet, NOT from an accessible authoritative table, NOT ranked on standard '
    'per-dataset protocol. Protocol: training-free MLLM / MMAD benchmark — '
    'NON-STANDARD. NOT comparable to standard unsupervised AD results. '
    'Journal harvest 2026-11-29. [VLM / Training-Free / Active Visual Search / '
    'arXiv 2026-11]',
    'https://arxiv.org/abs/2611.29551',
    None,
)


# ---------------------------------------------------------------------------
# Update helpers
# ---------------------------------------------------------------------------

def find_row_by_link(ws, link):
    """Find row index (1-based) by arXiv/DOI link in col 14."""
    link_lower = link.lower()
    for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
        if len(row) > 13 and row[13] and str(row[13]).lower() == link_lower:
            return i
    return None


def sheet_has_link(ws, link):
    return find_row_by_link(ws, link) is not None


def safe_append(ws, row_tuple):
    link = row_tuple[13] or ''
    method = str(row_tuple[2])
    if link:
        for row in ws.iter_rows(values_only=True):
            if len(row) > 13 and row[13] and str(row[13]).lower() == link.lower():
                if str(row[0]).lower() == str(row_tuple[0]).lower():
                    print(f'  SKIP (dupe): {method[:55]} → {ws.title}')
                    return False
    ws.append(row_tuple)
    print(f'  ADD: {method[:55]} → {ws.title}')
    return True


def main():
    wb = openpyxl.load_workbook(str(AD_XLSX))

    ws_all  = None
    ws_ad2  = wb['MVTec AD2']
    ws_3d   = wb['MVTec 3D']

    for name in wb.sheetnames:
        if 'All' in name or '總' in name:
            ws_all = wb[name]
            break
    if ws_all is None:
        ws_all = wb.active

    added = 0

    # -----------------------------------------------------------------------
    # 1. HiAD → MVTec AD2 sheet + 總覽 All Papers
    #    IEEE TIP 2026 (target journal) — venue confirmed from GitHub README
    # -----------------------------------------------------------------------
    print('=== Adding HiAD (IEEE TIP 2026) to MVTec AD2 sheet ===')
    added += safe_append(ws_ad2, HIAD_AD2)

    print('=== Adding HiAD to 總覽 All Papers ===')
    added += safe_append(ws_all, HIAD_TOTAL)

    # -----------------------------------------------------------------------
    # 2. ADClaw → MVTec 3D sheet + 總覽 All Papers
    # -----------------------------------------------------------------------
    print('=== Adding ADClaw (arXiv 2611.34591) to MVTec 3D sheet ===')
    added += safe_append(ws_3d, ADCLAW_3D)

    print('=== Adding ADClaw to 總覽 All Papers ===')
    added += safe_append(ws_all, ADCLAW_TOTAL)

    # -----------------------------------------------------------------------
    # 3. EVAD → 總覽 All Papers only (MMAD multi-dataset benchmark)
    # -----------------------------------------------------------------------
    print('=== Adding EVAD (arXiv 2611.29551) to 總覽 All Papers ===')
    added += safe_append(ws_all, EVAD_TOTAL)

    wb.save(str(AD_XLSX))
    print(f'\n✅ Saved: {AD_XLSX}')
    print(f'New entries added: {added} sheet rows')
    print()
    print('=== SUMMARY — Journal Harvest 2026-11-29 ===')
    print()
    print('=== NEW ENTRIES ===')
    print()
    print('  HiAD (arXiv 2508.12931, IEEE TIP 2026) *** TARGET JOURNAL ***')
    print('    → MVTec AD2 sheet:     ⏳ Pending (GitHub README no metrics table)')
    print('    → 總覽 All Papers:      ⏳ Pending')
    print('    Venue: IEEE Transactions on Image Processing (T-IP) 2026')
    print('    Confirmed: GitHub README cnulab/HiAD [11.2026] News entry')
    print()
    print('  ADClaw (arXiv 2611.34591, submitted 2026-11-25):')
    print('    → MVTec 3D sheet:       ⏳ Pending (no GitHub; arXiv HTML blocked)')
    print('    → 總覽 All Papers:      ⏳ Pending')
    print()
    print('  EVAD (arXiv 2611.29551, submitted 2026-11-22):')
    print('    → 總覽 All Papers:      ⏳ Pending (no GitHub; arXiv HTML blocked)')
    print()
    print('=== PENDING BACKLOG (no new verification sources found) ===')
    print('  FATE (2611.08140):        ⏳ Pending — no GitHub; arXiv HTML blocked')
    print('  TIRAD (2611.12023):       ⏳ Pending — no GitHub; arXiv HTML blocked')
    print('  PRISM (2611.08136):       ⏳ Pending — no GitHub; arXiv HTML blocked')
    print('  DART (2611.08271):        ⏳ Pending — NeurIPS 2026 venue confirmed; '
          'no code yet')
    print('  FoundAD (2510.01934):     ⏳ Pending — no GitHub found; arXiv HTML blocked')
    print('  Robust-FSAD (2510.13643): ⏳ Pending — GitHub 404; arXiv HTML blocked')


if __name__ == '__main__':
    main()
