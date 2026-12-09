
import os
import json
import asyncio
from typing import Optional, Type

from groq import Groq
from pydantic import BaseModel
from deepeval.models import DeepEvalBaseLLM




def make_groq_schema_compatible(schema):
    """
    Recursively make a Pydantic JSON schema compatible
    with Groq strict JSON schema mode.
    """

    if isinstance(schema, dict):

        # Strict mode requires every object to disallow
        # properties that are not explicitly defined.
        if schema.get("type") == "object" or "properties" in schema:
            schema["additionalProperties"] = False

            properties = schema.get("properties", {})

            # Strict mode requires every property to be required.
            if properties:
                schema["required"] = list(properties.keys())

        # Recursively process nested objects, arrays,
        # definitions, and referenced schema structures.
        for key, value in schema.items():
            if isinstance(value, (dict, list)):
                schema[key] = make_groq_schema_compatible(value)

    elif isinstance(schema, list):
        schema = [
            make_groq_schema_compatible(item)
            for item in schema
        ]

    return schema



class GroqJudge(DeepEvalBaseLLM):
    def __init__(
        self,
        model: str = "openai/gpt-oss-20b",
        api_key: Optional[str] = None,
    ):
        self.model = model
        self.api_key = api_key or os.getenv("GROQ_API_KEY")

        if not self.api_key:
            raise ValueError(
                "GROQ_API_KEY is missing. Add it to your .env file."
            )

        self.client = Groq(api_key=self.api_key)

    def load_model(self):
        return self.client

    def get_model_name(self) -> str:
        return self.model

    def get_model(self):
        return self.client

    def generate(
        self,
        prompt: str,
        schema: Optional[Type[BaseModel]] = None,
    ):
        messages = [
            {
                "role": "user",
                "content": prompt,
            }
        ]

        request_params = {
            "model": self.model,
            "messages": messages,
            "temperature": 0,
            "max_completion_tokens": 4096,
        }

        # DeepEval may request structured output using a Pydantic schema.
        if schema is not None:
            json_schema = make_groq_schema_compatible(schema.model_json_schema())

            request_params["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": schema.__name__,
                    "strict": True,
                    "schema": json_schema,
                },
            }

        response = self.client.chat.completions.create(
            **request_params
        )

        output = response.choices[0].message.content

        if not output:
            raise ValueError("Groq returned an empty response.")

        # Return a Pydantic object when DeepEval provides a schema.
        if schema is not None:
            parsed_output = json.loads(output)
            return schema(**parsed_output)

        return output

    async def a_generate(
        self,
        prompt: str,
        schema: Optional[Type[BaseModel]] = None,
    ):
        return await asyncio.to_thread(
            self.generate,
            prompt,
            schema,
        )
