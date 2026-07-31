"""Data pipeline — fetches, transforms, and reports on trending repositories."""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import requests
import yaml


def load_config(path: str = "config.yaml") -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


def fetch_github_trending(days: int = 30, language: str = "", min_stars: int = 0, token: str | None = None) -> list[dict[str, Any]]:
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
    query_parts = [f"created:>{since}"]
    if language:
        query_parts.append(f"language:{language}")
    if min_stars:
        query_parts.append(f"stars:>={min_stars}")
    url = "https://api.github.com/search/repositories"
    params = {"q": " ".join(query_parts), "sort": "stars", "order": "desc", "per_page": 50}
    headers = {"Accept": "application/vnd.github.v3+json"}
    if token:
        headers["Authorization"] = f"token {token}"
    print(f"Fetching repos created after {since}...")
    resp = requests.get(url, params=params, headers=headers, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    print(f"   Found {data['total_count']} repos (showing top {len(data['items'])})")
    return data["items"]


def transform(raw_data: list[dict]) -> pd.DataFrame:
    records = []
    for repo in raw_data:
        records.append({
            "name": repo["full_name"],
            "description": (repo.get("description") or "")[:200],
            "language": repo.get("language") or "Unknown",
            "stars": repo["stargazers_count"],
            "forks": repo["forks_count"],
            "watchers": repo["watchers_count"],
            "open_issues": repo["open_issues_count"],
            "size_kb": repo["size"],
            "created_at": pd.to_datetime(repo["created_at"]),
            "updated_at": pd.to_datetime(repo["updated_at"]),
            "url": repo["html_url"],
            "topics": ",".join(repo.get("topics", [])),
        })
    df = pd.DataFrame(records)
    df["engagement_score"] = df["stars"] * 2 + df["forks"] * 3 + df["watchers"]
    df["days_since_created"] = (pd.Timestamp.now(tz="UTC") - df["created_at"]).dt.days
    df["stars_per_day"] = (df["stars"] / df["days_since_created"].clip(lower=1)).round(1)
    return df


def generate_report(df: pd.DataFrame, output_dir: str = "reports") -> None:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    charts_dir = out / "charts"
    charts_dir.mkdir(exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    csv_path = out / f"trending_repos_{today}.csv"
    df.to_csv(csv_path, index=False)
    print(f"CSV report saved: {csv_path}")
    stats_path = out / "summary_stats.txt"
    with open(stats_path, "w") as f:
        f.write(f"Pipeline Run: {today}\n")
        f.write(f"Total repos analyzed: {len(df)}\n")
        f.write(f"Total stars: {df['stars'].sum():,}\n")
        f.write(f"Top language: {df['language'].mode().iloc[0]}\n")
    print(f"Summary saved: {stats_path}")
    plt.style.use("seaborn-v0_8-whitegrid")
    lang_counts = df["language"].value_counts().head(8)
    fig, ax = plt.subplots(figsize=(10, 5))
    lang_counts.plot(kind="bar", ax=ax, color="#4C72B0")
    ax.set_title("Top Languages in Trending Repos")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(charts_dir / "stars_by_language.png", dpi=150)
    plt.close()
    print(f"Charts saved: {charts_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Automated Data Pipeline Demo")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--language", type=str, default="")
    parser.add_argument("--min-stars", type=int, default=0)
    parser.add_argument("--output", type=str, default="reports")
    args = parser.parse_args()
    print("Data Pipeline Starting...")
    raw = fetch_github_trending(days=args.days, language=args.language, min_stars=args.min_stars)
    df = transform(raw)
    generate_report(df, output_dir=args.output)
    print(f"Pipeline complete — {len(df)} repos processed")


if __name__ == "__main__":
    main()