"""
app/services/groq_service.py — Groq/Llama API client.
Generates teaser (hook + 2 lines) and full YouTube scripts.
"""

import json
import httpx


class GroqServiceError(Exception):
    """Raised on all Groq failures. Message is safe to log, never expose to client."""
    pass


TEASER_PROMPT = """\
You are an expert YouTube script writer. Output ONLY valid JSON — no prose, no markdown, no backticks.

JSON shape:
{{"hook": "<one punchy, curiosity-driving opening sentence under 20 words>", "lines": ["<compelling sentence 2>", "<compelling sentence 3>"]}}

Topic: {topic}
Tone: {tone}
Niche: {niche}
Video duration: {duration_minutes} minutes

Rules:
- hook must create immediate curiosity or tension
- lines must flow naturally from the hook
- No generic openings like "In this video..." or "Today we're going to..."
- Respond ONLY with the JSON object"""


FULL_SCRIPT_PROMPT = """\
You are an expert YouTube script writer. Write a complete, professional YouTube script.

Video details:
- Topic: {topic}
- Tone: {tone}
- Niche: {niche}
- Duration: {duration_minutes} minutes (~{word_count} words)
- Hook style: {hook_style}
- CTA goal: {cta_goal}

Hook styles:
- question: Open with a provocative question
- stat: Open with a surprising statistic or fact
- bold_claim: Make a strong, controversial claim
- story: Open mid-story, in the action
- controversy: Challenge a common belief

CTA goals:
- subscribe: Ask viewers to subscribe for more content like this
- like: Ask for a like if they found this helpful
- comment: Ask a specific question to drive comments
- visit_link: Direct to a link in description
- buy_product: Promote a product/service naturally

Format the script with these exact section headers (in ALL CAPS with brackets):
[HOOK]
[INTRO]
[SECTION 1: <relevant title>]
[SECTION 2: <relevant title>]
[SECTION 3: <relevant title>]
(add more sections as needed for the duration)
[CTA]
[OUTRO]

Rules:
- Write exactly as it would be spoken — natural, conversational
- Each section should flow smoothly into the next
- Include brief stage directions in (parentheses) where helpful
- The hook must match the requested hook_style
- The CTA must match the cta_goal
- Hit the target word count closely
- No filler, no padding — every sentence earns its place"""


HOOK_STYLES = {
    "question": "provocative question hook",
    "stat": "surprising statistic hook",
    "bold_claim": "bold controversial claim hook",
    "story": "in-media-res story hook",
    "controversy": "challenging common belief hook",
}


class GroqService:
    def __init__(self, api_key: str, model: str) -> None:
        self._api_key = api_key
        self._model = model
        self._base_url = "https://api.groq.com/openai/v1/chat/completions"

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

    async def generate_teaser(
        self,
        topic: str,
        tone: str,
        duration_minutes: int,
        niche: str,
    ) -> dict:
        """Returns {"hook": str, "lines": [str, str]}. Raises GroqServiceError on failure."""
        prompt = TEASER_PROMPT.format(
            topic=topic,
            tone=tone,
            duration_minutes=duration_minutes,
            niche=niche,
        )
        payload = {
            "model": self._model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.75,
            "max_tokens": 256,
        }
        try:
            async with httpx.AsyncClient(timeout=30, verify=True) as client:
                r = await client.post(self._base_url, headers=self._headers(), json=payload)
                r.raise_for_status()
                data = r.json()
                raw = data["choices"][0]["message"]["content"]
                clean = (
                    raw.strip()
                    .removeprefix("```json")
                    .removeprefix("```")
                    .removesuffix("```")
                    .strip()
                )
                result = json.loads(clean)
                if "hook" not in result or "lines" not in result:
                    raise GroqServiceError("Teaser response missing required keys.")
                # Ensure exactly 2 lines
                lines = result["lines"][:2]
                while len(lines) < 2:
                    lines.append("")
                return {"hook": str(result["hook"]), "lines": lines}
        except json.JSONDecodeError as e:
            raise GroqServiceError(f"Teaser JSON parse failed: {type(e).__name__}") from e
        except httpx.HTTPStatusError as e:
            raise GroqServiceError(f"Groq HTTP error {e.response.status_code}") from e
        except httpx.TimeoutException as e:
            raise GroqServiceError("Groq request timed out") from e
        except GroqServiceError:
            raise
        except Exception as e:
            raise GroqServiceError(f"Groq unexpected error: {type(e).__name__}") from e

    async def generate_full_script(
        self,
        topic: str,
        tone: str,
        duration_minutes: int,
        niche: str,
        hook_style: str,
        cta_goal: str,
    ) -> dict:
        """Returns {"script": str, "word_count": int, "estimated_minutes": float}. Raises GroqServiceError on failure."""
        word_count = duration_minutes * 130
        prompt = FULL_SCRIPT_PROMPT.format(
            topic=topic,
            tone=tone,
            duration_minutes=duration_minutes,
            niche=niche,
            hook_style=HOOK_STYLES.get(hook_style, hook_style),
            cta_goal=cta_goal,
            word_count=word_count,
        )
        payload = {
            "model": self._model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.8,
            "max_tokens": 4096,
        }
        try:
            async with httpx.AsyncClient(timeout=60, verify=True) as client:
                r = await client.post(self._base_url, headers=self._headers(), json=payload)
                r.raise_for_status()
                data = r.json()
                script = data["choices"][0]["message"]["content"].strip()
                actual_words = len(script.split())
                estimated_min = round(actual_words / 130, 1)
                return {
                    "script": script,
                    "word_count": actual_words,
                    "estimated_minutes": estimated_min,
                }
        except httpx.HTTPStatusError as e:
            raise GroqServiceError(f"Groq HTTP error {e.response.status_code}") from e
        except httpx.TimeoutException as e:
            raise GroqServiceError("Groq request timed out") from e
        except Exception as e:
            raise GroqServiceError(f"Groq unexpected error: {type(e).__name__}") from e
