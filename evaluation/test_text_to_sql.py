from backend.ai.text_to_sql import TextToSQLEngine
import time
import json

MAX_RETRIES = 5
WAIT_SECONDS = 60

engine = TextToSQLEngine()

with open(r"evaluation\questions.json", "r",encoding="utf-8") as fp:
    questions = json.load(fp) 
 
for cat, q in questions.items():
  print(f"\n--- Category: {cat} ---")

  result = None
  for attempt in range(1, MAX_RETRIES + 1):
    try:
      result = engine.generate_sql(q)
      break  # Success, exit retry loop
    except Exception as e:
      err_msg = str(e).lower()
      status_code = getattr(e, "status_code", None)

      is_rate_limit = (
          status_code == 429
          or "429" in err_msg
          or "too many requests" in err_msg
          or "rate limit" in err_msg
      )

      if is_rate_limit and attempt < MAX_RETRIES:
        print(
            f"[429 Rate Limit] Attempt {attempt}/{MAX_RETRIES} failed for"
            f" '{cat}'. Waiting {WAIT_SECONDS} seconds..."
        )
        time.sleep(WAIT_SECONDS)
      else:
        print(f"[Error] Failed for '{cat}' on attempt {attempt}: {e}")
        break

  if result is not None:
    print("Question:", result.question)
    print("Prompt tokens:", result.prompt_tokens)
    print("Completion tokens:", result.completion_tokens)
    print("Total tokens:", result.total_tokens)
    print("Generated SQL:")
    print(result.sql)