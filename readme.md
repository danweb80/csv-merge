# CSV Merger Tool

Ferramenta Python para mesclar múltiplos arquivos CSV com controle de duplicatas e tratamento de divergências.

## Funcionalidades

- ✅ Mescla arquivos CSV de um diretório
- ✅ Utiliza arquivo modelo para definir estrutura (headers e dados iniciais)
- ✅ Controle de duplicatas através de coluna ID única
- ✅ Detecção e registro detalhado de divergências
- ✅ Completa dados faltantes automaticamente
- ✅ Saída formatada para fácil análise manual
- ✅ Modo verbose para acompanhamento do processamento

## Requisitos

- Python 3.6 ou superior
- Módulos padrão do Python (nenhuma instalação adicional necessária)

## Instalação

1. Clone ou copie o script `merge_csv.py` para seu diretório local
2. Torne o script executável (opcional):
   ```bash
   chmod +x merge_csv.py
   ```

## Uso

### Sintaxe Básica

```bash
python merge_csv.py <diretorio> -m <arquivo_modelo> [OPÇÕES]
```

### Parâmetros Obrigatórios

| Parâmetro | Descrição |
|-----------|-----------|
| `diretorio` | Diretório contendo os arquivos CSV a serem mesclados |
| `-m, --modelo` | Arquivo modelo com headers e dados iniciais |

### Opções

| Opção | Descrição | Padrão |
|-------|-----------|--------|
| `--id` | Nome da coluna identificadora única (sem duplicatas) | - |
| `-o, --output` | Nome do arquivo de saída | `merged_output.csv` |
| `-v, --verbose` | Mostrar informações detalhadas do processamento | Não ativado |

## Exemplos de Uso

### 1. Mesclagem básica (sem controle de duplicatas)
```bash
python merge_csv.py ./dados -m modelo.csv -o resultado.csv
```
**Resultado:** Concatena todos os arquivos CSV do diretório `./dados` seguindo a estrutura do `modelo.csv`

### 2. Mesclagem com controle de duplicatas
```bash
python merge_csv.py ./dados -m modelo.csv --id codigo -o resultado.csv
```
**Resultado:** Usa a coluna `codigo` como identificador único, evitando duplicatas e completando dados faltantes

### 3. Com modo verbose para debug
```bash
python merge_csv.py ./dados -m modelo.csv --id codigo -o resultado.csv -v
```
**Resultado:** Mostra progresso detalhado do processamento e lista as divergências encontradas

### 4. Especificando diretório diferente
```bash
python merge_csv.py /caminho/completo/dados -m /outro/caminho/modelo.csv --id id_produto
```
**Resultado:** Mescla arquivos do diretório especificado usando modelo de local diferente

## Estrutura dos Arquivos

### Arquivo Modelo
O arquivo modelo define:
- A ordem das colunas no arquivo final
- Os cabeçalhos (nomes das colunas)
- Dados iniciais (prioritários)

Exemplo `modelo.csv`:
```csv
codigo,nome,preco,estoque,fornecedor
001,Produto A,10.50,100,Fornecedor X
002,Produto B,25.00,50,Fornecedor Y
```

### Arquivos de Entrada
Os arquivos no diretório podem ter:
- Todas ou algumas das colunas do modelo
- Dados parciais (serão completados)
- Novos registros (serão adicionados)
- Registros existentes com dados divergentes (serão registrados como divergência)

### Arquivos de Saída

#### 1. Arquivo Mesclado Principal
Nome: especificado com `-o` (padrão: `merged_output.csv`)

Contém:
- Todos os registros únicos (baseados no ID, se fornecido)
- Dados completados quando possível
- Mantém os dados originais em caso de divergência

#### 2. Arquivo de Divergências (se houver)
Nome: `diverg_{nome_arquivo_saida}` (ex: `diverg_resultado.csv`)

Estrutura:
```
divergencia_id,linha_tipo,id_valor,fonte,motivo,colunas_divergentes,...outras colunas...
1,ORIGINAL,001,modelo.csv,Divergência nas colunas: preco,preco,Produto A,10.50,100,Fornecedor X
1,DIVERGENTE,001,estoque.csv:linha_3,Divergência nas colunas: preco,preco,Produto A,12.00,100,Fornecedor X
(linha em branco)
```

