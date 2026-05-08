from langchain_core.prompts import PromptTemplate
from langchain_ollama import OllamaLLM
import os

MODEL_NAME = os.environ.get("NYAYA_MODEL", "phi3")

def get_llm(max_tokens=350):
    # num_predict caps output length → much faster responses
    return OllamaLLM(model=MODEL_NAME, temperature=0.1, timeout=120, num_predict=max_tokens)

def query_llm(question: str, context: str, portal: str = "vakeel") -> str:
    llm = get_llm(max_tokens=350)
    if portal == "vakeel":
        prompt_template = PromptTemplate(
            input_variables=["context", "question"],
            template="""Legal AI. Answer based ONLY on the context. Be concise.
If not in context, say "Not found in uploaded documents."

CONTEXT:
{context}

QUESTION: {question}

ANSWER:"""
        )
    else:
        prompt_template = PromptTemplate(
            input_variables=["context", "question"],
            template="""Indian legal awareness assistant. Be concise.
State: 1) Exact law/section  2) What to do next  3) Which office/court  4) Deadlines
Simple language. End with: "Note: Consult a registered advocate for your case."

LAW:
{context}

PROBLEM: {question}

GUIDANCE:"""
        )
    chain = prompt_template | llm
    return chain.invoke({"context": context, "question": question}).strip()

def summarize_doc(text: str, portal: str = "vakeel") -> str:
    llm = get_llm(max_tokens=400)
    words = text.split()
    if len(words) > 2000:
        text = " ".join(words[:2000]) + "\n\n[Truncated]"
    if portal == "vakeel":
        prompt = f"""Summarize this legal document concisely:
- Document type & parties
- Key obligations & terms
- Important dates/deadlines
- Any risky clauses

DOCUMENT:
{text}

SUMMARY:"""
    else:
        prompt = f"""Summarize this Indian law simply:
- What it covers  - Who it protects  - Key rights  - How to use it

LAW:
{text}

SUMMARY:"""
    return llm.invoke(prompt).strip()

def draft_clause(clause_type: str, details: dict) -> str:
    llm = get_llm(max_tokens=500)
    template_path = os.path.join("clause_templates", f"{clause_type}.txt")
    if not os.path.exists(template_path):
        return f"Error: Template '{template_path}' not found."
    with open(template_path, "r", encoding="utf-8") as f:
        template_text = f.read()
    for key, value in details.items():
        template_text = template_text.replace(f"{{{key}}}", str(value))
    prompt = f"""Draft a concise professional Indian law clause.\n\nINSTRUCTIONS:\n{template_text}\n\nCLAUSE:"""
    return llm.invoke(prompt).strip()

if __name__ == "__main__":
    print(f"Testing model: {MODEL_NAME}")
    result = query_llm(
        question="What is RTI Act?",
        context="The Right to Information Act 2005 gives every Indian citizen the right to request information from any public authority.",
        portal="nagarik"
    )
    print("RESPONSE:", result)
