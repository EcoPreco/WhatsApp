# main.py
import os
import time
import sys
import pywhatkit as kit
from gtts import gTTS
from openrouter import OpenRouter
from assemblyai import Client, Audio
from config import (
    ASSEMBLYAI_TOKEN, OPENROUTER_API_KEY, OPENROUTER_MODEL, 
    SYSTEM_PROMPT, NUMERO_TESTE, AUDIO_TESTE_CAMINHO
)

# --- 0. CONFIGURAÇÃO GERAL ---

# Inicializa clientes de IA e Voz
assemblyai_client = Client(ASSEMBLYAI_TOKEN)
openrouter_client = OpenRouter(api_key=OPENROUTER_API_KEY)

# Armazenamento de contexto (Memória)
contexto_conversa = {}

# --- 1. FUNÇÕES DE IA E VOZ ---

def transcrever_audio_assemblyai(audio_caminho: str) -> str:
    """Converte áudio em texto usando AssemblyAI (Upload de arquivo local)."""
    if not os.path.exists(audio_caminho):
        return None # Arquivo não existe na simulação

    try:
        audio = Audio.from_path(audio_caminho)
        transcript = assemblyai_client.transcripts.create(
            audio, 
            config={"language_code": "pt"}
        )
        
        if transcript.status == "completed":
            return transcript.text or ""
        return None
            
    except Exception as e:
        print(f"Erro inesperado na transcrição: {e}")
        return None

def gerar_resposta_ia_openrouter(user_id: str, prompt: str) -> str:
    """Gera a resposta da IA e mantém o contexto."""
    
    if user_id not in contexto_conversa:
        contexto_conversa[user_id] = [
            {"role": "system", "content": SYSTEM_PROMPT},
        ]

    contexto_conversa[user_id].append({"role": "user", "content": prompt})
    
    try:
        completion = openrouter_client.chat.completions.create(
            model=OPENROUTER_MODEL,
            messages=contexto_conversa[user_id],
            temperature=0.7
        )
        
        resposta = completion.choices[0].message.content
        contexto_conversa[user_id].append({"role": "assistant", "content": resposta})
        
        # Limita o histórico
        max_mensagens = 21 
        if len(contexto_conversa[user_id]) > max_mensagens:
             contexto_conversa[user_id] = [contexto_conversa[user_id][0]] + contexto_conversa[user_id][-(max_mensagens-1):]
        
        return resposta
        
    except Exception as e:
        print(f"Erro na chamada da IA (OpenRouter): {e}")
        return "Desculpe, tive um problema ao processar sua solicitação com a inteligência artificial."

def gerar_audio_gtts(texto: str, caminho_saida: str) -> str:
    """Converte texto em áudio em MP3."""
    try:
        tts = gTTS(text=texto, lang='pt', slow=False) 
        tts.save(caminho_saida)
        return caminho_saida
    except Exception as e:
        print(f"Erro na conversão gTTS: {e}")
        return None

# --- 2. FUNÇÕES DE CONEXÃO E RESPOSTA DO WHATSAPP (PyWhatKit) ---

def enviar_mensagem_texto_pywhatkit(numero: str, texto: str):
    """Tenta enviar uma mensagem de texto usando pywhatkit. 
    Abre o navegador e requer escaneamento manual do QR Code."""
    
    print(f"\n[WHATSAPP ENVIAR] Tentando enviar mensagem para {numero}...")
    
    try:
        # A função sendwhatmsg_instantly tenta enviar sem agendamento.
        # Ele abre uma janela do navegador, aguarda 15 segundos para o QR Code ser escaneado, 
        # e tenta enviar a mensagem.
        kit.sendwhatmsg_instantly(
            numero, 
            texto, 
            wait_time=15, 
            tab_close=True
        )
        print("Aguardando o navegador abrir e a mensagem ser enviada (Verifique o QR Code!)")
        print("Você deve escanear o QR Code rapidamente.")

    except Exception as e:
        print(f"ERRO ao usar pywhatkit. A conexão via Selenium/navegador é difícil no Replit: {e}")
        print("Possíveis Soluções: 1. Usar uma API (recomendado) ou 2. Configurar o Selenium com display virtual no Replit (muito complexo).")

# A função de RECEBIMENTO de mensagens é o ponto de falha.
# Bibliotecas baseadas em web scraping não têm um método simples de 'on_message'. 
# Elas exigem um loop de monitoramento da tela, o que é inviável no Replit.

