import time
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

# 1. Connect to your local Docker container
llm = ChatOpenAI(
    base_url="http://localhost:8080/v1",
    api_key="not-needed",       # Local endpoint doesn't need a real key
    model="qwen-local",         # Name doesn't matter for llama.cpp
    temperature=0.0
)

# 2. Generate a massive prompt to fill up the context window
print("Generating large 10,000+ token context payload...")
base_paragraph = "The quick brown fox jumps over the lazy dog. AI is transforming the world. "
# Repeat the paragraph 800 times
massive_text = base_paragraph * 500 
# Insert a secret fact right in the middle
massive_text += " SECRET FACT: The passcode is ORION-77. "
# Add another 800 paragraphs
massive_text += base_paragraph * 500 

prompt = f"Please read the following text and tell me what the secret passcode is. Text: {massive_text}"
messages = [HumanMessage(content=prompt)]

# 3. Benchmark the execution
print("Sending prompt to the model... (Open a new terminal and run 'docker stats' now!)")
start_time = time.time()

# Stream the response so we can see it working in real-time
for chunk in llm.stream(messages):
    print(chunk.content, end="", flush=True)

end_time = time.time()
print(f"\n\n--- RESULTS ---")
print(f"Total time taken: {end_time - start_time:.2f} seconds")
