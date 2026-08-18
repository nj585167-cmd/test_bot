import os
from pypdf import PdfReader

# Automatically create the 'data' folder if it doesn't exist
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)


all_texts = []

for filename in os.listdir(DATA_DIR):
    path = os.path.join(DATA_DIR, filename)

    if filename.endswith(".pdf"):
        reader = PdfReader(path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        all_texts.append(text)
        print("Read PDF:", filename)

    elif filename.endswith(".txt"):
        with open(path, "r", encoding="utf-8") as f:
            all_texts.append(f.read())
        print("Read TXT:", filename)

        #2) Chunk
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)

chunks = []
for text in all_texts:
    chunks.extend(splitter.split_text(text))


from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

# Wrap the model in LangChain's interface
embedder = HuggingFaceEmbeddings(model_name='all-MiniLM-L6-v2')

# Assuming 'chunks' is a list of strings defined earlier
vectorstore = Chroma.from_texts(
    texts=chunks,
    embedding=embedder,
    persist_directory="./agent_db"
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
print("Vector DB ready")


def rag_search_documents(question: str) -> str:
    """Search the user's own documents and notes to answer a question.
    Use this for anything about our course material, syllabus, class notes,
    or any topic the user says is 'in my documents'."""
    docs = retriever.invoke(question)
    if not docs:
        return "Nothing found in the documents."
    return "\n\n".join(d.page_content for d in docs)





