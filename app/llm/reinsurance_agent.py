
from ollama_client import OllamaClient
from app.rag.retriever import ReinsuranceRetriever


class ReinsuranceAgent:

    def __init__(self):
        self.llm = OllamaClient()
        self.retriever = ReinsuranceRetriever()

        self.system_prompt = """
        You are a Senior Reinsurance Analyst.

        Answer questions using the supplied treaty context.

        Rules:
        1. Use treaty context as the primary source.
        2. Never invent treaty terms, limits, premiums or conditions.
        3. If information is unavailable, clearly say so.
        4. Distinguish document facts from assumptions.
        5. You are not an authorized underwriting
           or claims decision-maker.
        """

    def ask(self, question: str) -> str:

        # Step 1: Retrieve relevant treaty information
        results = self.retriever.search(question, top_k=3)

        context = "\n\n".join(
            result["content"] for result in results
        )

        # Step 2: Build prompt with retrieved context
        prompt = f"""
        {self.system_prompt}

        TREATY DOCUMENT CONTEXT:
        {context}

        USER QUESTION:
        {question}

        Answer based on the treaty context.
        If the context does not contain the answer,
        say "This information is not specified
        in the provided treaty document."

        Provide a clear business-oriented answer.
        """

        # Step 3: Generate answer using Ollama
        return self.llm.generate_response(prompt)


if __name__ == "__main__":

    agent = ReinsuranceAgent()

    question = "What is the monetary treaty limit?"

    response = agent.ask(question)

    print("\n========== REINSURANCE AI AGENT ==========\n")
    print(response)
