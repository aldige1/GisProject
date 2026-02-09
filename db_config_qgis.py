"""
Configuração e Conexão com Base de Dados PostgreSQL via QGIS API
Sistema DUAT - Integração com SiGIT v4.2
VERSÃO FINAL - Sistema Inteligente de Cache com Atualização Automática
"""

from qgis.core import (
    QgsDataSourceUri, 
    QgsVectorLayer, 
    QgsProject,
    QgsFeatureRequest
)
from qgis.PyQt.QtCore import QVariant
from datetime import datetime, timedelta

class DatabaseConfig:
    """Configurações de conexão com PostgreSQL"""
    
    HOST = 'localhost'
    PORT = '5432'
    DATABASE = 'gciepv5'
    USER = 'postgres'
    PASSWORD = 'Delohacker1'
    
    # Configurações de cache
    CACHE_DURATION_MINUTES = 30  # Cache expira após 30 minutos
    FORCE_REFRESH_ON_STARTUP = False  # Se True, sempre atualiza ao iniciar
    
    @classmethod
    def get_uri(cls, schema='public', table=None, geom_column='geom', key_column='id'):
        """Retorna QgsDataSourceUri configurado"""
        uri = QgsDataSourceUri()
        uri.setConnection(cls.HOST, cls.PORT, cls.DATABASE, cls.USER, cls.PASSWORD)
        
        if table:
            uri.setDataSource(schema, table, geom_column if geom_column else None, "", key_column)
        
        return uri
    
    @classmethod
    def get_connection_string(cls):
        """Retorna string de conexão"""
        return f"host={cls.HOST} port={cls.PORT} dbname={cls.DATABASE} user={cls.USER} password={cls.PASSWORD}"


