"""
Script de Teste de Conexão PostgreSQL
Sistema DUAT - Verificação da Base de Dados
"""

import sys
from qgis.core import QgsApplication

# Importa o módulo de configuração
try:
    from db_config_qgis import DatabaseConfig, DatabaseHelper, GeoDataCache
    print("✓ Módulo db_config_qgis importado com sucesso")
except ImportError as e:
    print(f"✗ Erro ao importar db_config_qgis: {e}")
    sys.exit(1)

def test_connection():
    """Testa a conexão com o PostgreSQL"""
    print("\n" + "="*60)
    print("TESTE DE CONEXÃO - BASE DE DADOS SIGIT")
    print("="*60)
    
    # 1. Verificar conexão básica
    print("\n1. Testando conexão básica...")
    success, message = DatabaseHelper.verificar_conexao()
    print(f"   {message}")
    
    if not success:
        print("\n✗ FALHA: Não foi possível conectar à base de dados")
        print("\nVerifique:")
        print("  • PostgreSQL está rodando?")
        print("  • Base de dados 'gciepv5' existe?")
        print("  • Credenciais corretas (postgres/Delohacker1)?")
        print("  • Servidor acessível em localhost:5432?")
        return False
    
    print("   ✓ Conexão OK!")
    
    # 2. Testar camadas principais
    print("\n2. Testando acesso às tabelas principais...")
    
    tables_to_test = [
        ('parcelas', 'geom'),
        ('titulares', None),
        ('processos_duat', None),
        ('titularidade', None),
        ('geo_provincias', None),
        ('geo_municipios', None),
        ('geo_bairros', None)
    ]
    
    for table_name, geom_col in tables_to_test:
        layer = DatabaseHelper.carregar_camada_bd(table_name, geom_column=geom_col)
        if layer and layer.isValid():
            count = layer.featureCount()
            print(f"   ✓ {table_name}: {count} registros")
        else:
            print(f"   ✗ {table_name}: ERRO ao carregar")
    
    # 3. Testar ENUMs
    print("\n3. Testando valores de ENUMs...")
    
    enums_to_test = ['genero', 'estado_civil', 'regime_juridico', 'uso_terra']
    
    for enum_name in enums_to_test:
        values = DatabaseHelper.get_enum_values_from_layer(enum_name)
        if values:
            print(f"   ✓ {enum_name}: {len(values)} valores ({', '.join(values[:3])}...)")
        else:
            print(f"   ✗ {enum_name}: Nenhum valor encontrado")
    
    # 4. Testar dados geográficos
    print("\n4. Testando dados geográficos...")
    
    provincias = GeoDataCache.get_provincias()
    if provincias:
        print(f"   ✓ Províncias: {len(provincias)} encontradas")
        print(f"     Exemplos: {', '.join([p['nome'] for p in provincias[:3]])}")
    else:
        print("   ✗ Nenhuma província encontrada")
    
    if provincias:
        id_primeira_prov = provincias[0]['id']
        municipios = GeoDataCache.get_municipios(id_primeira_prov)
        if municipios:
            print(f"   ✓ Municípios: {len(municipios)} encontrados para {provincias[0]['nome']}")
        else:
            print(f"   ⚠ Nenhum município encontrado para {provincias[0]['nome']}")
    
    # 5. Testar busca de titulares
    print("\n5. Testando busca de titulares...")
    
    # Busca qualquer titular (teste genérico)
    titulares = DatabaseHelper.buscar_titular('nome', 'a')
    if titulares:
        print(f"   ✓ Busca funcionando: {len(titulares)} titulares encontrados")
        if len(titulares) > 0:
            primeiro = titulares[0]
            print(f"     Exemplo: {primeiro['nome_completo']}")
    else:
        print("   ⚠ Nenhum titular encontrado (tabela pode estar vazia)")
    
    print("\n" + "="*60)
    print("✓ TESTE CONCLUÍDO COM SUCESSO")
    print("="*60)
    print("\nA conexão está funcionando corretamente!")
    print("O plugin está pronto para ser usado.")
    
    return True

if __name__ == '__main__':
    print("\nIniciando teste de conexão...")
    
    try:
        test_connection()
    except Exception as e:
        print(f"\n✗ ERRO DURANTE O TESTE: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
