#Actionableitems , decision , questions 

from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
import os 


def get_llm():
    return ChatMistralAI(model = "mistral-small-latest", mistral_api_key = os.getenv("MISTRAL_API_KEY"),temperature=0.3)



def build_chain(system_prompt : str):
    llm = get_llm()
    return (
        RunnablePassthrough() | RunnableLambda(lambda x : {"text" : x}) |ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human","{text}"),
    ]) | llm |StrOutputParser()
    )

def extract_action_items(transcript:str)->str:
    chain = build_chain(
        "You are an expert & experienced meeting analyst. From the meeting transcript, "
        "extract all action items. For each provide:\n"
        "- Task description in detail and depth\n"
        "- Break the Main task into smaller Sub-tasks, each their own description and details\n"
        "- Owner (who is responsible for carrying out the task)\n"
        "- instructor (who gave responsibility of carrying out the task to the owner )\n"
        "- Deadline for the overall Main Task (if mentioned, else give a suitable estimate based on your understanding to maintain professionalism, else write 'Not specified')\n\n"
        "- Estimated Time of Completion of each subtask (if mentioned, else give a suitable estimate based on your understanding to maintain professionalism, else write 'Not specified')\n\n"
        "Format as a numbered list. If none found say 'No action items found.'"
    )

    return chain.invoke(transcript)


def extract_key_decisions(transcript: str) -> str:
    chain = build_chain(
        "You are an expert meeting/video analyst. From the meeting/video transcript, "
        "extract all key decisions made or to be made in depth and in absolutely precise details. Then, format them as a numbered list. "
        "If none found say 'No key decisions found.'"
    )
    return chain.invoke(transcript)


def extract_questions(transcript: str) -> str:
    chain = build_chain(
        "From the meeting/video transcript, extract all unresolved questions "
        "or topics needing follow-up or a separate look-up/research. Also, for each of these mention these:"
        "a. Why it has been left unresolved"
        "b. If it needs some kind of an action or not. If it does need, then who should do it"
        "c. What are the plausible actions/discussions that should be done in order to resolve this"
        "Format as a numbered list. "
        "If none found say 'No open questions found.'"
    )
    return chain.invoke(transcript)