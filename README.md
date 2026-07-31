# Automated Data Pipeline

A production-quality Python data pipeline that fetches, transforms, and analyzes data from public APIs. Outputs clean CSV reports and visualizations.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![Pandas](https://img.shields.io/badge/Pandas-2.1+-orange)

## What It Does

1. **Fetches** trending repositories from the GitHub API (configurable source)
2. **Transforms** raw JSON into clean, typed DataFrames
3. **Enriches** with calculated metrics (growth rate, engagement score, category tags)
4. **Outputs** a clean CSV report + summary visualizations
5. **Runs** on a schedule via cron or manually — zero manual intervention

**Before:** Manually browsing and copying data takes ~3 hours/week.
**After:** This pipeline takes ~15 seconds and produces a richer report.

## Quick Start

```bash
git clone https://github.com/GlizzyCatapult/data-pipeline-demo.git
cd data-pipeline-demo
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

python pipeline.py

# Or run with custom config
python pipeline.py --days 7 --language python --min-stars 100 --output reports/
```

## What This Demonstrates

- API integration with rate limiting and error handling
- Pandas data transformation pipelines
- Automated chart generation
- Configuration-driven design
- Clean, testable code structure