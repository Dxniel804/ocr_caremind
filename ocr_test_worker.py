# ocr_test_worker.py (Novo arquivo)
import supabase
import pytesseract
import cv2
import requests
import numpy as np
# ... (outras importações necessárias)

# 🛑 CONFIGURAÇÃO SUPABASE LOCAL:
# NÃO COMPROMETA A CHAVE DE SERVIÇO! Use variáveis de ambiente (.env)
SUPABASE_URL = "SUA_URL_AQUI"
SUPABASE_KEY_SERVICE_ROLE = "SUA_SERVICE_ROLE_KEY_AQUI" # Chave Secreta!
supabase_client = supabase.create_client(SUPABASE_URL, SUPABASE_KEY_SERVICE_ROLE)

# 🛑 CONFIGURAÇÃO TESSERACT (Mantenha o caminho local)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


def get_image_from_url(url):
    # (Função de download da imagem via requests, como no guia anterior)
    response = requests.get(url, stream=True)
    if response.status_code != 200:
        return None
    image_array = np.asarray(bytearray(response.content), dtype="uint8")
    return cv2.imdecode(image_array, cv2.IMREAD_COLOR)

def ocr_core_and_update(job_id: str, image_url: str):
    """Executa o OCR e atualiza o DB Supabase."""
    
    # 1. Atualiza o status para PROCESSANDO
    supabase_client.table('ocr_jobs').update({'status': 'PROCESSANDO'}).eq('id', job_id).execute()
    
    img = get_image_from_url(image_url)

    if img is None:
        supabase_client.table('ocr_jobs').update({'status': 'FALHA', 'result_json': {'erro': 'Imagem não pôde ser baixada ou não existe.'}}).eq('id', job_id).execute()
        return

    # 2. Processamento (Seu código de OCR)
    # ... (Seu código de pré-processamento) ...
    raw_text = pytesseract.image_to_string(img, lang='por')

    # 3. Estruturar Resultado
    result_data = {"raw_text": raw_text, "status_ocr": "Sucesso"}
    
    # 4. Atualiza o status para CONCLUIDO
    supabase_client.table('ocr_jobs').update({
        'status': 'CONCLUIDO', 
        'result_json': result_data
    }).eq('id', job_id).execute()
    
    print(f"Job {job_id} concluído com sucesso!")


# =================================================================
# EXECUÇÃO LOCAL (Simulando o recebimento do trabalho)
# =================================================================
if __name__ == "__main__":
    # 🛑 PASSO DE TESTE MANUAL: 
    # 1. Faça um upload de teste via Next.js (Passo 2).
    # 2. Copie o Job ID e a URL gerados pelo Next.js/Supabase.
    
    TEST_JOB_ID = "ID_DO_JOB_COPIADO_DO_DB_AQUI" 
    TEST_IMAGE_URL = "URL_PUBLICA_DA_IMAGEM_NO_STORAGE_AQUI"
    
    ocr_core_and_update(TEST_JOB_ID, TEST_IMAGE_URL)