## Comportamento do Script

### Sem Coluna ID Especificada
- Todos os registros de todos os arquivos são concatenados
- Não há verificação de duplicatas
- Útil para combinar dados complementares

### Com Coluna ID Especificada
1. **Primeira Ocorrência**: Mantém os dados da primeira vez que o ID aparece
2. **Dados Faltantes**: Completa campos vazios com valores de outras ocorrências
3. **Divergências**: Quando o mesmo ID tem valores diferentes para o mesmo campo:
   - Mantém o valor original no arquivo principal
   - Registra ambas as versões no arquivo de divergências
   - Permite análise manual posterior

### Tratamento de Erros
- **Diretório não encontrado**: Script é interrompido com mensagem de erro
- **Arquivo modelo não encontrado**: Script é interrompido com mensagem de erro
- **Coluna ID não encontrada**: Script é interrompido se a coluna especificada não existir no modelo
- **Arquivos com problemas**: Arquivos individuais com erros são ignorados (com aviso)
- **IDs duplicados no modelo**: Primeira ocorrência é mantida, demais são registradas como divergência

## Exemplo de Fluxo

### Cenário:
- **Modelo**: `modelo.csv` com produtos básicos
- **Arquivo 1**: `precos.csv` com atualização de preços
- **Arquivo 2**: `estoques.csv` com atualização de estoques
- **ID**: `codigo`

### Processamento:
1. Lê dados do modelo
2. Processa `precos.csv`:
   - Atualiza preços para produtos existentes
   - Adiciona novos produtos
   - Registra divergências se preços diferentes
3. Processa `estoques.csv`:
   - Atualiza estoques para produtos existentes
   - Adiciona novos produtos
   - Registra divergências se estoques diferentes
4. Gera arquivo final completo
5. Gera arquivo de divergências (se necessário)

## Dicas de Uso

### Preparação dos Dados
1. **Padronize os headers**: Certifique-se que todos os arquivos usem os mesmos nomes de coluna
2. **Verifique o ID**: A coluna ID deve ter valores únicos em cada arquivo
3. **Limpe os dados**: Remova espaços extras e caracteres especiais

### Análise das Divergências
1. **Ordene o arquivo**: Para facilitar, ordene por `divergencia_id`
2. **Filtre por coluna**: Use planilhas ou ferramentas para filtrar divergências específicas
3. **Revise sistematicamente**: Analise cada divergência para decidir qual valor manter

### Otimização
- **Para muitos arquivos**: Use o modo `-v` para acompanhar o progresso
- **Para arquivos grandes**: Processe em lotes menores se necessário
- **Para atualizações frequentes**: Crie um script wrapper que automatize chamadas regulares

## Limitações

1. **Tamanho de memória**: Arquivos muito grandes podem consumir muita memória
2. **Codificação**: Assume arquivos UTF-8
3. **Separadores**: Assume vírgula como separador
4. **Headers**: Todos os arquivos devem ter headers na primeira linha

## Solução de Problemas

| Problema | Solução |
|----------|---------|
| "Erro: Diretório não encontrado" | Verifique o caminho e use caminhos absolutos se necessário |
| "Erro: Arquivo modelo não encontrado" | Verifique o nome e localização do arquivo modelo |
| "Aviso: Nenhum arquivo CSV encontrado" | Verifique se os arquivos têm extensão .csv |
| Divergências não sendo detectadas | Verifique se a coluna ID está correta e tem valores únicos |
| Dados não sendo completados | Verifique se os nomes das colunas são idênticos em todos os arquivos |

## Contribuição

1. Faça um fork do repositório
2. Crie uma branch para sua feature (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -am 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Crie um Pull Request

## Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo LICENSE para detalhes.

## Autor

Desenvolvido para facilitar a consolidação de dados de múltiplas fontes CSV.

## Histórico de Versões

- **1.0.0** (2024-01-01)
  - Versão inicial com funcionalidades básicas de mesclagem
  - Controle de duplicatas por coluna ID
  - Geração de arquivo de divergências

- **1.1.0** (2024-01-10)
  - Melhoria no registro de divergências (mostra linha original e divergente)
  - Adição de modo verbose
  - Melhorias na formatação da saída