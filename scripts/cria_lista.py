import re


class Main:

  def __init__(self, arquivo_entrada, arquivo_saida):
    self.arquivo_entrada = arquivo_entrada
    self.arquivo_saida = arquivo_saida
    # Compila a expressão regular na inicialização da classe
    self.padrao = re.compile(r"\[(.*?)\]")

  def extrair_texto(self):
    try:
      with (
          open(self.arquivo_entrada, "r", encoding="utf-8") as f_in,
          open(self.arquivo_saida, "w", encoding="utf-8") as f_out,
      ):
        for linha in f_in:
          correspondencia = self.padrao.search(linha)
          if correspondencia:
            f_out.write(correspondencia.group(1) + "\n")

      print(f"Sucesso! Dados salvos em '{self.arquivo_saida}'.")

    except FileNotFoundError:
      print(f"Erro: O arquivo '{self.arquivo_entrada}' não foi encontrado.")

  @staticmethod
  def run():
    # Define os caminhos dos arquivos e executa o processo
    app = Main("../documentos/smb_prelist.txt", "../documentos/users_smb.txt")
    app.extrair_texto()


# Ponto de entrada oficial do script em Python
if __name__ == "__main__":
  Main.run()
