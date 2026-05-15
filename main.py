"""
Main execution script for the open-source governance and analytics pipeline.
Coordinates data mining, pull request analysis, and model generation.
"""

import os
import pandas as pd
from dotenv import load_dotenv

from policy_miner import GovernanceAuditor
from pr_analytics_engine import PRExtractor
from econometric_model import run_model

def load_environment():
    load_dotenv()
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        print("WARNING: GITHUB_TOKEN not found in .env file.")
        print("API limits will be severely restricted.")
    return token

def main():
    print("Starting pipeline execution...")
    
    token = load_environment()
    
    auditor = GovernanceAuditor()
    pr_engine = PRExtractor(github_token=token)

    # Sample targets for the analysis run
    target_repos = [
        "tensorflow/tensorflow", "pytorch/pytorch", "apache/spark",
        "nodejs/node", "facebook/react", "vuejs/vue", "angular/angular",
        "django/django", "pallets/flask", "spring-projects/spring-boot",
        "kubernetes/kubernetes", "docker/cli", "elastic/elasticsearch",
        "grafana/grafana", "prometheus/prometheus", "bitcoin/bitcoin",
        "ethereum/go-ethereum", "microsoft/vscode", "microsoft/terminal",
        "torvalds/linux", "git/git", "curl/curl", "redis/redis",
        "apache/kafka", "apache/airflow", "celery/celery",
        "ansible/ansible", "hashicorp/terraform", "rust-lang/rust",
        "golang/go", "ruby/ruby", "php/php-src", "python/cpython",
        "rails/rails", "laravel/laravel", "fastapi/fastapi",
        "scrapy/scrapy", "huggingface/transformers", "opencv/opencv",
        "pandas-dev/pandas", "scikit-learn/scikit-learn", "numpy/numpy",
        "matplotlib/matplotlib", "d3/d3", "twbs/bootstrap",
        "tailwindlabs/tailwindcss", "vercel/next.js", "nuxt/nuxt"
    ]

    all_data = []

    print(f"Processing {len(target_repos)} repositories...")

    for repo in target_repos:
        try:
            print(f"  Analyzing {repo}...")
            
            # Fetch organizational data
            gov_data = auditor.mine_github_repo(repo, github_token=token)
            
            # Fetch operational data
            pr_data = pr_engine.analyze_recent_prs(repo, limit=100)
            
            # Merge context
            repo_record = {**gov_data, **pr_data}
            all_data.append(repo_record)
            
        except Exception as e:
            print(f"  Error processing {repo}: {e}")

    # Export dataset
    df = pd.DataFrame(all_data)
    output_file = 'empirical_governance_data.csv'
    df.to_csv(output_file, index=False)
    
    print(f"\nData extraction complete. Saved {len(df)} records to {output_file}.")

    # Trigger statistical analysis
    if not df.empty:
        print("\nExecuting model analysis...")
        try:
            run_model(output_file)
        except Exception as e:
            print(f"Failed to run econometric model: {e}")

if __name__ == "__main__":
    main()