import csv
import requests
from bs4 import BeautifulSoup
import logging
from typing import Optional, Any, Dict, List
import os
import re

logging.basicConfig(
    filename="debug.log",
    encoding="utf-8",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s no arquivo %(filename)s e função %(funcName)s na linha %(lineno)d: %(message)s",
)

# Teste de URL incorreta para verificar o tratamento de erros:
# url: str = "http://books.toscrape.com/erro-teste"

url: str = "http://books.toscrape.com/"

def extrair_url(url: str) -> Optional[str]:
    """
    FASE 2 - Assessment

    A execução desta função e todas as suas sequencias de sucesso 
    são disparadas pelo bloco 'if __name__ == "__main__"', 
    uma boa prática que aprendi em aula para garantir que o script só rode 
    quando executado diretamente.

    Essa função acessa o site da livraria e verifica se a conexão deu certo (status 200).
    Se estiver tudo ok, ela retorna o conteúdo da página para a gente usar depois.
    
    Decidi usar o "logging" e o "Optional", conceitos que vimos em aula, para deixar
    o código mais robusto. O logging ajuda a rastrear o que acontece no programa
    sem encher a tela de mensagens, e o Optional deixa claro que a função pode
    retornar o conteúdo (string) ou nada (None) caso algo dê errado.

    Citação de IA: Para o Exercício 7, o Gemini me orientou sobre o uso
    do atributo "status_code", que eu não me recordava, permitindo que eu 
    criasse a lógica de validação da conexão.

    """
    try:
        logging.info(f"Iniciando o processo de captura da url: {url}")
        resposta = requests.get(url)
        if resposta.status_code == 200:
            print(f"Conexão bem-sucedida com a url: {url}")
            logging.info(f"Sucesso ao acessar a url: {url}")
            return resposta.text
        else:
            print(f"Erro ao tentar acessar a url: {url} - Status code: {resposta.status_code}")
            logging.error(f"Erro ao tentar acessar a url: {url} - Status code: {resposta.status_code}")
            return None
    except requests.exceptions.RequestException as erro:
        print(f"Erro crítico ao acessar a url: {url}")
        logging.error(f"Erro ao acessar a url: {url} - {erro}")
        return None

def tratamento_html(html: str, url: str) -> None:
    """
    FASE 3 e 4 - Assessment

    Essa função recebe o conteúdo HTML da página e a URL, e é responsável por
    processar esse conteúdo para extrair as informações que queremos. 
    
    A função utiliza o BeautifulSoup para localizar todos os livros na página
    através da tag 'article' e classe 'product_pod'. Para cada item encontrado,
    extrai o título completo (via atributo 'title') e o preço, armazenando-os 
    em uma lista de dicionários.

    """
    logging.info("Iniciando o parsing do HTML com BeautifulSoup")
    soup = BeautifulSoup(html, "html.parser")
    titulo = soup.find("title").text
    print(f"Título da página: {titulo}")

    livros_html = soup.find_all("article", class_="product_pod")
    print(f"Quantidade de livros encontrados: {len(livros_html)}")
    logging.info(f"Total de livros extraídos da página: {len(livros_html)}")

    dados_extraidos = []

    logging.info("Iniciando loop de extração de títulos e preços")
    for livro in livros_html:
        titulo_livro = livro.h3.a["title"]
        preco_livro = livro.find("p", class_="price_color").text
        dados_extraidos.append(
            {
                "Titulo": titulo_livro,
                "Preco": limpar_preco(preco_livro)
            }
        )

    logging.info(f"Extração concluída com sucesso. Total de dicionários: {len(dados_extraidos)}")
    print(f"Extração concluída com sucesso. Dados extraídos: {dados_extraidos}")
    return dados_extraidos

def salvar_csv(livros: List[Dict[str, Any]]) -> None:
    """
    FASE 5 - Assessment

    Essa função recebe a lista de dicionários com os títulos e preços dos livros
    e salva esses dados em um arquivo CSV

    """
    try:
        logging.info("Iniciando processo de salvar os dados em um arquivo CSV")
        nome: str = "relatorio_livros.csv"
        pasta = os.path.dirname(os.path.abspath(__file__))
        nome_arquivo = os.path.join(pasta, nome)

        relatorio_livros = open(nome_arquivo, mode="w", newline="", encoding="utf-8")
        fieldnames = ["Titulo", "Preco"]
        writer = csv.DictWriter(relatorio_livros, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(livros)
        print("Relatório CSV gerado com sucesso!")
        logging.info("Relatório CSV gerado com sucesso!")
        relatorio_livros.close()
    except IOError as erro:
        print(f"Erro ao criar o arquivo CSV: {erro}")
        logging.error(f"Erro ao criar o arquivo CSV: {erro}")
        return
    ...

def limpar_preco(texto_preco: str) -> float:
    """
    Função auxiliar para limpar o texto do preço, removendo caracteres indesejados
    e convertendo para um formato numérico (float).

    Função apendida em sala de aula.
    """
    preco_limpo = re.sub(r"[^0-9.,]", "", texto_preco)
    preco_limpo = preco_limpo.replace(",", ".")
    try:
        return float(preco_limpo)
    except ValueError:
        logging.error(f"Erro ao converter o preço: {texto_preco}")
        return 0.0
    except Exception as e:
        logging.error(f"Um erro inesperado ocorreu ao limpar o preço: {str(e)}")
    return 0.0

if __name__ == "__main__":
    html = extrair_url(url)
    if html:
        livros_totais = tratamento_html(html, url)
        if len(livros_totais) > 0:
            salvar_csv(livros_totais)
        else:
            print("Nenhum livro encontrado para salvar.")
            logging.warning("Nenhum livro encontrado para salvar.")
            exit()
    else:
        exit()