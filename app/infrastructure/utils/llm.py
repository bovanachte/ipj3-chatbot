import subprocess

def generate_llm_answer(prompt: str):
    result = subprocess.run(
        ["ollama", "run", "gemma3:1b"],
        input=prompt.encode(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode())

    return result.stdout.decode().strip()
