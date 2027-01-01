from ai.llm_client import generate_response

try:
    result = generate_response(
        "Reply with exactly: BriefReady AI connection successful!"
    )
    print("Groq response:", result)

except Exception as error:
    print("Error:", error)