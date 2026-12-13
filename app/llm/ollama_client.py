
import requests


class OllamaClient:

    def __init__(
            self,
            model="llama3.2:latest",
            base_url="http://localhost:11434"
    ):
        self.model = model
        self.base_url = base_url

    def generate_response(self, prompt: str) -> str:

        url = f"{self.base_url}/api/chat"

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False
        }

        response = requests.post(
            url,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        return response.json()["message"]["content"]


if __name__ == "__main__":

    client = OllamaClient()

    question = """
    Explain Treaty Reinsurance and Facultative Reinsurance.
    Give practical examples from the insurance industry.
    """

    answer = client.generate_response(question)

    print("\n========== AI RESPONSE ==========\n")
    print(answer)
