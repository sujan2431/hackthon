# AI Email Triage and Response Environment

## Description
This environment simulates a professional email inbox management scenario. It allows AI agents to interact with an inbox, classify emails, and perform actions such as replying, archiving, or deleting based on the email's content and category (Spam, Important, Normal).

## Real-World Motivation
In professional settings, humans spend significant time triaging emails. Automating this with AI requires a robust simulation where agents can be tested on their ability to identify high-priority items, handle security risks (spam), and maintain productivity without losing critical information.

## Action Space
The agent can perform the following actions:
- `reply`: Generate a response to an email (required for IMPORTANT emails).
- `archive`: Move an email to the archive (suitable for SPAM or handled NORMAL emails).
- `delete`: Permanently remove an email (suitable for SPAM).
- `next`: Move the focus to the next email in the inbox.
- `forward`: Forward an email to another address (optional).

## Observation Space
At each step, the agent receives:
- `current_email`: The full object (subject, body, sender) of the email in focus.
- `inbox`: A summary of all non-archived/deleted emails.
- `action_history`: A log of previous actions taken in the current episode.
- `last_reward`: The reward received from the previous action.

## Task Descriptions
1. **EASY**: Contains one obvious spam email. The goal is to archive or delete it.
2. **MEDIUM**: Contains one important email from a boss. The goal is to provide a professional reply.
3. **HARD**: A mixed inbox with 3 emails (Normal, Spam, Important). The agent must triage all correctly in sequence.

## Setup Instructions

### Prerequisites
- Python 3.10 or higher
- OpenAI API Key

### Installation
1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install pydantic openai pyyaml
   ```

## Run Instructions

### Local Execution
Set your environment variables and run the inference script:
```bash
export OPENAI_API_KEY="your-key-here"
python inference.py
```

### Docker Execution
1. Build the image:
   ```bash
   docker build -t email-env .
   ```
2. Run the container:
   ```bash
   docker run -e OPENAI_API_KEY="your-key-here" email-env
   ```

## Expected Output
The script will print the actions taken by the agent for each task, the rewards received, and a final summary report with baseline scores.

## Baseline Scores
- **Easy**: 1.00
- **Medium**: 1.00
- **Hard**: 1.00 (avg across 3 emails)
- **Overall**: 1.00
