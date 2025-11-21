import ollama

model_name = "gemma"

resp = ollama.chat(
    model=model_name,
    messages=[{"role": "user", "content": "Write a short poem about space."}],
)

print(resp["message"]["content"])
