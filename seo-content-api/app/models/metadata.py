from pydantic import BaseModel, ConfigDict, Field, model_validator

META_TITLE_MAX = 60
META_DESCRIPTION_MAX = 160


class MetadataRequest(BaseModel):
    article_title: str = Field(
        ...,
        min_length=3,
        description="Título del artículo original.",
    )
    main_keyword: str = Field(
        ...,
        min_length=2,
        description="Palabra clave principal que debe aparecer en los metadatos.",
    )
    article_excerpt: str = Field(
        ...,
        min_length=20,
        description="Resumen o extracto del artículo para dar contexto al generador.",
    )


class MetaTitle(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        ...,
        description=f"Texto del meta title optimizado para CTR (máximo {META_TITLE_MAX} caracteres).",
    )
    char_count: int = Field(
        ...,
        description="Número exacto de caracteres del meta title.",
    )

    @model_validator(mode="after")
    def enforce_max_length(self) -> "MetaTitle":
        self.text = self.text.strip()
        if len(self.text) > META_TITLE_MAX:
            self.text = self.text[:META_TITLE_MAX].rstrip()
        self.char_count = len(self.text)
        return self


class MetaDescription(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        ...,
        description=f"Texto de la meta description persuasiva (máximo {META_DESCRIPTION_MAX} caracteres).",
    )
    char_count: int = Field(
        ...,
        description="Número exacto de caracteres de la meta description.",
    )

    @model_validator(mode="after")
    def enforce_max_length(self) -> "MetaDescription":
        self.text = self.text.strip()
        if len(self.text) > META_DESCRIPTION_MAX:
            self.text = self.text[:META_DESCRIPTION_MAX].rstrip()
        self.char_count = len(self.text)
        return self


class MetadataResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    meta_titles: list[MetaTitle] = Field(
        ...,
        description="Entre 3 y 5 variantes de meta title optimizadas para CTR.",
    )
    meta_descriptions: list[MetaDescription] = Field(
        ...,
        description="Entre 3 y 5 variantes de meta description optimizadas para CTR.",
    )