# 🧠 Sobre o Projeto

Este projeto utiliza a arquitetura RAG (Retrieval-Augmented Generation) para responder perguntas com base em um arquivo `.csv`. A aplicação utiliza:

- **FastAPI** como backend web
- **Google Gemini (gemini-1.5-flash)** para geração de respostas
- **LangChain** para orquestração do RAG
- **FAISS** para vetorização e busca de documentos

---

## ✨ Funcionalidades

- 🔎 IA com busca contextual em base de dados csv
- 🌐 Responde sempre em português, com linguagem amigável e emojis

---

## 📦 Como rodar localmente

Siga os passos abaixo para executar a aplicação em sua máquina local:

1. **Clone o repositório:**

   ```bash
   git clone https://github.com/benjamimrodrigo/ia_embeddings.git
   cd ia_embeddings
   ```

2. **Instale as dependências:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Crie um arquivo `.env` na raiz do projeto com sua chave de API do Google Gemini e usuário e senha do BasicAuth:**

   ```env
   GOOGLE_API_KEY=sua_chave_gemini_aqui
   BASIC_AUTH_USER=seu_usuario_aqui
   BASIC_AUTH_PASS=sua_senha_aqui
   ```

4. **Execute a aplicação com o Uvicorn:**

   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **Acesse a API:**

   ```
   curl -X POST http://localhost:8000 \
        -H "Authorization: Basic {usuario:senha}" \
        -H "Content-Type: application/json" \
        -d '{"question":"Qual fruta mais azeda?"}'
   ```

---

## 🔧 Estrutura das Rotas

| Rota         | Método | Descrição                                     |
|--------------|--------|-----------------------------------------------|
| `/ask`       | POST   | Envia uma pergunta e retorna a resposta da IA |

---

## 🧪 Exemplo de uso

**Requisição via JavaScript:**

```js
$.ajax({
    url: "http://localhost:8000/ask",
    type: "POST",
    contentType: "application/json",
    data: JSON.stringify({ question: "Qual a fruta mais doce?" }),
    success: function(response) {
        console.log("Resposta da IA:", response.answer);
    },
    error: function(err) {
        alert("Erro ao consultar a IA!");
    }
});
```