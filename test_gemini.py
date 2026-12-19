from backend.rag.generation.llm_service import get_llm

llm = get_llm()

response = llm.invoke("Reply with exactly: Gemini connection successful.")

print(response.content)