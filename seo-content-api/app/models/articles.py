"""Modelos del endpoint de generacion de articulos SEO."""

from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

class ArticleRequest(BaseModel):
    main_keyword: str = Field(
        ...,
        min_length=2,
        description="Palabra clave principal en torno a la cual se optimizará el artículo.",
    )
    secondary_keywords: list[str] = Field(
        default_factory=list,
        description="Lista de palabras clave secundarias para integrar de forma natural.",
    )
    word_count: int = Field(
        default=1000,
        ge=300,
        le=5000,
        description="Longitud aproximada deseada del artículo en palabras.",
    )
    tone: str = Field(
        default="profesional",
        min_length=2,
        description="Tono de redacción (ej. profesional, cercano, técnico, persuasivo).",
    )


class ArticleSection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    heading_level: Literal["H2", "H3"] = Field(
        ...,
        description="Nivel jerárquico del encabezado SEO (H2 o H3).",
    )
    title: str = Field(
        ...,
        description="Título de la sección optimizado para SEO.",
    )
    content: str = Field(
        ...,
        description="Contenido desarrollado de la sección con integración natural de keywords.",
    )


class ArticleResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(
        ...,
        description="Título principal del artículo (H1) que incluye la keyword principal.",
    )
    sections: list[ArticleSection] = Field(
        ...,
        description="Secciones estructuradas del artículo con encabezados H2 y H3.",
    )
    keyword_density: float = Field(
        ...,
        description="Porcentaje estimado de densidad de la keyword principal en el texto (ej. 1.5).",
    )
    call_to_actions: list[str] = Field(
        ...,
        description="Llamadas a la acción (CTAs) relevantes y coherentes con el contenido.",
    )