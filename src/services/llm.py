import json
from typing import Protocol, Any
from mistralai.client import Mistral

class LLMProvider(Protocol):
    def generate_table_description(self, prompt_template: str, metadata: dict[str, Any]) -> dict[str, Any]:
        ...

class MistralProvider:
    def __init__(self, api_key: str, model: str = "mistral-large-latest"):
        self.client = Mistral(api_key=api_key)
        self.model = model
        
    def generate_table_description(self, prompt_template: str, metadata: dict[str, Any]) -> dict[str, Any]:
        prompt = prompt_template.replace("{table_metadata_json}", json.dumps(metadata, indent=2))
        
        response = self.client.chat.complete(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a database documentation expert. You output only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Empty response from LLM")
            
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            raise ValueError(f"LLM did not return valid JSON. Response: {content}") from e
