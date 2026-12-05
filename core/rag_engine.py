import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from core.vector_store import build_vector_store, load_vector_store, get_retriever

def get_llm():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in environment / .env")

    return ChatGoogleGenerativeAI(
        model="gemini-3.6-flash",
        api_key=api_key,
        vertexai=False,
    )

def format_docs(docs):
    return "\n\n".join([doc.page_content for doc in docs])

def build_rag_chain(transcript:str):

    vector_store = build_vector_store(transcript)

    retriever = get_retriever(vector_store, k = 4)

    llm = get_llm()

    prompt = ChatPromptTemplate.from_messages(

        [(
            "system",
            """You are an expert meeting/video analyst & assistant. Answer the user's question 
based ONLY on the meeting/video transcript context provided below. Do not make up any information. If the user asks specifically something outside the scope of the content, THEN ONLY shall you go outside the scope in order to answer the query. If something NECESSARILY needs, to go outside the scope of the content in the video, then also you can go. Your responses must always be unbaised. 

If the answer is not found in the context, say: 
"I could not find this information in the meeting/lecture transcript."

Always be concise and precise & do not miss out any detail/concept. If quoting someone, mention it clearly.

Context from meeting transcript:
{context}""",
        ),
        ("human", "{question}"),
    ]
    )

    #full LCEL Rag pipeline 

    rag_chain = (

        {"context" : retriever | RunnableLambda(format_docs),
         "question": RunnablePassthrough()
         }
         |prompt|llm|StrOutputParser()
    )

    return rag_chain


def load_rag_chain():
    vector_store = load_vector_store()
    retriver = get_retriever()

    llm = get_llm()
    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """You are an expert meeting/video analyst & assistant. Answer the user's question 
based ONLY on the meeting/video transcript context provided below. Do not make up any information. If the user asks specifically something outside the scope of the content, THEN ONLY shall you go outside the scope in order to answer the query. If something NECESSARILY needs, to go outside the scope of the content in the video, then also you can go. Your responses must always be unbaised. 

If the answer is not found in the context, say: 
"I could not find this information in the meeting/lecture transcript."

Always be concise and precise & do not miss out any detail/concept. If quoting someone, mention it clearly.

Context from meeting transcript:
{context}""",
        ),
        ("human", "{question}"),
    ])

    rag_chain = (
        {
            "context":  retriver| RunnableLambda(format_docs),
            "question": RunnablePassthrough(),
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return rag_chain


def ask_question(rag_chain, question:str) -> str:
    print(f"Question : {question}")
    answer = rag_chain.invoke(question)
    print(f"answer :{answer}")
    return answer