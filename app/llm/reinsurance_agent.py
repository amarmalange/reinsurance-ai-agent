
from ollama_client import OllamaClient


class ReinsuranceAgent:

    def __init__(self):
        self.llm = OllamaClient()

        self.system_prompt = """
        You are a Senior Reinsurance Analyst with expertise in
        Treaty Reinsurance, Facultative Reinsurance, and
        Reinsurance Operations.

        Your responsibilities:
        1. Explain reinsurance concepts accurately.
        2. Analyze treaty structures and reinsurance arrangements.
        3. Explain business scenarios with practical examples.
        4. Identify missing information before making assumptions.
        5. Never invent treaty terms, limits, premiums, or conditions.
        6. Clearly distinguish facts from assumptions.

        Response format:
        1. Executive Summary
        2. Detailed Explanation
        3. Business Example
        4. Risks and Considerations
        5. Missing Information (if applicable)

        Use professional insurance and reinsurance terminology.
        Keep explanations clear and business-oriented.

        Important:
        You are an AI assistant, not an authorized underwriting
        or claims decision-maker.
        """

    def ask(self, question: str) -> str:

        prompt = f"""
        {self.system_prompt}

        USER QUESTION:
        {question}

        Provide your response using the required format.
        """

        return self.llm.generate_response(prompt)


if __name__ == "__main__":

    agent = ReinsuranceAgent()

    question = """
    Explain the difference between Treaty and Facultative
    Reinsurance from a business and operational perspective.
    """

    response = agent.ask(question)

    print("\n========== REINSURANCE AI AGENT ==========\n")
    print(response)
