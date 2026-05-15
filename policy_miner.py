"""
Policy Miner Module
Extracts and scores repository governance documentation to compute a Policy Rigor Index.
"""

import re
import requests
import base64
from typing import Dict

class GovernanceAuditor:
    def __init__(self):
        # Lexical heuristics for governance strictness
        self.control_weights = {
            r'\b(approve|approval|authorize|authorization|mandate)\b': 3,
            r'\b(consensus|voting|quorum|majority|agreement)\b': 2,
            r'\b(delegate|delegation|assign|distribute)\b': 1,
            r'\b(audit|review|inspect|compliance)\b': 3,
            r'\b(guideline|recommendation|best practice)\b': 1
        }
        
    def score_governance_document(self, document_text: str) -> float:
        """
        Calculates the policy rigor index based on weighted regex heuristics.
        """
        if not document_text:
            return 0.0
            
        document_lower = document_text.lower()
        policy_rigor_index = 0.0
        
        for pattern, weight in self.control_weights.items():
            matches = len(re.findall(pattern, document_lower))
            policy_rigor_index += (matches * weight)
            
        # Normalize by document word count to prevent bias against concise documentation
        word_count = len(document_lower.split())
        if word_count > 0:
            normalized_score = (policy_rigor_index / word_count) * 100
            return round(normalized_score, 2)
            
        return 0.0

    def mine_github_repo(self, repo_full_name: str, github_token: str = None) -> Dict:
        """
        Fetches repository documentation and computes the governance rigor score.
        Prioritizes GOVERNANCE.md, falling back to README.md.
        """
        headers = {'Accept': 'application/vnd.github.v3+json'}
        if github_token:
            headers['Authorization'] = f'token {github_token}'
            
        # Prioritize explicit governance documentation
        api_url = f'https://api.github.com/repos/{repo_full_name}/contents/GOVERNANCE.md'
        response = requests.get(api_url, headers=headers)
        
        # Fallback to general repository documentation
        if response.status_code != 200:
            api_url = f'https://api.github.com/repos/{repo_full_name}/contents/README.md'
            response = requests.get(api_url, headers=headers)
            
        if response.status_code == 200:
            content_encoded = response.json().get('content', '')
            content_decoded = base64.b64decode(content_encoded).decode('utf-8')
            
            rigor_score = self.score_governance_document(content_decoded)
            return {
                'repo': repo_full_name,
                'policy_rigor_index': rigor_score,
                'has_explicit_governance': 'GOVERNANCE.md' in api_url
            }
        else:
            return {
                'repo': repo_full_name,
                'policy_rigor_index': 0.0,
                'has_explicit_governance': False,
                'error': 'Documentation unavailable or inaccessible.'
            }

if __name__ == "__main__":
    # Integration test
    auditor = GovernanceAuditor()
    print("Testing auditor execution against kubernetes/community...")
    result = auditor.mine_github_repo("kubernetes/community")
    print(f"Result: {result}")