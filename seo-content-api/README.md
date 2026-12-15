# SEO Content API con FastAPI y OpenAI (plantilla)

Plantilla del reto: API REST con FastAPI que integra el SDK de OpenAI para generar
contenido SEO (keywords, articulos, metadatos, FAQs con JSON-LD y resumenes para
redes sociales).

La estructura ya esta creada y la app arranca desde el principio (los endpoints
sin implementar responden 501 con un aviso). Busca los `TODO`:

- `app/models/*.py`: define los modelos Pydantic Request/Response de cada endpoint.
- `app/services/seo_service.py`: la funcion generica `_generate` con
  `chat.completions.parse` (salidas estructuradas) y las 5 funciones de negocio
  con sus prompts.

`app/config.py` (cliente OpenAI o AzureOpenAI segun entorno), `app/main.py` y
`app/routers/` ya estan cableados.

## Puesta en marcha

1. Crea y activa un entorno virtual e instala dependencias:

```bash
python -m venv .venv
source .venv/bin/activate   # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2. Crea un archivo `.env` en la raiz del proyecto (no lo subas a git). Dos opciones:

```
# Opcion A: Azure OpenAI (Azure for students: usa gpt-4o o gpt-4o-mini)
AZURE_OPENAI_API_KEY=tu_clave
AZURE_OPENAI_ENDPOINT=https://tu-recurso.openai.azure.com/
OPENAI_API_VERSION=2024-10-21
OPENAI_MODEL=gpt-4o-mini

# Opcion B: OpenAI directo
OPENAI_API_KEY=tu_clave
OPENAI_MODEL=gpt-4o-mini
```

3. Arranca la API y abre Swagger en http://127.0.0.1:8000/docs

```bash
uvicorn app.main:app --reload
```