class DatabaseHelper:
    """Helper para operações na base de dados via QGIS"""
    
    @staticmethod
    def get_enum_values_from_postgres(enum_type):
        """
        Busca valores de ENUM diretamente do PostgreSQL
        SEM CACHE - sempre busca dados atuais
        
        Args:
            enum_type: Nome do ENUM (ex: 'genero', 'estado_civil')
        
        Returns:
            Lista de valores do ENUM ordenados
        """
        try:
            uri = DatabaseConfig.get_uri()
            uri.setDataSource('', '', None, '', '')
            uri.setSql(f"""
                SELECT enumlabel::text as valor
                FROM pg_enum 
                JOIN pg_type ON pg_enum.enumtypid = pg_type.oid 
                WHERE pg_type.typname = '{enum_type}'
                ORDER BY enumsortorder
            """)
            
            temp_layer = QgsVectorLayer(uri.uri(), 'temp_enum', 'postgres')
            
            if not temp_layer.isValid():
                print(f"Aviso: Não foi possível consultar ENUM {enum_type}")
                return []
            
            valores = []
            for feature in temp_layer.getFeatures():
                valor = feature['valor']
                if valor:
                    valores.append(str(valor))
            
            return valores
            
        except Exception as e:
            print(f"Erro ao buscar ENUM {enum_type}: {str(e)}")
            return []
    
    @staticmethod
    def get_enum_values_from_layer(enum_type):
        """
        Método principal - USA CACHE INTELIGENTE
        
        Args:
            enum_type: Nome do ENUM
        
        Returns:
            Lista de valores do ENUM
        """
        # Delega para EnumCache que gerencia tempo de vida
        return EnumCache.get(enum_type)
    
    @staticmethod
    def carregar_camada_bd(tabela, geom_column='geom', where_clause='', nome_camada=None):
        """Carrega uma camada do PostgreSQL no QGIS"""
        try:
            uri = DatabaseConfig.get_uri('public', tabela, geom_column, 'id')
            
            if where_clause:
                uri.setSql(where_clause)
            
            if not nome_camada:
                nome_camada = tabela
            
            layer = QgsVectorLayer(uri.uri(), nome_camada, 'postgres')
            
            if layer.isValid():
                return layer
            else:
                print(f"Erro: Camada {tabela} não é válida")
                return None
                
        except Exception as e:
            print(f"Erro ao carregar camada {tabela}: {str(e)}")
            return None
    
    @staticmethod
    def buscar_titular(criterio, valor):
        """Busca titular por nome ou NUIT"""
        try:
            layer = DatabaseHelper.carregar_camada_bd('titulares', geom_column=None)
            
            if not layer:
                return []
            
            features = []
            
            if criterio == 'nome':
                request = QgsFeatureRequest()
                request.setFilterExpression(f"lower(nome_completo) LIKE lower('%{valor}%')")
                features = list(layer.getFeatures(request))[:20]
                
            elif criterio == 'nuit':
                request = QgsFeatureRequest()
                request.setFilterExpression(f"nuit = '{valor}'")
                features = list(layer.getFeatures(request))
            
            return features
            
        except Exception as e:
            print(f"Erro ao buscar titular: {str(e)}")
            return []
    
    @staticmethod
    def inserir_titular(layer_titulares, dados):
        """Insere novo titular"""
        try:
            from qgis.core import QgsFeature
            
            if not layer_titulares.isEditable():
                layer_titulares.startEditing()
            
            feat = QgsFeature(layer_titulares.fields())
            
            field_map = {
                'tipo': dados.get('tipo', 'Singular'),
                'nome_completo': dados.get('nome_completo'),
                'genero': dados.get('genero'),
                'data_nascimento': dados.get('data_nascimento'),
                'estado_civil': dados.get('estado_civil'),
                'nacionalidade': dados.get('nacionalidade', 'Moçambique'),
                'nuit': dados.get('nuit'),
                'bi_passaporte': dados.get('bi_passaporte'),
                'telemovel_principal': dados.get('telemovel_principal'),
                'telemovel_alternativo': dados.get('telemovel_alternativo'),
                'email': dados.get('email'),
                'endereco_residencia': dados.get('endereco_residencia'),
                'observacoes': dados.get('observacoes')
            }
            
            for field_name, value in field_map.items():
                idx = feat.fieldNameIndex(field_name)
                if idx >= 0 and value is not None:
                    feat.setAttribute(idx, value)
            
            success, added_features = layer_titulares.dataProvider().addFeatures([feat])
            
            if success and added_features:
                layer_titulares.commitChanges()
                return added_features[0].id()
            else:
                layer_titulares.rollBack()
                return None
                
        except Exception as e:
            print(f"Erro ao inserir titular: {str(e)}")
            if layer_titulares.isEditable():
                layer_titulares.rollBack()
            return None
    
    @staticmethod
    def get_geo_data(tabela, id_parent=None, parent_field=None):
        """Busca dados de tabelas geográficas"""
        try:
            layer = DatabaseHelper.carregar_camada_bd(tabela, geom_column=None)
            
            if not layer:
                return []
            
            request = QgsFeatureRequest()
            
            if id_parent and parent_field:
                request.setFilterExpression(f"{parent_field} = {id_parent}")
            
            results = []
            for feat in layer.getFeatures(request):
                results.append({
                    'id': feat['id'],
                    'nome': feat['nome']
                })
            
            return sorted(results, key=lambda x: x['nome'])
            
        except Exception as e:
            print(f"Erro ao buscar dados de {tabela}: {str(e)}")
            return []
    
    @staticmethod
    def verificar_conexao():
        """Testa a conexão com a base de dados"""
        try:
            layer = DatabaseHelper.carregar_camada_bd('geo_paises', geom_column=None)
            
            if layer and layer.isValid():
                count = layer.featureCount()
                return True, f"Conexão OK! {count} países encontrados"
            else:
                return False, "Erro: Não foi possível conectar à base de dados"
                
        except Exception as e:
            return False, f"Erro: {str(e)}"


