"""Modelos del endpoint de extraccion de FAQs con esquema JSON-LD."""

from pydantic import BaseModel, Field, ConfigDict


class FAQRequest(BaseModel):
    article_content: str = Field(
        ...,
        min_length=50,
        description="Contenido completo o extracto del artículo del que extraer las FAQs.",
    )
    max_questions: int = Field(
        default=5,
        ge=1,
        le=10,
        description="Número máximo de preguntas frecuentes a generar (entre 1 y 10).",
    )


class FAQ(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str = Field(
        ...,
        description="Pregunta relevante y natural basada en el contenido del artículo.",
    )
    answer: str = Field(
        ...,
        description="Respuesta concisa y útil de entre 50 y 150 palabras.",
    )


class FAQExtractionResult(BaseModel):
    """Modelo auxiliar para la salida estructurada del LLM antes de construir el JSON-LD."""

    model_config = ConfigDict(extra="forbid")

    faqs: list[FAQ] = Field(
        ...,
        description="Lista de preguntas frecuentes extraídas del artículo.",
    )


class FAQResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    faqs: list[FAQ] = Field(
        ...,
        description="Lista de preguntas y respuestas frecuentes validadas.",
    )
    json_ld_schema: str = Field(
        ...,
        description="Esquema JSON-LD FAQPage serializado como string válido para rich snippets.",
    )