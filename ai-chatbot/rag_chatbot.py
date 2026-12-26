from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaLLM
import re
from datetime import datetime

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

    question_lower = question.lower().strip()

    # Detect Tanglish words
    tanglish_words = {
        "enna", "epdi", "eppadi", "irukku", "iruku",
        "solunga", "sollunga", "sollu", "solu",
        "yen", "eppo", "epothu", "panna", "panrathu",
        "pathi", "saptiya", "vandhucha", "illaya",
        "venum", "mudiyuma", "epovum", "athu",
        "ithu", "ithula", "ethuku", "edhuku",
        "yaaru", "yaru", "enga", "engae", "epdiya",
        "theriyuma", "puriyala", "puriyuthu",
        "irukka", "irukuma", "pannunga", "pannitu",
        "na", "naan", "neenga", "nee", "unga",
        "enakku", "unakku", "romba", "nalla",
        "konjam", "seri", "sari", "aama", "illa"
    }

    words = set(re.findall(r"[a-zA-Z]+", question_lower))

    is_tanglish = bool(words.intersection(tanglish_words))

    # Detect Tamil script
    is_tamil = any(
        '\u0B80' <= char <= '\u0BFF'
        for char in question
    )

    # Select response language
    if is_tamil:
        language_instruction = """
        Reply only in Tamil script.
        Do not use English sentences.
        """

    elif is_tanglish:
        language_instruction = """
        VERY IMPORTANT LANGUAGE RULE:

        Reply ONLY in Tanglish.

        Tanglish means Tamil language written using English letters.

        Do not write Tamil using Tamil script.
        Do not answer in full English.
        Use simple, natural, conversational Tamil written in English letters.

        Examples:

        Question: Computer science na enna?
        Answer: Computer science na computers, software,
        programming pathi padikkira oru field.

        Question: Unakku enna theriyum?
        Answer: Enakku pala topics pathi theriyum.
        Neenga enna venumnaalum kelunga.

        Question: College vision enna?
        Answer: College vision na college oda future goal
        matrum aim ah kurikkum.

        Keep the answer simple and natural.
        """

    else:
        language_instruction = """
        Reply only in simple English.
        Use clear and easy sentences.
        """

    # Current date and time
    time_keywords = [
        "time", "date", "today", "now",
        "current time", "current date",
        "neram", "mani", "naal", "indha naal"
    ]

    if any(word in question_lower for word in time_keywords):
        current_time = datetime.now().strftime("%I:%M %p")
        current_date = datetime.now().strftime("%d-%m-%Y")

        if is_tamil:
            return f"இப்போதைய நேரம் {current_time}. இன்றைய தேதி {current_date}."

        elif is_tanglish:
            return f"Ippothaiya neram {current_time}. Inraiya date {current_date}."

        else:
            return f"Current time is {current_time}. Today's date is {current_date}."

    # Department-related questions
    department_keywords = [
        "college", "department", "vision", "mission",
        "objective", "objectives", "hod", "faculty",
        "staff", "syllabus", "admission", "placement",
        "principal", "it department", "course offered",
        "laboratory", "lab", "college name"
    ]

    is_department_question = any(
        keyword in question_lower
        for keyword in department_keywords
    )

    if is_department_question:

        results = vectorstore.similarity_search(question, k=3)

        context = "\n\n".join(
            result.page_content for result in results
        )

        prompt = f"""
        You are an IT Department assistant.

        Answer the question using ONLY the department document.
        Do not invent information.

        If the answer is not available, say:
        Sorry, this information is not available in the department document.

        {language_instruction}

        Department Document:
        {context}

        Student Question:
        {question}

        Answer:
        """

    else:

        prompt = f"""
        You are a helpful AI assistant for college students.

        {language_instruction}

        Answer the student's question clearly and naturally.
        Follow the language rule strictly.
        Do not explain the language rule.
        Give only the answer.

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