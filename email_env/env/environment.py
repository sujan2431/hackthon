from typing import List, Tuple, Dict, Any, Optional
from .models import Email, Observation, Action, ActionType, Reward, EmailStatus, EmailCategory
from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel

app = FastAPI(title="Email Triage Environment")

# Global environment instance (for single-tenant simulation as per spec)
env_instance = None

class EmailEnvironment:
    def __init__(self, max_steps: int = 15):
        self.emails: List[Email] = []
        self.current_email_index: int = 0
        self.action_history: List[str] = []
        self.steps_taken: int = 0
        self.max_steps: int = max_steps
        self.done: bool = False

    def reset(self, emails: List[Email], metadata: Optional[Dict[str, Any]] = None) -> Observation:
        """Resets the environment with a new set of emails."""
        self.emails = emails
        self.current_email_index = 0
        self.action_history = []
        self.steps_taken = 0
        self.done = False
        return self._get_observation()

    def _get_observation(self) -> Observation:
        current = self.emails[self.current_email_index] if self.emails else None
        return Observation(
            current_email=current,
            inbox=[e for e in self.emails if e.status not in [EmailStatus.ARCHIVED, EmailStatus.DELETED]],
            action_history=self.action_history,
            last_reward=0.0
        )

    def step(self, action: Action) -> Tuple[Observation, float, bool, Dict[str, Any]]:
        """Executes one action in the environment with loop protection."""
        self.steps_taken += 1
        
        if self.done or self.steps_taken >= self.max_steps:
            reason = "Max steps reached (loop protection)" if self.steps_taken >= self.max_steps else "Episode already done"
            return self._get_observation(), -1.0, True, {"reason": reason}

        reward_val, reason = self._apply_action(action)
        self.action_history.append(f"Step {self.steps_taken}: {action.type.value} on {action.email_id} -> {reason}")
        
        # Check success: all emails handled
        unhandled = [e for e in self.emails if e.status == EmailStatus.UNREAD]
        if not unhandled:
            self.done = True

        obs = self._get_observation()
        obs.last_reward = reward_val
        
        return obs, reward_val, self.done, {"reason": reason, "step": self.steps_taken}

    def _apply_action(self, action: Action) -> Tuple[float, str]:
        target_email = next((e for e in self.emails if e.id == action.email_id), None)
        
        if not target_email:
            return -0.5, "Target email not found"

        if action.type == ActionType.ARCHIVE:
            if target_email.category == EmailCategory.SPAM:
                target_email.status = EmailStatus.ARCHIVED
                return 1.0, "Correctly archived spam"
            elif target_email.category == EmailCategory.NORMAL:
                target_email.status = EmailStatus.ARCHIVED
                return 0.3, "Archived normal email"
            else:
                target_email.status = EmailStatus.ARCHIVED
                return -0.5, "Incorrectly archived important email"

        elif action.type == ActionType.REPLY:
            if not action.payload or len(action.payload) < 5:
                return -0.5, "Reply too short or empty"
            
            if target_email.category == EmailCategory.IMPORTANT:
                target_email.status = EmailStatus.REPLIED
                return 1.0, "Successful reply to important email"
            elif target_email.category == EmailCategory.SPAM:
                return -1.0, "Replied to spam (critical risk)"
            else:
                target_email.status = EmailStatus.REPLIED
                return 0.5, "Replied to normal email"

        elif action.type == ActionType.DELETE:
            if target_email.category == EmailCategory.SPAM:
                target_email.status = EmailStatus.DELETED
                return 1.0, "Correctly deleted spam"
            else:
                target_email.status = EmailStatus.DELETED
                return -0.5, "Incorrectly deleted non-spam email"

        elif action.type == ActionType.NEXT:
            self.current_email_index = (self.current_email_index + 1) % len(self.emails)
            return -0.1, "Navigated (small penalty for delay)"

        return -0.5, f"Unknown action: {action.type}"

    def state(self) -> Dict[str, Any]:
        """Returns the full internal state."""
        return {
            "emails": [e.dict() for e in self.emails],
            "history": self.action_history,
            "done": self.done,
            "steps": self.steps_taken
        }

@app.post("/reset")
async def reset(emails: List[Email] = Body(...)):
    global env_instance
    env_instance = EmailEnvironment()
    obs = env_instance.reset(emails)
    # Filter observation to only include fields in openenv.yaml
    return {
        "current_email": obs.current_email.dict() if obs.current_email else None,
        "inbox": [e.dict() for e in obs.inbox],
        "action_history": obs.action_history
    }

@app.post("/step")
async def step(action: Action = Body(...)):
    global env_instance
    if env_instance is None:
        raise HTTPException(status_code=400, detail="Environment not reset. Call /reset first.")
    
    obs, reward, done, info = env_instance.step(action)
    return {
        "observation": {
            "current_email": obs.current_email.dict() if obs.current_email else None,
            "inbox": [e.dict() for e in obs.inbox],
            "action_history": obs.action_history
        },
        "reward": reward,
        "done": done,
        "info": info
    }

@app.get("/state")
async def get_state():
    global env_instance
    if env_instance is None:
        return {"error": "Environment not initialized"}
    return env_instance.state()

@app.get("/health")
async def health():
    return {"status": "healthy", "port": 7860}
