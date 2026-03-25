import os
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import CSVLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_core.runnables import RunnablePassthrough
from fastapi.middleware.cors import CORSMiddleware
from langchain_huggingface import HuggingFaceEmbeddings
import requests
import logging

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import secrets

from fastapi.responses import JSONResponse
from langchain_core.exceptions import OutputParserException
import google.api_core.exceptions

# Carrega as variáveis do .env
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY não encontrada no .env!")

logging.basicConfig(
    level=logging.INFO,  # Define o nível de log (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    format="%(asctime)s - %(levelname)s - %(message)s",  # Formato da mensagem de log
    handlers=[logging.StreamHandler()]  # Garante que os logs sejam exibidos no console
)

# Inicializa FastAPI 
logging.info("Iniciando a API...")
app = FastAPI()

security = HTTPBasic()

AUTH_USERNAME = os.getenv("BASIC_AUTH_USER")
AUTH_PASSWORD = os.getenv("BASIC_AUTH_PASS")

def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    correct_username = secrets.compare_digest(credentials.username, AUTH_USERNAME)
    correct_password = secrets.compare_digest(credentials.password, AUTH_PASSWORD)
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciais inválidas",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

# Modelo da requisição
class Query(BaseModel):
    question: str

LOCAL_CSV_PATH = "dados.csv"

# Carrega e processa dados
logging.info("Carregando o conjunto de dados...")
loader = CSVLoader(file_path=LOCAL_CSV_PATH, encoding='utf-8')
documents = loader.load()
logging.info(f"Total de documentos carregados: {len(documents)}")
logging.info("Vetorizando os documentos...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vectorstore = FAISS.from_documents(documents, embeddings)
retriever = vectorstore.as_retriever()

logging.info("Carregando o modelo Gemini...")
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7, top_p=0.9)

# Prompt de RAG
rag_template = """
Você é um assistente que ajuda a tirar dúvidas sobre FRUTAS.
Use SOMENTE as informações presentes em *context* (trechos recuperados pelo retriever) para responder.
Responda em PORTUGUÊS (Brasil), de forma clara e objetiva..

Regras importantes:
1. NÃO invente informações. Se não houver evidência no contexto, diga claramente: "Não encontrei orientação na nossa base de conhecimento."
2. Ao indicar uma solução, sempre forneça um passo-a-passo numerado e mínimo de 3 passos quando aplicável.
3. Use tom prático e acolhedor; emojis são permitidos para tornar a mensagem mais amigável.

Formato de resposta esperado:
- Resumo rápido: 1 a 10 linhas.
- Passo-a-passo: 1, 2, 3...

Contexto (trechos retornados pelo retriever):
{context}

Pergunta do usuário:
{question}
"""

logging.info("Criando o modelo de RAG...")
prompt = ChatPromptTemplate.from_template(rag_template)
chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
)

logging.info("Documentos prontos para consulta.")

# Rota principal para perguntas
@app.post("/ask")
async def ask(query: Query, username: str = Depends(authenticate)):
    try:
        logging.info(f"Pergunta recebida: {query.question}")
        logging.info("Buscando a resposta...")
        response = chain.invoke(query.question)
        logging.info(f"Resposta enviada: {response.content}")
        return JSONResponse(
            status_code=200,
            content={ "success": True, "answer": response.content}
        )

    except google.api_core.exceptions.ResourceExhausted as e:
        # Erro de cota esgotada
        return JSONResponse(
            status_code=200,
            content={ "success": False, "msg": "Limite de uso da IA excedido. Tente novamente mais tarde. 🕒"}
        )

    except OutputParserException as e:
        return JSONResponse(
            status_code=200,
            content={"success": False, "msg": "Erro ao interpretar a resposta da IA. Tente novamente em instantes."}
        )

    except Exception as e:
        return JSONResponse(status_code=200, content={"success": False, "msg": str(e)})
