#!/usr/bin/env python3
"""
GitHub Issue Triage Wizard for Non-Technical Users

Features:
- Interactive CLI wizard for GitHub issue triage.
- Autonomous label/assignee suggestions via keyword extraction and sentiment analysis.
- Human-in-the-loop confirmation before applying changes.
- Mock data support for testing (no API keys required).

Usage:
  python triage_wizard.py --repo OWNER/REPO [--mock]
"""

import os
import re
from typing import List, Dict, Optional

import questionary
from github import Github, GithubException
from textblob import TextBlob


def extract_keywords(text: str) -> List[str]:
    """Extract keywords from issue text using regex."""
    return re.findall(r'\b([A-Z]\w+|\w+)\b', text.lower())


def analyze_sentiment(text: str) -> str:
    """Analyze sentiment of issue text (positive/neutral/negative)."""
    analysis = TextBlob(text)
    if analysis.sentiment.polarity > 0.1:
        return "positive"
    elif analysis.sentiment.polarity < -0.1:
        return "negative"
    else:
        return "neutral"


def suggest_labels(keywords: List[str], sentiment: str) -> List[str]:
    """Suggest labels based on keywords and sentiment."""
    labels = set()
    label_map = {
        "bug": ["bug", "error", "crash", "fix"],
        "enhancement": ["feature", "improve", "add", "request"],
        "documentation": ["doc", "readme", "wiki", "explain"],
        "question": ["how", "why", "what", "help"],
        "urgent": ["urgent", "critical", "asap"],
    }
    
    for label, triggers in label_map.items():
        if any(trigger in keywords for trigger in triggers):
            labels.add(label)
    
    if sentiment == "negative":
        labels.add("needs-attention")
    
    return list(labels)


def suggest_assignees(issue_body: str, repo_contributors: List[str]) -> List[str]:
    """Suggest assignees based on issue content and contributor activity."""
    keywords = extract_keywords(issue_body)
    assignees = []
    
    for contributor in repo_contributors:
        if any(keyword in contributor.lower() for keyword in keywords):
            assignees.append(contributor)
    
    return assignees[:2]  # Limit to top 2 suggestions


def triage_issue(issue, repo, mock: bool = False) -> None:
    """Triage a single GitHub issue interactively."""
    print(f"\nTriage Issue: #{issue.number} - {issue.title}")
    print(f"URL: {issue.html_url}")
    print(f"Body: {issue.body[:200]}...")
    
    # Analyze issue
    keywords = extract_keywords(issue.title + " " + issue.body)
    sentiment = analyze_sentiment(issue.body)
    suggested_labels = suggest_labels(keywords, sentiment)
    
    # Fetch contributors (mock or real)
    if mock:
        contributors = ["alice", "bob", "charlie"]
    else:
        contributors = [c.login for c in repo.get_contributors()]
    
    suggested_assignees = suggest_assignees(issue.body, contributors)
    
    # Interactive prompts
    print("\nSuggested Labels:", ", ".join(suggested_labels) or "None")
    selected_labels = questionary.checkbox(
        "Select labels to apply:",
        choices=suggested_labels,
    ).ask()
    
    print("\nSuggested Assignees:", ", ".join(suggested_assignees) or "None")
    selected_assignees = questionary.checkbox(
        "Select assignees:",
        choices=contributors,
    ).ask()
    
    # Confirm changes
    confirm = questionary.confirm(
        f"Apply changes? (Labels: {selected_labels}, Assignees: {selected_assignees})"
    ).ask()
    
    if confirm:
        if not mock:
            try:
                issue.edit(labels=selected_labels, assignees=selected_assignees)
                print("✅ Changes applied!")
            except GithubException as e:
                print(f"❌ Error: {e}")
        else:
            print("✅ Mock changes applied (no API call).")


def main():
    """Main CLI entrypoint."""
    args = questionary.form(
        repo=questionary.text("GitHub repository (OWNER/REPO):", validate=lambda x: "/" in x),
        mock=questionary.confirm("Use mock data? (for testing)"),
    ).ask()
    
    if args["mock"]:
        print("🚀 Starting triage wizard (mock mode)...")
        # Mock issue data
        class MockIssue:
            def __init__(self, number, title, body):
                self.number = number
                self.title = title
                self.body = body
                self.html_url = f"https://github.com/{args['repo']}/issues/{number}"
        
        issues = [
            MockIssue(1, "Bug: App crashes on startup", "The app crashes immediately after opening."),
            MockIssue(2, "Feature request: Dark mode", "Please add a dark mode option."),
        ]
        
        for issue in issues:
            triage_issue(issue, None, mock=True)
    else:
        print("🚀 Starting triage wizard...")
        token = os.getenv("GITHUB_TOKEN")
        if not token:
            print("⚠️  GITHUB_TOKEN not set. Using unauthenticated API (rate-limited).")
        
        g = Github(token)
        repo = g.get_repo(args["repo"])
        issues = repo.get_issues(state="open")
        
        for issue in issues:
            triage_issue(issue, repo, mock=False)


if __name__ == "__main__":
    main()