# Gerador de contratos

Aplicativo desktop para demonstrar o preenchimento de contratos de financiamento de caminhões e equipamentos. Recriação em Python e Flet de um projeto desenvolvido na época da Volvo. Os dados e o contrato de exemplo são fictícios. Este projeto de portfólio não é um produto oficial da Volvo, da Mack ou da VCE. Todos dados utilizados nesse sistema estão públicos no site oficial das empresas listadas, nenhuma informação confidencial foi utilizada nesse exemplo.
https://www.volvotrucks.com.br/pt-br/trucks/models.html
https://www.volvoce.com/pt-br/products/

## Teste no Windows

1. Baixe o [código em ZIP](https://github.com/Pedroso7900/gerador-de-contratos/archive/refs/heads/main.zip) e extraia tudo para uma pasta gravável.
2. Para o código do GitHub, instale [Python 3.12 ou 3.13 de 64 bits](https://www.python.org/downloads/windows/) com a opção de adicionar ao PATH. Se recebeu o pacote portátil com a pasta `runtime`, pule esta etapa.
3. Abra **Iniciar.bat** com dois cliques. A versão de código cria um ambiente `.venv` e precisa de internet para instalar as bibliotecas na primeira abertura. A portátil já traz as dependências.
4. Em **Contrato**, clique em **Preencher exemplo**. Role até **Gerar contrato**. Abra o Word, o PDF ou a pasta pelo aviso de conclusão.
5. Confira o **Histórico**. **Reutilizar dados** preenche o formulário para criar uma nova cópia com o modelo ativo e outro identificador.

## Como personalizar

- **Catálogo** começa com exemplos Volvo, Mack e VCE. Cadastre a empresa vendedora e o modelo do bem ou remova um item. A seleção no formulário preenche esses dois campos e permite editá-los. O ano e o chassi ou número de série identificam cada unidade.
- **Modelos** permite escolher um DOCX do computador e a pasta de saída. O app lembra os caminhos. Se mover o arquivo, selecione-o novamente. **Usar exemplo** volta ao [modelo incluído](modelos/Financiamento.docx).
- Faça uma cópia do modelo antes de editar. Use apenas arquivos de confiança. Escreva as chaves no texto, em tabelas, no cabeçalho ou no rodapé. Cada chave precisa ficar em um único parágrafo. A substituição mantém a formatação do início da chave. Chaves desconhecidas bloqueiam a geração.

| Chaves | Conteúdo |
| --- | --- |
| `{{{registro}}}`, `{{{data}}}` | Código automático e data do contrato |
| `{{{comprador}}}`, `{{{representante}}}`, `{{{empresa}}}` | Comprador, representante e vendedora |
| `{{{veiculo}}}`, `{{{ano}}}`, `{{{chassi}}}` | Modelo, ano e identificação do bem |
| `{{{valor}}}`, `{{{juros}}}` | Valor e taxa anual com duas casas decimais. Escreva R$ e % no Word |
| `{{{prazo}}}`, `{{{carencia}}}` | Prazo em anos e meses até o primeiro pagamento |

Exemplo de texto no Word

> A empresa {{{empresa}}} vende o modelo {{{veiculo}}} a {{{comprador}}} pelo valor financiado de R$ {{{valor}}}, com juros anuais de {{{juros}}}%.

O formulário exige os dados completos mesmo quando o modelo usa parte deles. O programa registra os valores informados, sem calcular parcelas ou juros.

## PDF e armazenamento

Com o [LibreOffice](https://pt-br.libreoffice.org/baixe-ja/libreoffice-novo/) instalado na pasta padrão do Windows ou com `soffice` no PATH, o aplicativo converte o DOCX diretamente. Sem ele, o ReportLab gera um PDF simplificado para texto em português e tabelas simples. A paginação, fontes e estilos podem mudar. Use LibreOffice para imagens, links, caixas de texto, numeração automática e layouts complexos. Confira os dois arquivos antes de compartilhar.

O SQLite fica em `%LOCALAPPDATA%\GeradorContratos\contratos.sqlite3` no Windows e em `~/GeradorContratos` nos demais sistemas. A subpasta padrão de saída é `Gerados`. O histórico guarda os dados do formulário e caminhos absolutos. Remover uma entrada mantém os arquivos. Para fazer backup, feche o app e copie o banco, os modelos e os documentos. O banco não tem criptografia própria. Prefira dados fictícios. A versão atual inicia um banco novo e não importa as preferências do protótipo anterior.

## Desenvolvimento

Com Python 3.12 ou 3.13, execute na raiz do projeto no PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\python.exe src/main.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe tools/smoke.py
```

O último comando abre a janela, aciona a demonstração com banco temporário, percorre as abas e fecha. Em macOS ou Linux, use o Python de `.venv/bin`. A interface foi testada no Windows. O script `tools/model.py` recria e sobrescreve o modelo de demonstração.

A interface fica em `src/main.py`, as validações em `contracts.py`, o banco em `storage.py` e os exportadores em `docx_export.py` e `pdf_export.py`.
