# GitHub Issue Triage Wizard

An **interactive CLI tool** for non-technical users to triage GitHub issues autonomously.

![Demo](https://via.placeholder.com/600x400?text=GitHub+Triage+Wizard+Demo)

## Features
- **Interactive CLI Wizard**: Step-by-step prompts for labels, assignees, and confirmation.
- **Autonomous Suggestions**: Uses keyword extraction and sentiment analysis to suggest labels/assignees.
- **Human-in-the-Loop**: Requires user confirmation before applying changes.
- **Mock Data Support**: Test without GitHub API access.

## Note
This repository was published under `fairyfemirins` due to GitHub namespace restrictions. A transfer to `femirins` is pending.

To request a transfer, open an issue in this repository or contact `@femirins` on GitHub.

## Installation
```bash
pip install PyGithub questionary textblob python-dotenv
```

## Usage
### Mock Mode (Testing)
```bash
python triage_wizard.py --repo mock/repo --mock
```

### Real Mode (GitHub API)
```bash
export GITHUB_TOKEN="your_github_token"
python triage_wizard.py --repo OWNER/REPO
```

## Technical Architecture
```mermaid
flowchart TD
    A[Start] --> B[Fetch Issues]
    B --> C[Analyze Issue]
    C --> D[Extract Keywords]
    C --> E[Analyze Sentiment]
    D --> F[Suggest Labels]
    E --> F
    F --> G[Interactive Prompts]
    G --> H[Confirm Changes]
    H --> I[Apply Changes]
```

### Key Components
1. **Keyword Extraction**: Regex-based extraction from issue titles/bodies.
2. **Sentiment Analysis**: `TextBlob` for polarity scoring.
3. **Label/Assignee Suggestions**: Heuristics based on keywords and sentiment.
4. **Interactive CLI**: `questionary` for user-friendly prompts.

## Note
This repository was published under `fairyfemirins` due to GitHub namespace restrictions. A transfer to `femirins` is pending.

To request a transfer, open an issue in this repository or contact `@femirins` on GitHub.

## License
MIT