# --- 3. FUNÇÃO DE LOOP PRINCIPAL (SIMULAÇÃO) ---

def loop_principal_simulado():
    """
    Simula o recebimento de mensagens e demonstra a lógica IA/Voz.
    Você deve substituir este loop pela sua biblioteca de WhatsApp real.
    """
    
    print("\n========================================================")
    print("      BOT ATELIÊ INICIADO NO REPLIT - MODO SIMULADO       ")
    print("========================================================")
    print("O PyWhatKit deve abrir uma janela do navegador para escanear o QR Code e enviar o teste.")
    print("Se a janela do Replit travar, clique no link da nova aba que ele abrir!")
    print(f"\n--- TESTANDO ENVIO PARA: {NUMERO_TESTE} ---")
    
    user_test_id = NUMERO_TESTE # ID de teste

    # --- SIMULAÇÃO DE MENSAGEM DE TEXTO RECEBIDA (PERGUNTA 1) ---
    msg_recebida_1 = "Queria saber os preços de um vestido de festa sob medida com renda, por favor."
    
    print(f"\n[RECEBIDO TEXTO] Cliente: {msg_recebida_1}")
    
    # 1. Gera a resposta da IA
    resposta_texto_1 = gerar_resposta_ia_openrouter(user_test_id, msg_recebida_1)
    
    # 2. Gera o arquivo de áudio da resposta
    caminho_audio_1 = f"resposta_{user_test_id}_1.mp3"
    caminho_audio_1 = gerar_audio_gtts(resposta_texto_1, caminho_audio_1)
    
    print(f"\n[RESPOSTA IA TEXTO]: {resposta_texto_1}")
    if caminho_audio_1:
        print(f"[RESPOSTA IA ÁUDIO]: Áudio gerado em '{caminho_audio_1}'.")
        
    # 3. Tenta ENVIAR a resposta de TEXTO e o ÁUDIO via WhatsApp
    enviar_mensagem_texto_pywhatkit(user_test_id, resposta_texto_1)
    # ATENÇÃO: PyWhatKit não tem uma função simples para enviar áudio/mídia, 
    # apenas texto ou imagem com agendamento.
    
    # --- SIMULAÇÃO DE MENSAGEM DE ÁUDIO RECEBIDA (REQUER ARQUIVO LOCAL) ---
    print("\n--- TESTE DE RECEBIMENTO DE ÁUDIO (Simulação) ---")
    if AUDIO_TESTE_CAMINHO and os.path.exists(AUDIO_TESTE_CAMINHO):
        print(f"[RECEBIDO ÁUDIO] Cliente enviou áudio. Transcrevendo...")
        
        # 1. Transcreve
        prompt_ia_audio = transcrever_audio_assemblyai(AUDIO_TESTE_CAMINHO)
        
        if prompt_ia_audio:
            print(f"[TRANSCRITO]: {prompt_ia_audio}")
            
            # 2. Gera a resposta da IA (mantendo o contexto)
            resposta_texto_2 = gerar_resposta_ia_openrouter(user_test_id, prompt_ia_audio)
            
            # 3. Gera o arquivo de áudio da resposta
            caminho_audio_2 = f"resposta_{user_test_id}_2.mp3"
            caminho_audio_2 = gerar_audio_gtts(resposta_texto_2, caminho_audio_2)
            
            print(f"\n[RESPOSTA IA TEXTO]: {resposta_texto_2}")
            if caminho_audio_2:
                print(f"[RESPOSTA IA ÁUDIO]: Áudio gerado em '{caminho_audio_2}'.")
                
            # 4. Tenta ENVIAR
            enviar_mensagem_texto_pywhatkit(user_test_id, resposta_texto_2)
        else:
            print("SIMULAÇÃO DE ÁUDIO: Falha na transcrição.")
            
    else:
        print(f"ATENÇÃO: O teste de áudio foi pulado. Crie o arquivo '{AUDIO_TESTE_CAMINHO}' no Replit para testar.")

    # Limpeza dos arquivos gerados (opcional)
    if caminho_audio_1 and os.path.exists(caminho_audio_1): os.remove(caminho_audio_1)
    if 'caminho_audio_2' in locals() and os.path.exists(caminho_audio_2): os.remove(caminho_audio_2)


if __name__ == "__main__":
    # O PyWhatKit vai inicializar o navegador e você terá que escanear o QR Code
    # Para que o bot envie as mensagens de teste.
    loop_principal_simulado()