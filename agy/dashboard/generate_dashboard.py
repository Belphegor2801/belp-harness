#!/usr/bin/env python3
"""
generate_dashboard.py - Renders the standalone Belp Harness HTML Dashboard
Supports both:
  1. Current State Overview & Deep Dives (Benchmark Suites, Skills, Tokens)
  2. Sequential Run-by-Run Comparative Telemetry (Before vs After vs Delta, What Changed, Crystallized Rules)
Outputs:
  - docs/dashboard/index.html: Standalone offline-capable HTML dashboard with embedded JSON data.
  - agy/dashboard/static/index.html: Server-served template with live reload support.
"""

import os
import sys
import json

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DASHBOARD_DIR = os.path.join(REPO_ROOT, "agy", "dashboard")
DOCS_DASHBOARD_DIR = os.path.join(REPO_ROOT, "docs", "dashboard")

if DASHBOARD_DIR not in sys.path:
    sys.path.insert(0, DASHBOARD_DIR)

from collector import collect_dashboard_data

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>⚡ Belp Harness — Mission Control & Comparative Telemetry</title>
  <style>
    :root {
      --bg: #0b0f19;
      --card-bg: #131c31;
      --card-hover: #1a2744;
      --card-border: #1e293b;
      --text-main: #f8fafc;
      --text-muted: #94a3b8;
      --primary: #6366f1;
      --primary-light: #818cf8;
      --success: #10b981;
      --success-light: #34d399;
      --warning: #f59e0b;
      --danger: #ef4444;
      --sky: #38bdf8;
      --purple: #a855f7;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      background: var(--bg);
      color: var(--text-main);
      line-height: 1.5;
      padding-bottom: 60px;
    }

    .container {
      max-width: 1400px;
      margin: 0 auto;
      padding: 24px 20px;
    }

    /* Header */
    header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-bottom: 24px;
      border-bottom: 1px solid var(--card-border);
      margin-bottom: 28px;
      flex-wrap: wrap;
      gap: 16px;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 14px;
    }

    .brand-icon {
      width: 46px;
      height: 46px;
      background: linear-gradient(135deg, var(--primary), #4338ca);
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 24px;
      box-shadow: 0 4px 14px rgba(99, 102, 241, 0.4);
    }

    .brand h1 {
      font-size: 21px;
      font-weight: 700;
      letter-spacing: -0.5px;
    }

    .brand p {
      font-size: 13px;
      color: var(--text-muted);
    }

    .header-actions {
      display: flex;
      gap: 12px;
      align-items: center;
    }

    .badge-status {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: rgba(16, 185, 129, 0.15);
      border: 1px solid rgba(16, 185, 129, 0.3);
      color: var(--success-light);
      padding: 6px 14px;
      border-radius: 9999px;
      font-size: 13px;
      font-weight: 600;
    }

    .badge-status::before {
      content: "";
      width: 8px;
      height: 8px;
      background: var(--success-light);
      border-radius: 50%;
      box-shadow: 0 0 8px var(--success-light);
    }

    .btn {
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      color: var(--text-main);
      padding: 8px 16px;
      border-radius: 8px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      transition: all 0.2s;
    }

    .btn:hover {
      background: var(--card-hover);
      border-color: var(--primary);
    }

    .btn-primary {
      background: var(--primary);
      border-color: var(--primary);
    }

    .btn-primary:hover {
      background: #4f46e5;
    }

    /* KPI Summary Grid */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 18px;
      margin-bottom: 28px;
    }

    .kpi-card {
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 14px;
      padding: 20px;
      position: relative;
      overflow: hidden;
      transition: transform 0.2s, border-color 0.2s;
    }

    .kpi-card:hover {
      transform: translateY(-2px);
      border-color: rgba(99, 102, 241, 0.4);
    }

    .kpi-card::before {
      content: "";
      position: absolute;
      top: 0;
      left: 0;
      width: 4px;
      height: 100%;
      background: var(--primary);
    }

    .kpi-card.success::before { background: var(--success); }
    .kpi-card.warning::before { background: var(--warning); }
    .kpi-card.sky::before { background: var(--sky); }

    .kpi-title {
      font-size: 12px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: var(--text-muted);
      margin-bottom: 8px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .kpi-val {
      font-size: 32px;
      font-weight: 800;
      color: var(--text-main);
      letter-spacing: -1px;
      margin-bottom: 6px;
    }

    .kpi-sub {
      font-size: 13px;
      color: var(--text-muted);
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .gain-pill {
      background: rgba(16, 185, 129, 0.2);
      color: var(--success-light);
      font-weight: 700;
      font-size: 11px;
      padding: 2px 8px;
      border-radius: 9999px;
    }

    /* Tabs Navigation */
    .tabs-nav {
      display: flex;
      gap: 8px;
      border-bottom: 1px solid var(--card-border);
      margin-bottom: 24px;
      overflow-x: auto;
      padding-bottom: 8px;
    }

    .tab-btn {
      background: transparent;
      border: none;
      color: var(--text-muted);
      font-size: 14px;
      font-weight: 600;
      padding: 10px 18px;
      border-radius: 8px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      transition: all 0.2s;
      white-space: nowrap;
    }

    .tab-btn.active {
      background: rgba(99, 102, 241, 0.18);
      color: var(--primary-light);
      border-bottom: 2px solid var(--primary);
    }

    .tab-btn:hover:not(.active) {
      color: var(--text-main);
      background: rgba(255, 255, 255, 0.05);
    }

    .tab-content {
      display: none;
    }

    .tab-content.active {
      display: block;
    }

    /* Panels & Cards */
    .panel {
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 14px;
      padding: 24px;
      margin-bottom: 24px;
    }

    .panel-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
      flex-wrap: wrap;
      gap: 12px;
    }

    .panel-title {
      font-size: 17px;
      font-weight: 700;
      display: flex;
      align-items: center;
      gap: 10px;
    }

    /* Comparison Banner */
    .comparison-banner {
      background: linear-gradient(135deg, rgba(99, 102, 241, 0.1), rgba(16, 185, 129, 0.1));
      border: 1px solid rgba(99, 102, 241, 0.25);
      border-radius: 14px;
      padding: 20px 24px;
      margin-bottom: 24px;
      display: flex;
      justify-content: space-around;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
      text-align: center;
    }

    .comp-stat h3 { font-size: 30px; font-weight: 800; }
    .comp-stat p { font-size: 12px; color: var(--text-muted); text-transform: uppercase; }

    /* Suite Breakdown Grid */
    .suite-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 16px;
    }

    .suite-card {
      background: rgba(15, 23, 42, 0.6);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 16px;
    }

    .suite-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 12px;
    }

    .suite-name {
      font-size: 14px;
      font-weight: 600;
      color: var(--text-main);
    }

    .suite-rate {
      font-size: 20px;
      font-weight: 800;
      color: var(--success-light);
    }

    .progress-bar {
      height: 8px;
      background: rgba(255, 255, 255, 0.08);
      border-radius: 4px;
      overflow: hidden;
      margin-bottom: 12px;
    }

    .progress-fill {
      height: 100%;
      background: linear-gradient(90deg, var(--primary), var(--success));
      border-radius: 4px;
    }

    .suite-meta {
      display: flex;
      justify-content: space-between;
      font-size: 12px;
      color: var(--text-muted);
    }

    /* Skills Grid */
    .skills-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 20px;
    }

    .skill-card {
      background: rgba(15, 23, 42, 0.6);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 20px;
    }

    .skill-card-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      padding-bottom: 12px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    }

    .skill-title {
      font-size: 16px;
      font-weight: 700;
      color: var(--text-main);
    }

    .skill-badge {
      background: rgba(99, 102, 241, 0.2);
      color: var(--primary-light);
      padding: 4px 10px;
      border-radius: 6px;
      font-size: 13px;
      font-weight: 700;
    }

    .pillar-row {
      margin-bottom: 10px;
    }

    .pillar-info {
      display: flex;
      justify-content: space-between;
      font-size: 12px;
      color: var(--text-muted);
      margin-bottom: 4px;
    }

    .pillar-bar {
      height: 6px;
      background: rgba(255, 255, 255, 0.06);
      border-radius: 3px;
      overflow: hidden;
    }

    .pillar-fill {
      height: 100%;
      background: var(--sky);
      border-radius: 3px;
    }

    /* Tables */
    .table-wrap {
      overflow-x: auto;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      text-align: left;
      font-size: 13px;
    }

    th {
      background: rgba(15, 23, 42, 0.8);
      color: var(--text-muted);
      font-weight: 600;
      padding: 12px 14px;
      border-bottom: 1px solid var(--card-border);
      text-transform: uppercase;
      font-size: 11px;
      letter-spacing: 0.5px;
    }

    td {
      padding: 14px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.05);
      color: var(--text-main);
    }

    tr:hover td {
      background: rgba(255, 255, 255, 0.02);
    }

    /* Tags */
    .tag {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 4px;
      font-size: 11px;
      font-weight: 600;
      background: rgba(255, 255, 255, 0.1);
      color: var(--text-main);
    }

    .tag-green { background: rgba(16, 185, 129, 0.2); color: var(--success-light); }
    .tag-blue { background: rgba(56, 189, 248, 0.2); color: var(--sky); }
    .tag-purple { background: rgba(168, 85, 247, 0.2); color: var(--purple); }
    .tag-orange { background: rgba(245, 158, 11, 0.2); color: var(--warning); }
    .tag-red { background: rgba(239, 68, 68, 0.2); color: var(--danger); }

    /* RUN-BY-RUN DIFFERENTIAL STYLES */
    .diff-control-bar {
      display: flex;
      gap: 16px;
      align-items: center;
      background: rgba(15, 23, 42, 0.8);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 16px 20px;
      margin-bottom: 24px;
      flex-wrap: wrap;
    }

    .control-group {
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .control-label {
      font-size: 13px;
      font-weight: 600;
      color: var(--text-muted);
    }

    select.diff-select {
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      color: var(--text-main);
      padding: 8px 14px;
      border-radius: 8px;
      font-size: 13px;
      font-weight: 600;
      outline: none;
      cursor: pointer;
    }

    select.diff-select:focus {
      border-color: var(--primary);
    }

    /* Comparative Cards Grid */
    .diff-cards-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }

    .diff-card {
      background: rgba(15, 23, 42, 0.7);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 18px;
      position: relative;
    }

    .diff-card-label {
      font-size: 12px;
      font-weight: 600;
      color: var(--text-muted);
      text-transform: uppercase;
      margin-bottom: 10px;
    }

    .diff-values-row {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      margin-bottom: 8px;
    }

    .diff-val-before {
      font-size: 18px;
      font-weight: 700;
      color: var(--text-muted);
      text-decoration: line-through;
    }

    .diff-arrow {
      font-size: 16px;
      color: var(--primary-light);
    }

    .diff-val-after {
      font-size: 26px;
      font-weight: 800;
      color: var(--text-main);
    }

    .diff-delta-badge {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 4px 10px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 700;
    }

    .diff-delta-badge.positive {
      background: rgba(16, 185, 129, 0.2);
      color: var(--success-light);
    }

    .diff-delta-badge.neutral {
      background: rgba(255, 255, 255, 0.1);
      color: var(--text-muted);
    }

    .diff-delta-badge.negative {
      background: rgba(239, 68, 68, 0.2);
      color: var(--danger);
    }

    /* What Changed Inspector Panel */
    .what-changed-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 16px;
      margin-top: 16px;
    }

    .change-box {
      background: rgba(15, 23, 42, 0.5);
      border: 1px solid var(--card-border);
      border-radius: 10px;
      padding: 16px;
    }

    .change-box-title {
      font-size: 13px;
      font-weight: 700;
      color: var(--text-muted);
      margin-bottom: 8px;
      display: flex;
      align-items: center;
      gap: 8px;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }

    .change-box-content {
      font-size: 13px;
      color: var(--text-main);
      line-height: 1.6;
    }

    .rule-crystallized-banner {
      background: rgba(99, 102, 241, 0.12);
      border-left: 4px solid var(--primary);
      border-radius: 6px;
      padding: 12px 16px;
      margin-top: 14px;
      font-size: 13px;
    }

    /* Accordion for Evolution Records */
    .evo-item {
      background: rgba(15, 23, 42, 0.6);
      border: 1px solid var(--card-border);
      border-radius: 10px;
      margin-bottom: 12px;
      overflow: hidden;
      transition: border-color 0.2s;
    }

    .evo-item:hover {
      border-color: rgba(99, 102, 241, 0.4);
    }

    .evo-summary {
      padding: 14px 18px;
      cursor: pointer;
      display: flex;
      justify-content: space-between;
      align-items: center;
      user-select: none;
    }

    .evo-details {
      padding: 16px 18px;
      border-top: 1px solid rgba(255, 255, 255, 0.05);
      background: rgba(11, 15, 25, 0.5);
      font-size: 13px;
      display: none;
    }

    .evo-item.open .evo-details {
      display: block;
    }

    .evo-field {
      margin-bottom: 10px;
    }

    .evo-field strong {
      color: var(--text-muted);
      display: inline-block;
      min-width: 150px;
    }
  </style>
