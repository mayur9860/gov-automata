"""
Pull Request Analytics Engine
Extracts and processes pull request metadata to calculate automation ratios
and governance latency metrics for repository analysis.
"""

import requests
from datetime import datetime
from typing import Dict, Optional

class PRExtractor:
    def __init__(self, github_token: str = None):
        self.headers = {'Accept': 'application/vnd.github.v3+json'}
        if github_token:
            self.headers['Authorization'] = f'token {github_token}'
            
        # Common identifiers for automated agents
        self.bot_identifiers = ['[bot]', 'dependabot', 'renovate', 'greenkeeper']

    def is_bot_author(self, username: str) -> bool:
        """
        Determines if a PR author matches known automated agent patterns.
        """
        if not username:
            return False
        username_lower = username.lower()
        return any(bot_id in username_lower for bot_id in self.bot_identifiers)

    def analyze_recent_prs(self, repo_full_name: str, limit: int = 100) -> Optional[Dict]:
        """
        Calculates governance latency (time-to-merge) and automation ratios (bot vs human).
        """
        # Fetch closed PRs to calculate accurate merge times
        api_url = f'https://api.github.com/repos/{repo_full_name}/pulls?state=closed&per_page={limit}'
        response = requests.get(api_url, headers=self.headers)
        
        if response.status_code != 200:
            print(f"Failed to fetch PRs for {repo_full_name}. HTTP Status: {response.status_code}")
            return None
            
        prs = response.json()
        total_prs = len(prs)
        
        if total_prs == 0:
            return None

        bot_authored_count = 0
        human_authored_count = 0
        merge_latencies_hours = []

        for pr in prs:
            author = pr.get('user', {}).get('login', '')
            
            if self.is_bot_author(author):
                bot_authored_count += 1
            else:
                human_authored_count += 1
                
            merged_at_str = pr.get('merged_at')
            created_at_str = pr.get('created_at')
            
            if merged_at_str and created_at_str:
                created_at = datetime.strptime(created_at_str, "%Y-%m-%dT%H:%M:%SZ")
                merged_at = datetime.strptime(merged_at_str, "%Y-%m-%dT%H:%M:%SZ")
                
                # Calculate latency in hours
                latency = (merged_at - created_at).total_seconds() / 3600.0 
                merge_latencies_hours.append(latency)

        # Compute aggregate metrics
        bot_ratio = bot_authored_count / total_prs if total_prs > 0 else 0
        avg_governance_latency = sum(merge_latencies_hours) / len(merge_latencies_hours) if merge_latencies_hours else 0

        return {
            'total_prs_analyzed': total_prs,
            'bot_authored_count': bot_authored_count,
            'human_authored_count': human_authored_count,
            'bot_ratio': round(bot_ratio, 4),
            'avg_governance_latency_hours': round(avg_governance_latency, 2)
        }

if __name__ == "__main__":
    # Integration test
    extractor = PRExtractor()
    print("Testing PR extraction on pandas-dev/pandas...")
    metrics = extractor.analyze_recent_prs("pandas-dev/pandas", limit=50)
    print(f"Metrics: {metrics}")