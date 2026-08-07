import json
from mistralai.client import Mistral
from semantic.models import ConceptExtractionResult

class LLMConceptExtractor:
    SYSTEM_PROMPT = """You are a semantic concept extractor for a Text-to-SQL system.
Analyze the user's question and identify all underlying business concepts.
Return a JSON object matching the requested schema.
Be sure to distinguish between entities, metrics, dimensions, measures, filters, temporal elements, and statuses.
Crucially, you must separate 'source_phrase' (the exact words in the text) from 'normalized_concept' (the canonical semantic identity).
For example:
- "failed" payment -> source_phrase: "failed", normalized_concept: "payment_status", concept_type: "status_literal"
- "assigned" shipment -> source_phrase: "assigned", normalized_concept: "shipment_assignment"
- "occupied" capacity -> source_phrase: "occupied", normalized_concept: "occupied_capacity"
Do not invent concepts that aren't implied by the question. Preserve the original source phrase exactly as it appears.
    """

    def __init__(self, api_key: str, model: str = "mistral-large-latest"):
        self.client = Mistral(api_key=api_key)
        self.model = model
        
    def extract(self, question: str) -> ConceptExtractionResult:
        payload = {
            "question": question,
            "json_schema": ConceptExtractionResult.model_json_schema()
        }
        
        response = self.client.chat.complete(
            model=self.model,
            messages=[
                {"role": "system", "content": self.SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(payload)}
            ],
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Empty response from LLM")
            
        parsed = json.loads(content)
        return ConceptExtractionResult.model_validate(parsed)