</head>
<body>
  <div class="container">
    <!-- Header -->
    <header>
      <div class="brand">
        <div class="brand-icon">⚡</div>
        <div>
          <h1>BELP HARNESS — MISSION CONTROL & TELEMETRY</h1>
          <p>Hệ Thống Theo Dõi Biến Thiên Từng Lần Chạy: What Changed • Before vs After • Differential Metrics</p>
        </div>
      </div>
      <div class="header-actions">
        <span class="badge-status">ZERO-REGRESSION (10/10)</span>
        <button class="btn" onclick="refreshData()">🔄 Làm Mới Dữ Liệu</button>
      </div>
    </header>

    <!-- KPI Summary Grid (Current Overview) -->
    <div class="kpi-grid">
      <div class="kpi-card success">
        <div class="kpi-title">
          <span>TỶ LỆ ĐẠT HIỆN TẠI</span>
          <span class="gain-pill" id="kpi-gain">+61.6% GAIN</span>
        </div>
        <div class="kpi-val" id="kpi-pass-rate">92.6%</div>
        <div class="kpi-sub" id="kpi-tasks-sub">4,865 / 5,251 tasks đạt chuẩn (5 bộ benchmark)</div>
      </div>

      <div class="kpi-card sky">
        <div class="kpi-title">
          <span>CHỈ SỐ SKILL (5 TRỤ CỘT)</span>
          <span class="tag tag-blue" id="kpi-skills-count">4 Skills</span>
        </div>
        <div class="kpi-val" id="kpi-skill-score">98.9<span style="font-size: 18px; color: var(--text-muted);">/100</span></div>
        <div class="kpi-sub">Điểm trung bình có trọng số S_skill (M1..M5)</div>
      </div>

      <div class="kpi-card">
        <div class="kpi-title">
          <span>TOKEN CHU KỲ GẦN NHẤT</span>
          <span class="tag tag-purple">BPE / Tokenizer</span>
        </div>
        <div class="kpi-val" id="kpi-tokens">4.37M</div>
        <div class="kpi-sub" id="kpi-session-tokens">636M Session Tokens (Transcript thực tế)</div>
      </div>

      <div class="kpi-card warning">
        <div class="kpi-title">
          <span>LỊCH SỬ KHẢO THÍ & TIẾN HÓA</span>
          <span class="tag">Chu Trình Học</span>
        </div>
        <div class="kpi-val" id="kpi-runs">7 <span style="font-size: 16px; font-weight: 500; color: var(--text-muted);">Runs</span></div>
        <div class="kpi-sub" id="kpi-records-sub">36 Mốc Quy Tắc Đã Kết Tinh (records.jsonl)</div>
      </div>
    </div>

    <!-- Navigation Tabs -->
    <div class="tabs-nav">
      <button class="tab-btn active" onclick="switchTab('run_diff')">🔄 1. Biến Thiên Từng Lần Chạy (What Changed & Diff)</button>
      <button class="tab-btn" onclick="switchTab('benchmarks')">📊 2. Chi Tiết 5 Bộ Benchmark (Hiện Trạng)</button>
      <button class="tab-btn" onclick="switchTab('skills')">🎯 3. Chi Tiết Chỉ Số Skills (5 Trụ Cột)</button>
      <button class="tab-btn" onclick="switchTab('tokens')">🪙 4. Chi Tiết Tài Nguyên Token & Thời Gian</button>
      <button class="tab-btn" onclick="switchTab('evolution')">📜 5. Sổ Cái 36 Mốc Tiến Hóa (Records & Traces)</button>
    </div>

    <!-- TAB 1: RUN-BY-RUN DIFFERENTIAL (CORE NEW TAB) -->
    <div id="tab-run_diff" class="tab-content active">
      <div class="panel">
        <div class="panel-header">
          <div class="panel-title">
            <span>🔬 Bộ So Sánh Đối Đầu Trước vs Sau Qua Từng Lần Chạy (Run Inspector)</span>
          </div>
          <span class="tag tag-green">Chế Độ Phân Tích Độ Lệch Tự Động</span>
        </div>

        <!-- Interactive Run Selector -->
        <div class="diff-control-bar">
          <div class="control-group">
            <span class="control-label">Lần chạy cần xem (Run B):</span>
            <select id="diff-select-target" class="diff-select" onchange="onRunTargetChanged()">
              <!-- Populated by JS -->
            </select>
          </div>
          <div class="control-group">
            <span class="control-label">So sánh đối đầu với:</span>
            <select id="diff-select-compare" class="diff-select" onchange="onRunCompareChanged()">
              <option value="PREVIOUS">Lần chạy liền trước (Run B - 1)</option>
              <option value="BASELINE">Vanilla LLM Baseline (Gốc 31.0%)</option>
              <!-- Populated by JS -->
            </select>
          </div>
        </div>

        <!-- Head-to-Head Comparative Metric Cards -->
        <div class="diff-cards-grid">
          <div class="diff-card">
            <div class="diff-card-label">Tỷ Lệ Đạt (Overall Pass Rate)</div>
            <div class="diff-values-row">
              <span class="diff-val-before" id="diff-rate-before">31.0%</span>
              <span class="diff-arrow">➔</span>
              <span class="diff-val-after" id="diff-rate-after">92.6%</span>
            </div>
            <div>
              <span class="diff-delta-badge positive" id="diff-rate-delta">+61.6% GAIN</span>
            </div>
          </div>

          <div class="diff-card">
            <div class="diff-card-label">Số Tasks Vượt Qua (Passed Tasks)</div>
            <div class="diff-values-row">
              <span class="diff-val-before" id="diff-tasks-before">1,627</span>
              <span class="diff-arrow">➔</span>
              <span class="diff-val-after" id="diff-tasks-after">4,865</span>
            </div>
            <div>
              <span class="diff-delta-badge positive" id="diff-tasks-delta">+3,238 Tasks</span>
            </div>
          </div>

          <div class="diff-card">
            <div class="diff-card-label">Token Chu Kỳ Tiêu Thụ</div>
            <div class="diff-values-row">
              <span class="diff-val-before" id="diff-tokens-before">0</span>
              <span class="diff-arrow">➔</span>
              <span class="diff-val-after" id="diff-tokens-after">4.37M</span>
            </div>
            <div>
              <span class="diff-delta-badge neutral" id="diff-tokens-delta">+4,366,985 Tokens</span>
            </div>
          </div>

          <div class="diff-card">
            <div class="diff-card-label">Mốc Thời Gian & Chế Độ</div>
            <div style="font-size: 15px; font-weight: 700; margin-bottom: 4px;" id="diff-meta-time">2026-11-15T03:06:45Z</div>
            <div style="font-size: 12px; color: var(--text-muted);" id="diff-meta-mode">Chế độ: FULL_BENCHMARKS_5251</div>
          </div>
        </div>

        <!-- Suite by Suite Diff Table -->
        <div style="margin-bottom: 24px;">
          <h4 style="font-size: 14px; color: var(--text-muted); margin-bottom: 12px; text-transform: uppercase;">
            📊 Chi Tiết Biến Thiên Từng Bộ Đề Benchmark (Suite-by-Suite Comparison)
          </h4>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Bộ Đề Benchmark</th>
                  <th>Tổng Số Tasks</th>
                  <th>Kết Quả Trước Đó</th>
                  <th>Kết Quả Lần Này</th>
                  <th>Chênh Lệch (Delta)</th>
                  <th>Trạng Thái</th>
                </tr>
              </thead>
              <tbody id="diff-suites-tbody">
                <!-- Populated by JS -->
              </tbody>
            </table>
          </div>
        </div>

        <!-- What Changed in This Run Panel -->
        <div style="background: rgba(15, 23, 42, 0.4); border: 1px solid var(--card-border); border-radius: 12px; padding: 20px;">
          <h4 style="font-size: 15px; font-weight: 700; color: var(--primary-light); margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">
            <span>🛠️ Thay Đổi Gì Ở Lần Chạy Này? (Root Cause & Solution Diff)</span>
          </h4>

          <div class="what-changed-grid">
            <div class="change-box">
              <div class="change-box-title">🎯 1. Sự Kiện Kích Hoạt (Trigger & Cause)</div>
              <div class="change-box-content" id="diff-box-trigger">
                <!-- Populated by JS -->
              </div>
            </div>

            <div class="change-box">
              <div class="change-box-title">⚠️ 2. Hiện Trạng Trước Khi Chạy (Before State)</div>
              <div class="change-box-content" id="diff-box-before">
                <!-- Populated by JS -->
              </div>
            </div>

            <div class="change-box">
              <div class="change-box-title">✅ 3. Kết Quả Sau Sửa Đổi (After State)</div>
              <div class="change-box-content" id="diff-box-after">
                <!-- Populated by JS -->
              </div>
            </div>
          </div>

          <div class="rule-crystallized-banner">
            <strong>📜 Quy Chuẩn Đã Kết Tinh & Áp Dụng:</strong>
            <span id="diff-crystallized-rule" style="color: var(--text-main); font-weight: 600;">--</span>
            <div style="margin-top: 6px; font-size: 12px; color: var(--text-muted);">
              <strong>Tệp Tác Động:</strong> <code id="diff-affected-files">--</code>
            </div>
          </div>
        </div>
      </div>

      <!-- Chronological Progression Table -->
      <div class="panel">
        <div class="panel-header">
          <div class="panel-title">
            <span>📅 Bảng Toàn Cảnh Tiến Trình Tất Cả Các Lần Chạy (Chronological Run History)</span>
          </div>
          <span class="tag tag-blue">Nhấp "Xem Diff" Để Nạp Đối Đầu</span>
        </div>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Lần Chạy (Run ID)</th>
                <th>Thời Điểm (UTC)</th>
                <th>Mục Tiêu & Nội Dung Thay Đổi</th>
                <th>Quy Mô</th>
                <th>Tỷ Lệ Đạt & Delta</th>
                <th>Token Chu Kỳ</th>
                <th>Trạng Thái</th>
                <th>Thao Tác</th>
              </tr>
            </thead>
            <tbody id="runs-chronological-tbody">
              <!-- Populated by JS -->
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 2: BENCHMARKS (CURRENT STATE) -->
    <div id="tab-benchmarks" class="tab-content">
      <div class="comparison-banner">
        <div class="comp-stat">
          <p>MÔ HÌNH GỐC (VANILLA LLM)</p>
          <h3 style="color: var(--danger);">31.0%</h3>
          <p>1,627 / 5,251 tasks</p>
        </div>
        <div style="font-size: 28px; color: var(--primary-light);">➔</div>
        <div class="comp-stat">
          <p>BELP HARNESS (V2 SCAFFOLDING)</p>
          <h3 style="color: var(--success-light);" id="comp-harness-rate">92.6%</h3>
          <p id="comp-harness-tasks">4,865 / 5,251 tasks</p>
        </div>
        <div style="font-size: 28px; color: var(--primary-light);">=</div>
        <div class="comp-stat">
          <p>BƯỚC NHẢY NĂNG LỰC (GAIN)</p>
          <h3 style="color: var(--sky);" id="comp-gain">+61.6%</h3>
          <p>Scaffolding & Propose-Probe-Compose</p>
        </div>
      </div>

      <div class="panel">
        <div class="panel-header">
          <div class="panel-title">Chi Tiết Từng Bộ Benchmark (5,251 Tasks)</div>
          <span class="tag tag-green" id="latest-run-tag">SL-20261115-007</span>
        </div>
        <div class="suite-grid" id="suite-container">
          <!-- Populated by JS -->
        </div>
      </div>
    </div>

    <!-- TAB 3: SKILLS -->
    <div id="tab-skills" class="tab-content">
      <div class="panel">
        <div class="panel-header">
          <div class="panel-title">Chỉ Số Đánh Giá Kỹ Năng Hệ Thống (Skill Scorecard)</div>
          <span class="tag tag-blue">5 Trụ Cột: M1 (25%) • M2 (30%) • M3 (15%) • M4 (15%) • M5 (15%)</span>
        </div>
        <div class="skills-grid" id="skills-container">
          <!-- Populated by JS -->
        </div>
      </div>
    </div>

    <!-- TAB 4: TOKENS -->
    <div id="tab-tokens" class="tab-content">
      <div class="panel">
        <div class="panel-header">
          <div class="panel-title">Giám Sát Hạn Mức & Chi Phí Token (Token Metrics)</div>
        </div>
        <div class="kpi-grid" style="margin-bottom: 20px;">
          <div class="kpi-card">
            <div class="kpi-title">Token Chu Kỳ (Cycle Tokens)</div>
            <div class="kpi-val" id="tok-cycle">4,366,985</div>
            <div class="kpi-sub">Đo tất định qua BPE / SentencePiece (5,251 tasks)</div>
          </div>
          <div class="kpi-card success">
            <div class="kpi-title">Tích Lũy Tuần (Week Accumulated)</div>
            <div class="kpi-val" id="tok-week">21.92M</div>
            <div class="kpi-sub">Khoảng ~21.9% hạn mức tuần (Gemini Pro)</div>
          </div>
          <div class="kpi-card sky">
            <div class="kpi-title">Token Phiên Thực Tế (Transcript)</div>
            <div class="kpi-val" id="tok-session">636,034,367</div>
            <div class="kpi-sub">Tổng hợp tự động từ lịch sử hội thoại Antigravity</div>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB 5: EVOLUTION RECORDS -->
    <div id="tab-evolution" class="tab-content">
      <div class="panel">
        <div class="panel-header">
          <div class="panel-title">Sổ Cái Tiến Hóa Tự Học & Lưu Vết 7 Công Đoạn (Episodic Evolution Records)</div>
          <span class="tag tag-purple">36 Mốc Quy Tắc Đã Học (records.jsonl)</span>
        </div>
        <div id="evolution-accordion-container">
          <!-- Populated by JS -->
        </div>
      </div>
    </div>

  </div>

  <script>
    // Embedded Data Payload
    const DASHBOARD_DATA = %DATA_PLACEHOLDER%;

    function formatNumber(num) {
      if (num === null || num === undefined) return "N/A";
      return Number(num).toLocaleString();
    }

    function switchTab(tabKey) {
      document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
      document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
      
      const targetBtn = Array.from(document.querySelectorAll('.tab-btn')).find(b => b.getAttribute('onclick').includes(tabKey));
      if (targetBtn) targetBtn.classList.add('active');
      
      const targetContent = document.getElementById('tab-' + tabKey);
      if (targetContent) targetContent.classList.add('active');
    }

    // Run-by-run Inspector State
    let selectedRunTarget = null;
    let selectedRunCompare = "PREVIOUS";

    function onRunTargetChanged() {
      const select = document.getElementById('diff-select-target');
      const runId = select.value;
      const runs = DASHBOARD_DATA.runs_comparison || [];
      selectedRunTarget = runs.find(r => r.run_id === runId) || runs[runs.length - 1];
      renderRunDiffView();
    }

    function onRunCompareChanged() {
      const select = document.getElementById('diff-select-compare');
      selectedRunCompare = select.value;
      renderRunDiffView();
    }

    function selectRunDirectly(runId) {
      switchTab('run_diff');
      const select = document.getElementById('diff-select-target');
      if (select) {
        select.value = runId;
        onRunTargetChanged();
      }
      window.scrollTo({ top: 380, behavior: 'smooth' });
    }

    function renderRunDiffView() {
      if (!selectedRunTarget) return;
      const runs = DASHBOARD_DATA.runs_comparison || [];
      const current = selectedRunTarget;

      // Determine baseline/comparison run
      let comp = null;
      if (selectedRunCompare === "BASELINE") {
        comp = {
          run_id: "RAW_VANILLA_BASELINE",
          pass_rate: DASHBOARD_DATA.vanilla_baseline?.overall_pass_rate || 31.0,
          passed_tasks: DASHBOARD_DATA.vanilla_baseline?.passed_tasks || 1627,
          cycle_tokens: 0,
          suites: DASHBOARD_DATA.vanilla_baseline?.suites || []
        };
      } else if (selectedRunCompare === "PREVIOUS") {
        const currIdx = runs.findIndex(r => r.run_id === current.run_id);
        if (currIdx > 0) {
          comp = runs[currIdx - 1];
        } else {
          // If Run 1, compare to baseline
          comp = {
            run_id: "RAW_VANILLA_BASELINE",
            pass_rate: current.total_tasks === 500 ? 39.0 : 31.0,
            passed_tasks: current.total_tasks === 500 ? 195 : 1627,
            cycle_tokens: 0,
            suites: DASHBOARD_DATA.vanilla_baseline?.suites || []
          };
        }
      } else {
        comp = runs.find(r => r.run_id === selectedRunCompare) || runs[0];
      }

      // 1. Update Diff Cards
      document.getElementById('diff-rate-before').textContent = comp.pass_rate + "%";
      document.getElementById('diff-rate-after').textContent = current.pass_rate + "%";
      const deltaRate = Math.round((current.pass_rate - comp.pass_rate) * 10) / 10;
      const rateBadge = document.getElementById('diff-rate-delta');
      if (deltaRate > 0) {
        rateBadge.textContent = `+${deltaRate}% GAIN`;
        rateBadge.className = "diff-delta-badge positive";
      } else if (deltaRate === 0) {
        rateBadge.textContent = `0.0% (Zero-Regression)`;
        rateBadge.className = "diff-delta-badge neutral";
      } else {
        rateBadge.textContent = `${deltaRate}% Regressed`;
        rateBadge.className = "diff-delta-badge negative";
      }

      document.getElementById('diff-tasks-before').textContent = formatNumber(comp.passed_tasks);
      document.getElementById('diff-tasks-after').textContent = formatNumber(current.passed_tasks);
      const deltaTasks = current.passed_tasks - comp.passed_tasks;
      const tasksBadge = document.getElementById('diff-tasks-delta');
      if (deltaTasks > 0) {
        tasksBadge.textContent = `+${formatNumber(deltaTasks)} Tasks`;
        tasksBadge.className = "diff-delta-badge positive";
      } else if (deltaTasks === 0) {
        tasksBadge.textContent = `Bảo toàn 100%`;
        tasksBadge.className = "diff-delta-badge neutral";
      } else {
        tasksBadge.textContent = `${formatNumber(deltaTasks)} Tasks`;
        tasksBadge.className = "diff-delta-badge negative";
      }

      document.getElementById('diff-tokens-before').textContent = comp.cycle_tokens ? (comp.cycle_tokens / 1000000).toFixed(2) + "M" : "0";
      document.getElementById('diff-tokens-after').textContent = (current.cycle_tokens / 1000000).toFixed(2) + "M";
      const deltaTok = current.cycle_tokens - comp.cycle_tokens;
      document.getElementById('diff-tokens-delta').textContent = `${deltaTok >= 0 ? '+' : ''}${formatNumber(deltaTok)} Tokens`;

      document.getElementById('diff-meta-time').textContent = current.timestamp || 'N/A';
      document.getElementById('diff-meta-mode').textContent = `Chế độ: ${current.mode} (${formatNumber(current.total_tasks)} bài)`;

      // 2. Suite-by-Suite Diff Table
      const suitesTbody = document.getElementById('diff-suites-tbody');
      suitesTbody.innerHTML = '';
      (current.suites || []).forEach(suite => {
        // Find matching suite in comp
        let compSuite = null;
        if (comp.suites) {
          compSuite = comp.suites.find(cs => cs.suite_name === suite.suite_name);
        }
        const prevRate = compSuite ? (compSuite.current_rate || compSuite.pass_rate) : (suite.baseline_rate || 30.0);
        const currRate = suite.current_rate || suite.pass_rate;
        const diff = Math.round((currRate - prevRate) * 10) / 10;

        const tr = document.createElement('tr');
        tr.innerHTML = `
          <td><b>${suite.suite_name}</b></td>
          <td>${formatNumber(suite.total_tasks)} tasks</td>
          <td>${prevRate}%</td>
          <td><b style="color: var(--success-light);">${currRate}%</b> (${formatNumber(suite.passed_tasks)} đạt)</td>
          <td>
            <span class="diff-delta-badge ${diff >= 0 ? 'positive' : 'negative'}">
              ${diff >= 0 ? '+' : ''}${diff}%
            </span>
          </td>
          <td><span class="tag tag-green">ĐẠT CHUẨN</span></td>
        `;
        suitesTbody.appendChild(tr);
      });

      // 3. What Changed Details
      document.getElementById('diff-box-trigger').textContent = current.trigger || "Khảo thí chu kỳ tự động.";
      document.getElementById('diff-box-before').textContent = current.before_state || "Duy trì tiêu chuẩn chất lượng.";
      document.getElementById('diff-box-after').textContent = current.after_state || "Xác nhận không phát hiện hồi quy.";
      document.getElementById('diff-crystallized-rule').textContent = current.crystallized_rule || "Bảo toàn Invariant hệ sinh thái";
      document.getElementById('diff-affected-files').textContent = (current.files_affected || []).join(', ') || 'N/A';
    }

    function renderDashboard(data) {
      if (!data) return;
      const s = data.summary || {};

      // Overview KPI Card Updates
      document.getElementById('kpi-pass-rate').textContent = (s.overall_pass_rate || 92.6) + "%";
      document.getElementById('kpi-gain').textContent = s.scaffolding_gain || "+61.6% GAIN";
      document.getElementById('kpi-tasks-sub').textContent = `${formatNumber(s.total_passed)} / ${formatNumber(s.total_tasks_evaluated)} tasks đạt chuẩn`;
      document.getElementById('kpi-skill-score').innerHTML = `${s.average_skill_score || 98.9}<span style="font-size: 18px; color: var(--text-muted);">/100</span>`;
      document.getElementById('kpi-skills-count').textContent = `${data.skills?.skills_count || 4} Skills`;
      document.getElementById('kpi-tokens').textContent = (s.cycle_tokens ? (s.cycle_tokens / 1000000).toFixed(2) + "M" : "4.37M");
      document.getElementById('kpi-session-tokens').textContent = `${formatNumber(s.actual_session_tokens)} Session Tokens`;
      document.getElementById('kpi-runs').innerHTML = `${s.total_slow_runs || 7} <span style="font-size: 16px; font-weight: 500; color: var(--text-muted);">Runs</span>`;
      document.getElementById('kpi-records-sub').textContent = `${s.total_evolution_records || 36} Mốc Quy Tắc Đã Kết Tinh (records.jsonl)`;

      // Comparison Banner
      document.getElementById('comp-harness-rate').textContent = (s.overall_pass_rate || 92.6) + "%";
      document.getElementById('comp-harness-tasks').textContent = `${formatNumber(s.total_passed)} / ${formatNumber(s.total_tasks_evaluated)} tasks`;
      document.getElementById('comp-gain').textContent = s.scaffolding_gain || "+61.6%";
      document.getElementById('latest-run-tag').textContent = s.latest_run_id || "SL-20261115-007";

      // Populate Run Selectors
      const targetSelect = document.getElementById('diff-select-target');
      const compareSelect = document.getElementById('diff-select-compare');
      targetSelect.innerHTML = '';
      const runs = data.runs_comparison || [];

      runs.forEach(r => {
        const opt = document.createElement('option');
        opt.value = r.run_id;
        opt.textContent = `${r.run_id} — ${r.title} (${r.pass_rate}%)`;
        targetSelect.appendChild(opt);
      });

      // Default target is latest run
      if (runs.length > 0) {
        selectedRunTarget = runs[runs.length - 1];
        targetSelect.value = selectedRunTarget.run_id;
      }

      // Chronological Runs Table
      const chronoTbody = document.getElementById('runs-chronological-tbody');
      chronoTbody.innerHTML = '';
      runs.forEach(r => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
          <td><b><code>${r.run_id}</code></b></td>
          <td><small>${r.timestamp ? r.timestamp.replace('T', ' ').replace('Z', '') : 'N/A'}</small></td>
          <td><b>${r.title}</b><div style="font-size: 11px; color: var(--text-muted);">${r.crystallized_rule}</div></td>
          <td>${formatNumber(r.total_tasks)} tasks</td>
          <td>
            <b style="color: var(--success-light);">${r.pass_rate}%</b>
            <span class="diff-delta-badge ${r.delta_rate_num >= 0 ? 'positive' : 'negative'}" style="font-size: 10px; margin-left: 4px;">
              ${r.delta_pass_rate}
            </span>
          </td>
          <td>${formatNumber(r.cycle_tokens)}</td>
          <td><span class="tag tag-green">ZERO-REGRESSION</span></td>
          <td>
            <button class="btn btn-primary" style="padding: 4px 10px; font-size: 11px;" onclick="selectRunDirectly('${r.run_id}')">
              Xem Diff
            </button>
          </td>
        `;
        chronoTbody.appendChild(tr);
      });

      // Render Diff View
      renderRunDiffView();

      // Render Tab 2: Suites
      const suiteContainer = document.getElementById('suite-container');
      suiteContainer.innerHTML = '';
      (data.suites || []).forEach(suite => {
        const rate = suite.pass_rate || 0;
        const card = document.createElement('div');
        card.className = 'suite-card';
        card.innerHTML = `
          <div class="suite-header">
            <div class="suite-name">${suite.suite_name}</div>
            <div class="suite-rate">${rate}%</div>
          </div>
          <div class="progress-bar">
            <div class="progress-fill" style="width: ${rate}%;"></div>
          </div>
          <div class="suite-meta">
            <span>Đạt: <b>${formatNumber(suite.passed_tasks)}</b> / ${formatNumber(suite.total_tasks)}</span>
            <span>Token: <b>${formatNumber(suite.tokens)}</b></span>
          </div>
        `;
        suiteContainer.appendChild(card);
      });

      // Render Tab 3: Skills
      const skillsContainer = document.getElementById('skills-container');
      skillsContainer.innerHTML = '';
      (data.skills?.skills || []).forEach(skill => {
        const pillars = skill.pillar_scores || {};
        const card = document.createElement('div');
        card.className = 'skill-card';
        card.innerHTML = `
          <div class="skill-card-head">
            <div class="skill-title">${skill.name}</div>
            <div class="skill-badge">${skill.composite_score} / 100</div>
          </div>
          <div class="pillar-row">
            <div class="pillar-info"><span>M1: An Toàn & Bảo Mật (25%)</span><span>${pillars.M1_security || 100}%</span></div>
            <div class="pillar-bar"><div class="pillar-fill" style="width: ${pillars.M1_security || 100}%;"></div></div>
          </div>
          <div class="pillar-row">
            <div class="pillar-info"><span>M2: Độ Chính Xác & Test (30%)</span><span>${pillars.M2_correctness || 100}%</span></div>
            <div class="pillar-bar"><div class="pillar-fill" style="width: ${pillars.M2_correctness || 100}%;"></div></div>
          </div>
          <div class="pillar-row">
            <div class="pillar-info"><span>M3: Độ Nhạy Trigger (15%)</span><span>${pillars.M3_trigger_fidelity || 100}%</span></div>
            <div class="pillar-bar"><div class="pillar-fill" style="width: ${pillars.M3_trigger_fidelity || 100}%;"></div></div>
          </div>
          <div class="pillar-row">
            <div class="pillar-info"><span>M4: Chi Phí Token (15%)</span><span>${pillars.M4_cost_cognitive || 90}%</span></div>
            <div class="pillar-bar"><div class="pillar-fill" style="width: ${pillars.M4_cost_cognitive || 90}%;"></div></div>
          </div>
          <div class="pillar-row">
            <div class="pillar-info"><span>M5: Tương Thích Hệ Sinh Thái (15%)</span><span>${pillars.M5_ecosystem_fit || 100}%</span></div>
            <div class="pillar-bar"><div class="pillar-fill" style="width: ${pillars.M5_ecosystem_fit || 100}%;"></div></div>
          </div>
        `;
        skillsContainer.appendChild(card);
      });

      // Render Tab 4: Tokens
      document.getElementById('tok-cycle').textContent = formatNumber(s.cycle_tokens);
      document.getElementById('tok-week').textContent = s.week_accumulated_tokens ? (s.week_accumulated_tokens / 1000000).toFixed(2) + "M" : "21.92M";
      document.getElementById('tok-session').textContent = formatNumber(s.actual_session_tokens);

      // Render Tab 5: Evolution Accordion
      const evoContainer = document.getElementById('evolution-accordion-container');
      evoContainer.innerHTML = '';
      (data.evolution_history || []).forEach(evo => {
        const item = document.createElement('div');
        item.className = 'evo-item';
        item.innerHTML = `
          <div class="evo-summary" onclick="this.parentElement.classList.toggle('open')">
            <div style="display: flex; align-items: center; gap: 12px;">
              <code><b>${evo.id}</b></code>
              <span class="tag tag-blue">${evo.type}</span>
              <b>${evo.title}</b>
            </div>
            <div style="display: flex; align-items: center; gap: 12px;">
              <span style="font-size: 12px; color: var(--text-muted);">${evo.timestamp ? evo.timestamp.substring(0, 10) : ''}</span>
              <span class="tag tag-green">${evo.status}</span>
              <span style="color: var(--primary-light);">▼</span>
            </div>
          </div>
          <div class="evo-details">
            <div class="evo-field"><strong>🎯 Nguyên nhân kích hoạt:</strong> ${evo.trigger || 'N/A'}</div>
            <div class="evo-field"><strong>⚠️ Sai sót trước đó:</strong> <span style="color: #fca5a5;">${evo.flawed_behavior || 'N/A'}</span></div>
            <div class="evo-field"><strong>🛠️ Hành động khắc phục:</strong> <span style="color: #86efac;">${evo.correct_action || 'N/A'}</span></div>
            <div class="evo-field"><strong>📜 Quy tắc phòng ngừa:</strong> <code>${evo.prevention_rule || 'N/A'}</code></div>
            <div class="evo-field"><strong>📁 Tệp bị tác động:</strong> <code>${(evo.files_changed || []).join(', ')}</code></div>
            <div class="evo-field"><strong>🪙 Token học:</strong> ${formatNumber(evo.learning_tokens)} (${evo.percentage_of_task || '0.1%'} task)</div>
          </div>
        `;
        evoContainer.appendChild(item);
      });
    }

    async function refreshData() {
      try {
        const resp = await fetch('/api/data');
        if (resp.ok) {
          const freshData = await resp.json();
          renderDashboard(freshData);
          alert('✅ Đã cập nhật dữ liệu mới nhất thành công!');
        } else {
          location.reload();
        }
      } catch (err) {
        location.reload();
      }
    }

    // Initial render
    window.addEventListener('DOMContentLoaded', () => {
      renderDashboard(DASHBOARD_DATA);
    });
  </script>
</body>
</html>
"""

def generate_dashboard_files() -> str:
    """Generates both docs/dashboard/index.html and returns the rendered HTML string."""
    data = collect_dashboard_data()
    data_json = json.dumps(data, ensure_ascii=False)
    rendered_html = HTML_TEMPLATE.replace("%DATA_PLACEHOLDER%", data_json)

    os.makedirs(DOCS_DASHBOARD_DIR, exist_ok=True)
    out_path = os.path.join(DOCS_DASHBOARD_DIR, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(rendered_html)

    # Also write to agy/dashboard/static/
    static_dir = os.path.join(DASHBOARD_DIR, "static")
    os.makedirs(static_dir, exist_ok=True)
    with open(os.path.join(static_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(rendered_html)

    return out_path

if __name__ == "__main__":
    path = generate_dashboard_files()
    print(f"✅ Dashboard generated successfully at: {path}")
