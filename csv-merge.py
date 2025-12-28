import argparse
import csv
import os
import sys
from pathlib import Path
from collections import OrderedDict

def main():
    parser = argparse.ArgumentParser(description='Mesclar arquivos CSV com controle de duplicatas')
    parser.add_argument('diretorio', help='Diretório contendo os arquivos CSV')
    parser.add_argument('-m', '--modelo', required=True, help='Arquivo modelo com headers e dados iniciais')
    parser.add_argument('--id', dest='id_coluna', help='Coluna identificadora única (sem duplicatas)')
    parser.add_argument('-o', '--output', default='merged_output.csv', help='Arquivo de saída (padrão: merged_output.csv)')
    parser.add_argument('-v', '--verbose', action='store_true', help='Mostrar informações detalhadas do processamento')
    
    args = parser.parse_args()
    
    # Verificar se diretório existe
    diretorio = Path(args.diretorio)
    if not diretorio.is_dir():
        print(f"Erro: Diretório '{args.diretorio}' não encontrado.")
        sys.exit(1)
    
    # Verificar se arquivo modelo existe
    modelo_path = Path(args.modelo)
    if not modelo_path.is_file():
        print(f"Erro: Arquivo modelo '{args.modelo}' não encontrado.")
        sys.exit(1)
    
    # Ler arquivo modelo
    try:
        with open(modelo_path, 'r', newline='', encoding='utf-8') as f:
            csv_reader = csv.DictReader(f)
            modelo_headers = csv_reader.fieldnames
            
            # Armazenar dados do modelo
            dados_modelo = list(csv_reader)
    except Exception as e:
        print(f"Erro ao ler arquivo modelo: {e}")
        sys.exit(1)
    
    if not modelo_headers:
        print("Erro: Arquivo modelo está vazio ou sem headers.")
        sys.exit(1)
    
    # Verificar se coluna ID existe no modelo (se fornecida)
    if args.id_coluna and args.id_coluna not in modelo_headers:
        print(f"Erro: Coluna '{args.id_coluna}' não encontrada nos headers do modelo.")
        print(f"Headers disponíveis: {', '.join(modelo_headers)}")
        sys.exit(1)
    
    # Preparar estrutura de dados
    merged_data = OrderedDict() if args.id_coluna else []
    divergencias = []
    
    # Processar dados do modelo primeiro
    if args.id_coluna:
        for linha in dados_modelo:
            id_valor = linha[args.id_coluna]
            if id_valor in merged_data:
                if args.verbose:
                    print(f"Aviso: ID duplicado '{id_valor}' encontrado no modelo.")
                # Adicionar à lista de divergências
                divergencias.append({
                    'id': id_valor,
                    'fonte_original': 'modelo (primeira ocorrência)',
                    'fonte_divergente': 'modelo (segunda ocorrência)',
                    'linha_original': merged_data[id_valor],
                    'linha_divergente': linha,
                    'motivo': 'Duplicata no modelo',
                    'colunas_divergentes': list(set(merged_data[id_valor].keys()) & set(linha.keys()))
                })
            else:
                merged_data[id_valor] = linha
    else:
        merged_data.extend(dados_modelo)
    
    # Processar arquivos CSV no diretório
    arquivos_csv = list(diretorio.glob('*.csv'))
    
    # Remover arquivo modelo da lista se estiver no mesmo diretório
    arquivos_csv = [f for f in arquivos_csv if f != modelo_path]
    
    if not arquivos_csv:
        print(f"Aviso: Nenhum arquivo CSV encontrado no diretório '{diretorio}'")
    
    for arquivo in arquivos_csv:
        if arquivo.name == args.output or arquivo.name.startswith('diverg_'):
            continue
        
        if args.verbose:
            print(f"Processando arquivo: {arquivo.name}")
        
        try:
            with open(arquivo, 'r', newline='', encoding='utf-8') as f:
                csv_reader = csv.DictReader(f)
                
                # Verificar headers
                if not csv_reader.fieldnames:
                    print(f"Aviso: Arquivo '{arquivo.name}' está vazio ou sem headers. Ignorando.")
                    continue
                
                for linha_num, linha in enumerate(csv_reader, start=2):  # start=2 para contar header
                    # Criar dicionário com valores padrão
                    linha_processada = {header: '' for header in modelo_headers}
                    
                    # Preencher com valores do arquivo
                    for header in csv_reader.fieldnames:
                        if header in modelo_headers:
                            linha_processada[header] = linha[header]
                    
                    if args.id_coluna:
                        # Verificar se a coluna ID existe neste arquivo
                        if args.id_coluna not in linha:
                            print(f"Aviso: Coluna ID '{args.id_coluna}' não encontrada na linha {linha_num} do arquivo '{arquivo.name}'. Ignorando linha.")
                            continue
                        
                        id_valor = linha_processada[args.id_coluna]
                        
                        if not id_valor:  # ID vazio
                            print(f"Aviso: ID vazio na linha {linha_num} do arquivo '{arquivo.name}'. Ignorando linha.")
                            continue
                        
                        if id_valor in merged_data:
                            # Verificar se há divergência de dados
                            dados_existentes = merged_data[id_valor]
                            divergencia_encontrada = False
                            colunas_divergentes = []
                            
                            for header in modelo_headers:
                                if header != args.id_coluna:
                                    valor_existente = dados_existentes.get(header, '')
                                    valor_novo = linha_processada.get(header, '')
                                    
                                    # Se ambos têm valores e são diferentes
                                    if valor_existente and valor_novo and valor_existente != valor_novo:
                                        divergencia_encontrada = True
                                        colunas_divergentes.append(header)
                            
                            if divergencia_encontrada:
                                # Adicionar à lista de divergências com detalhes
                                divergencias.append({
                                    'id': id_valor,
                                    'fonte_original': 'merged_data',
                                    'fonte_divergente': f'{arquivo.name}:linha_{linha_num}',
                                    'linha_original': dict(dados_existentes),  # Cópia dos dados existentes
                                    'linha_divergente': dict(linha_processada),  # Cópia da nova linha
                                    'motivo': f'Divergência nas colunas: {", ".join(colunas_divergentes)}',
                                    'colunas_divergentes': colunas_divergentes,
                                    'detalhes_divergencias': {
                                        col: {
                                            'original': dados_existentes.get(col, ''),
                                            'novo': linha_processada.get(col, '')
                                        }
                                        for col in colunas_divergentes
                                    }
                                })
                                
                                if args.verbose:
                                    print(f"  Divergência encontrada para ID '{id_valor}' nas colunas: {', '.join(colunas_divergentes)}")
                            else:
                                # Completar dados faltantes
                                dados_atualizados = False
                                for header in modelo_headers:
                                    if header != args.id_coluna:
                                        valor_existente = dados_existentes.get(header, '')
                                        valor_novo = linha_processada.get(header, '')
                                        
                                        # Se o existente está vazio e o novo tem valor, atualizar
                                        if not valor_existente and valor_novo:
                                            dados_existentes[header] = valor_novo
                                            dados_atualizados = True
                                
                                if args.verbose and dados_atualizados:
                                    print(f"  Dados complementados para ID '{id_valor}'")
                        else:
                            # Adicionar nova linha
                            merged_data[id_valor] = linha_processada
                            if args.verbose:
                                print(f"  Novo ID adicionado: '{id_valor}'")
                    else:
                        # Sem coluna ID, apenas adicionar a linha
                        merged_data.append(linha_processada)
                        
        except Exception as e:
            print(f"Erro ao processar arquivo '{arquivo.name}': {e}")
            continue
    
    # Escrever arquivo de saída
    try:
        with open(args.output, 'w', newline='', encoding='utf-8') as f:
            csv_writer = csv.DictWriter(f, fieldnames=modelo_headers)
            csv_writer.writeheader()
            
            if args.id_coluna:
                for linha in merged_data.values():
                    csv_writer.writerow(linha)
            else:
                for linha in merged_data:
                    csv_writer.writerow(linha)
        
        print(f"✓ Arquivo mesclado salvo como: {args.output}")
        print(f"  Total de registros: {len(merged_data) if not args.id_coluna else len(merged_data)}")
        
    except Exception as e:
        print(f"✗ Erro ao escrever arquivo de saída: {e}")
        sys.exit(1)
    
    # Escrever arquivo de divergências se houver
    if divergencias:
        diverg_file = f"diverg_{args.output}"
        try:
            with open(diverg_file, 'w', newline='', encoding='utf-8') as f:
                # Headers para o arquivo de divergências
                diverg_headers = [
                    'divergencia_id', 'linha_tipo', 'id_valor', 'fonte', 
                    'motivo', 'colunas_divergentes'
                ] + modelo_headers
                
                csv_writer = csv.DictWriter(f, fieldnames=diverg_headers)
                csv_writer.writeheader()
                
                for idx, diverg in enumerate(divergencias, start=1):
                    # Escrever linha ORIGINAL
                    linha_diverg_original = {
                        'divergencia_id': idx,
                        'linha_tipo': 'ORIGINAL',
                        'id_valor': diverg['id'],
                        'fonte': diverg['fonte_original'],
                        'motivo': diverg['motivo'],
                        'colunas_divergentes': ', '.join(diverg.get('colunas_divergentes', []))
                    }
                    # Adicionar os dados da linha original
                    for header in modelo_headers:
                        linha_diverg_original[header] = diverg['linha_original'].get(header, '')
                    csv_writer.writerow(linha_diverg_original)
                    
                    # Escrever linha DIVERGENTE
                    linha_diverg_nova = {
                        'divergencia_id': idx,
                        'linha_tipo': 'DIVERGENTE',
                        'id_valor': diverg['id'],
                        'fonte': diverg['fonte_divergente'],
                        'motivo': diverg['motivo'],
                        'colunas_divergentes': ', '.join(diverg.get('colunas_divergentes', []))
                    }
                    # Adicionar os dados da linha divergente
                    for header in modelo_headers:
                        linha_diverg_nova[header] = diverg['linha_divergente'].get(header, '')
                    csv_writer.writerow(linha_diverg_nova)
                    
                    # Escrever linha em BRANCO para separar os pares (opcional)
                    csv_writer.writerow({})
            
            print(f"✓ Arquivo de divergências salvo como: {diverg_file}")
            print(f"  Total de divergências registradas: {len(divergencias)}")
            
            # Se verbose, mostrar resumo das divergências
            if args.verbose and divergencias:
                print("\nResumo das divergências encontradas:")
                for idx, diverg in enumerate(divergencias, start=1):
                    print(f"  {idx}. ID: {diverg['id']} - {diverg['motivo']}")
                    if 'detalhes_divergencias' in diverg:
                        for col, valores in diverg['detalhes_divergencias'].items():
                            print(f"     - {col}: '{valores['original']}' ≠ '{valores['novo']}'")
            
        except Exception as e:
            print(f"✗ Erro ao escrever arquivo de divergências: {e}")
    else:
        print("✓ Nenhuma divergência encontrada.")

if __name__ == '__main__':
    main()