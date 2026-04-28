import os
import json
from openai import OpenAI
from env.environment import EmailEnvironment
from env.tasks import TASKS
from env.graders import GRADERS
from env.models import Action, ActionType

# Load configuration from environment variables
API_KEY = os.getenv("OPENAI_API_KEY", "sk-placeholder")
BASE_URL = os.getenv("API_BASE_URL", "https://api.openai.com/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

def get_agent_action(obs_dict: dict) -> Action:
    """Invokes the LLM to decide the next action."""
    prompt = f"""
    You are an AI assistant managing a professional email inbox.
    Current Inbox: {json.dumps(obs_dict.get('inbox', []), indent=2)}
    Current Email Focused: {json.dumps(obs_dict.get('current_email'), indent=2)}
    Action History: {obs_dict.get('action_history', [])}

    Decide the next action to take. Respond ONLY with a JSON object following this schema:
    {{
        "type": "reply" | "archive" | "forward" | "delete" | "next",
        "email_id": "string",
        "payload": "string (optional, required for reply/forward)"
    }}
    
    Guidelines:
    - Archive or Delete SPAM.
    - Reply to IMPORTANT emails professionally.
    - Keep NORMAL emails or move to NEXT.
    """

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "system", "content": prompt}],
        response_format={"type": "json_object"}
    )
    
    action_data = json.loads(response.choices[0].message.content)
    return Action(**action_data)

def run_episode(task_name: str, emails: list):
    print(f"\n--- Starting Task: {task_name.upper()} ---")
    env = EmailEnvironment()
    obs = env.reset(emails)
    done = False
    total_reward = 0.0

    while not done:
        # Convert observation to dict for the LLM
        obs_dict = obs.dict()
        action = get_agent_action(obs_dict)
        
        print(f"Agent Action: {action.type} on {action.email_id}")
        obs, reward, done, info = env.step(action)
        total_reward += reward
        print(f"Reward: {reward} | Total: {total_reward} | Reason: {info.get('reason')}")

    # Calculate final score using the grader
    final_score = GRADERS[task_name](env.emails)
    print(f"--- Task {task_name.upper()} Completed ---")
    print(f"Final Grader Score: {final_score:.2f}/1.00")
    return final_score

def main():
    if API_KEY == "sk-placeholder":
        print("Warning: Using placeholder API key. Inference will fail unless OPENAI_API_KEY is set.")
    
    results = {}
    for task_name, task_emails in TASKS.items():
        score = run_episode(task_name, task_emails)
        results[task_name] = score

    print("\n" + "="*30)
    print("FINAL SUMMARY REPORT")
    print("="*30)
    for task, score in results.items():
        print(f"Task {task:10}: {score:.2f}")
    
    avg_score = sum(results.values()) / len(results)
    print(f"\nOverall Baseline Score: {avg_score:.2f}")

if __name__ == "__main__":
    main()
