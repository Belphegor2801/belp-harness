# AGENTS_LEARNING.md — Project Mistake Ledger (ai-learning)

> This ledger records specific project mistakes and corrective invariants to prevent regression.
> The Agent MUST read this ledger at the start of tasks to avoid repeating past mistakes.

- [Initial Baseline]: No prior mistakes recorded. Maintain clean code, surgical diffs, and verification before completion.
- [2026-11-28][USER_CORRECTION][Directory Hygiene]: BẮT BUỘC KHÔNG ĐƯỢC đặt các file runner benchmark, dataset hoặc file toán học/chứng minh hình thức rải rác ở thư mục gốc của project (`<project-root>`). Mọi benchmark runner và kết quả test phải đặt tại `agy/slowtest/`, tránh để rác ở thư mục gốc. Thư mục gốc project phải luôn sạch sẽ tuyệt đối.
