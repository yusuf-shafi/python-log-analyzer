# Python Log Analyzer (CLI)

A small Python command-line tool that analyzes a log file for common patterns (ERROR/WARN/TIMEOUT/Exception),
prints counts, and optionally exports matching lines.

## Why this project
Most of my professional work was done in a corporate environment (proprietary repos). This repo demonstrates
clean Python scripting, CLI design, and practical log analysis.

## Usage
```bash
python analyzer.py sample.log
python analyzer.py sample.log --ignore-case
python analyzer.py sample.log --keyword connect --ignore-case
python analyzer.py sample.log --out matched_lines.txt
