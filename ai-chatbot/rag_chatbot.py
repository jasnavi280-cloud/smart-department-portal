from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaLLM

# Load PDF
pdf_path = "documents/IT departmenttt.pdf"

loader = PyPDFLoader(pdf_path)
documents = loader.load()

# Split PDF into smaller chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

chunks = text_splitter.split_documents(documents)

# Create embeddings
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Create FAISS vector database
vectorstore = FAISS.from_documents(chunks, embeddings)

# Save vector database
vectorstore.save_local("vectorstore")
# Connect Ollama AI Model
llm = OllamaLLM(
    model="qwen2.5:1.5b"
)

print("Ollama AI Model Connected Successfully!")

print("RAG Setup Completed Successfully!")
print("Total Chunks:", len(chunks))
def get_answer(question):

    results = vectorstore.similarity_search(question, k=3)

    context = "\n\n".join(
        [result.page_content for result in results]
    )

    prompt = f"""
    You are an AI assistant for the Information Technology Department.
    Answer the student's question using only the information below.

    If the answer is not available, say:
    Sorry, this information is not available in the department document.

    Context:
    {context}

    Student Question:
    {question}

    Answer:
    """

    answer = llm.invoke(prompt)
    return answer


if __name__ == "__main__":

    while True:
        question = input("\nYou: ")

        if question.lower() == "exit":
            print("Chatbot closed!")
            break

        answer = get_answer(question)

        print("\nAI Chatbot Answer:")
        print(answer)