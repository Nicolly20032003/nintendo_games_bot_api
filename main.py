from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import uvicorn

app = FastAPI()

# Configuração de CORS para permitir que seu site acesse a API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Carregamento e Tratamento dos Dados
# Certifique-se de que o arquivo NintendoGames.csv está na mesma pasta
try:
    df = pd.read_csv("NintendoGames.csv")
    df['title_search'] = df['title'].str.lower().str.strip()
    print("✅ Base de dados carregada com sucesso!")
except Exception as e:
    print(f"❌ Erro ao carregar CSV: {e}")
    df = pd.DataFrame(columns=['title', 'date', 'platform', 'genres'])

# 2. Rota de Teste (Acesse http://127.0.0 para testar)
@app.get("/")
def home():
    return {
        "status": "API Nintendo Online",
        "total_registros": len(df),
        "autor": "Nicolly"
    }

# 3. Rota principal do Chatbot (Versão Corrigida)
@app.get("/pergunta")
def responder(texto: str = ""):
    if not texto:
        return {"resposta": "Por favor, digite o nome de um jogo!"}

    busca = texto.lower().strip()
    
    # SE SEGURANÇA: Se o DataFrame estiver vazio ou a coluna não existir, evita o crash
    if df.empty or 'title_search' not in df.columns:
        return {"resposta": "⚠️ Sistema temporariamente indisponível: a base de dados da Nintendo não foi carregada corretamente no servidor."}
    
    # Busca por termo contido no título (na=False evita erros com campos vazios no CSV)
    resultado = df[df['title_search'].str.contains(busca, na=False)]
    
    if not resultado.empty:
        jogo = resultado.iloc[0]
        
        # Extrai apenas o ano com segurança
        try:
            # Garante que tratamos o valor caso a data seja uma string bagunçada ou nula
            if pd.notna(jogo['date']) and str(jogo['date']).strip() != "":
                ano_dt = pd.to_datetime(jogo['date'], errors='coerce')
                ano = int(ano_dt.year) if pd.notna(ano_dt) else "N/A"
            else:
                ano = "N/A"
        except Exception:
            ano = "N/A"
            
        return {
            "resposta": f"🎬 {jogo['title']} ({ano}) | Plataforma: {jogo.get('platform', 'N/A')} | Gêneros: {jogo['genres']}"
        }
    
    return {"resposta": f"Infelizmente não encontrei nenhum jogo com o nome '{texto}' na base da Nintendo. Tente outro!"}

# Bloco para rodar direto no Mac/VS Code
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

    