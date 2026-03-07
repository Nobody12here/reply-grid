from sentence_transformers import SentenceTransformer
import time

model = SentenceTransformer("all-MiniLM-L6-v2")
start_time = time.perf_counter()

text = "CUST is very hopeful in generating solar energy"
embedding = model.encode(text)
print(len(embedding))
print(embedding)
end_time = time.perf_counter()

# Calculate the duration
duration = end_time - start_time

print(f"Program finished in {duration:.4f} seconds")