class EnumCache:
    """
    Sistema Inteligente de Cache com Expiração Automática
    
    ESTRATÉGIAS DE ATUALIZAÇÃO:
    1. Expiração por Tempo (padrão: 30 min)
    2. Atualização Manual (refresh)
    3. Atualização ao Iniciar Sessão
    4. Modo Sem Cache (always_fresh=True)
    """
    
    _cache = {}
    _timestamps = {}  # Guarda quando cada ENUM foi cacheado
    
    @classmethod
    def get(cls, enum_name, always_fresh=False):
        """
        Retorna valores de ENUM com cache inteligente
        
        Args:
            enum_name: Nome do ENUM
            always_fresh: Se True, sempre busca do PostgreSQL (sem cache)
        
        Returns:
            Lista de valores do ENUM
        """
        # Modo sempre atualizado (sem cache)
        if always_fresh:
            return DatabaseHelper.get_enum_values_from_postgres(enum_name)
        
        # Verificar se cache existe e está válido
        if cls._is_cache_valid(enum_name):
            # Cache válido - retornar valor cacheado
            return cls._cache.get(enum_name, [])
        else:
            # Cache expirado ou não existe - buscar do PostgreSQL
            return cls._refresh_enum(enum_name)
    
    @classmethod
    def _is_cache_valid(cls, enum_name):
        """
        Verifica se o cache está válido (não expirou)
        
        Returns:
            True se cache existe e não expirou, False caso contrário
        """
        # Se não está cacheado, inválido
        if enum_name not in cls._cache:
            return False
        
        # Se não tem timestamp, inválido
        if enum_name not in cls._timestamps:
            return False
        
        # Calcular tempo decorrido
        cached_time = cls._timestamps[enum_name]
        now = datetime.now()
        elapsed = now - cached_time
        
        # Verificar se expirou (padrão: 30 minutos)
        max_age = timedelta(minutes=DatabaseConfig.CACHE_DURATION_MINUTES)
        
        return elapsed < max_age
    
    @classmethod
    def _refresh_enum(cls, enum_name):
        """
        Atualiza um ENUM específico do PostgreSQL
        
        Returns:
            Lista de valores do ENUM
        """
        print(f"♻️  Atualizando cache de '{enum_name}' do PostgreSQL...")
        
        # Buscar do PostgreSQL
        valores = DatabaseHelper.get_enum_values_from_postgres(enum_name)
        
        # Atualizar cache
        cls._cache[enum_name] = valores
        cls._timestamps[enum_name] = datetime.now()
        
        print(f"✓ Cache de '{enum_name}' atualizado ({len(valores)} valores)")
        
        return valores
    
    @classmethod
    def refresh(cls, enum_name=None):
        """
        Força atualização do cache
        
        Args:
            enum_name: Nome do ENUM (None = atualizar todos)
        """
        if enum_name:
            # Atualizar um ENUM específico
            return cls._refresh_enum(enum_name)
        else:
            # Atualizar todos os ENUMs cacheados
            print("♻️  Atualizando todos os ENUMs...")
            updated = []
            for enum_name in list(cls._cache.keys()):
                cls._refresh_enum(enum_name)
                updated.append(enum_name)
            print(f"✓ {len(updated)} ENUMs atualizados")
            return updated
    
    @classmethod
    def clear(cls):
        """Limpa todo o cache"""
        print("🗑️  Limpando cache de ENUMs...")
        cls._cache = {}
        cls._timestamps = {}
        print("✓ Cache limpo")
    
    @classmethod
    def info(cls):
        """
        Retorna informações sobre o estado do cache
        
        Returns:
            Dicionário com informações
        """
        info = {
            'total_cached': len(cls._cache),
            'enums': []
        }
        
        now = datetime.now()
        
        for enum_name in cls._cache.keys():
            cached_time = cls._timestamps.get(enum_name)
            
            if cached_time:
                age = now - cached_time
                minutes_old = int(age.total_seconds() / 60)
                is_valid = cls._is_cache_valid(enum_name)
                
                info['enums'].append({
                    'name': enum_name,
                    'values_count': len(cls._cache[enum_name]),
                    'age_minutes': minutes_old,
                    'is_valid': is_valid,
                    'cached_at': cached_time.strftime('%Y-%m-%d %H:%M:%S')
                })
        
        return info
    
    @classmethod
    def print_info(cls):
        """Imprime informações formatadas sobre o cache"""
        info = cls.info()
        
        print("=" * 70)
        print(f"CACHE DE ENUMs - Status")
        print("=" * 70)
        print(f"Total de ENUMs cacheados: {info['total_cached']}")
        print(f"Duração do cache: {DatabaseConfig.CACHE_DURATION_MINUTES} minutos")
        print()
        
        if info['enums']:
            for enum_info in info['enums']:
                status = "✓ VÁLIDO" if enum_info['is_valid'] else "✗ EXPIRADO"
                print(f"{enum_info['name']}:")
                print(f"  Status: {status}")
                print(f"  Valores: {enum_info['values_count']}")
                print(f"  Idade: {enum_info['age_minutes']} minutos")
                print(f"  Cacheado em: {enum_info['cached_at']}")
                print()
        else:
            print("Nenhum ENUM cacheado ainda")
        
        print("=" * 70)
    
    @classmethod
    def auto_refresh_expired(cls):
        """
        Atualiza automaticamente todos os ENUMs expirados
        Útil para chamar periodicamente
        """
        expired = []
        
        for enum_name in list(cls._cache.keys()):
            if not cls._is_cache_valid(enum_name):
                expired.append(enum_name)
        
        if expired:
            print(f"♻️  {len(expired)} ENUMs expirados, atualizando...")
            for enum_name in expired:
                cls._refresh_enum(enum_name)
        
        return expired


