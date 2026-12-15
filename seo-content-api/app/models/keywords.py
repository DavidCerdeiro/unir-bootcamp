from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class KeywordRequest(BaseModel):
    topic: str = Field(
        ...,
        min_length=2,
        description="Tema principal sobre el que generar las palabras clave.",
    )
    industry: str = Field(
        default="General",
        min_length=2,
        description="Sector o industria objetivo (ej. SaaS, salud, finanzas, e-commerce).",
    )
    language: str = Field(
        default="es",
        min_length=2,
        description="Idioma de las keywords generadas (ej. es, en, español).",
    )


class KeywordIntent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    keyword: str = Field(
        ...,
        description="Palabra clave clasificada.",
    )
    intent: Literal["informacional", "transaccional"] = Field(
        ...,
        description="Intención de búsqueda asociada a la keyword.",
    )


class KeywordResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    seed_keywords: list[str] = Field(
        ...,
        description="Palabras clave semilla principales y de alto volumen.",
    )
    long_tail_keywords: list[str] = Field(
        ...,
        description="Variantes long-tail más específicas y con menor competencia.",
    )
    questions: list[str] = Field(
        ...,
        description="Preguntas frecuentes que buscan los usuarios sobre el tema.",
    )
    intent_classification: list[KeywordIntent] = Field(
        ...,
        description="Clasificación de intención (informacional o transaccional) por keyword.",
    )