class GeoDataCache:
    """Cache para dados geográficos"""
    
    _cache = {}
    
    @classmethod
    def get_provincias(cls):
        """Retorna lista de províncias"""
        if 'provincias' not in cls._cache:
            cls._cache['provincias'] = DatabaseHelper.get_geo_data('geo_provincias')
        return cls._cache['provincias']
    
    @classmethod
    def get_municipios(cls, id_provincia=None):
        """Retorna lista de municípios"""
        key = f'municipios_{id_provincia}' if id_provincia else 'municipios'
        
        if key not in cls._cache:
            cls._cache[key] = DatabaseHelper.get_geo_data(
                'geo_municipios', 
                id_provincia, 
                'id_provincia' if id_provincia else None
            )
        return cls._cache[key]
    
    @classmethod
    def get_postos(cls, id_municipio=None):
        """Retorna lista de postos administrativos"""
        key = f'postos_{id_municipio}' if id_municipio else 'postos'
        
        if key not in cls._cache:
            cls._cache[key] = DatabaseHelper.get_geo_data(
                'geo_postos_admin', 
                id_municipio, 
                'id_municipio' if id_municipio else None
            )
        return cls._cache[key]
    
    @classmethod
    def get_bairros(cls, id_posto=None):
        """Retorna lista de bairros"""
        key = f'bairros_{id_posto}' if id_posto else 'bairros'
        
        if key not in cls._cache:
            cls._cache[key] = DatabaseHelper.get_geo_data(
                'geo_bairros', 
                id_posto, 
                'id_posto' if id_posto else None
            )
        return cls._cache[key]
    
    @classmethod
    def get_quarteiroes(cls, id_bairro=None):
        """Retorna lista de quarteirões"""
        key = f'quarteiroes_{id_bairro}' if id_bairro else 'quarteiroes'
        
        if key not in cls._cache:
            cls._cache[key] = DatabaseHelper.get_geo_data(
                'geo_quarteiroes', 
                id_bairro, 
                'id_bairro' if id_bairro else None
            )
        return cls._cache[key]
    
    @classmethod
    def refresh(cls, tipo=None):
        """
        Atualiza cache de dados geográficos
        
        Args:
            tipo: 'provincias', 'municipios', 'bairros', etc (None = todos)
        """
        if tipo:
            # Limpar apenas um tipo
            keys_to_remove = [k for k in cls._cache.keys() if k.startswith(tipo)]
            for key in keys_to_remove:
                del cls._cache[key]
        else:
            # Limpar tudo
            cls._cache = {}
    
    @classmethod
    def clear(cls):
        """Limpa o cache"""
        cls._cache = {}
