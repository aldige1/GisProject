# MODIFICAÇÕES NECESSÁRIAS NO CÓDIGO DO PLUGIN
═══════════════════════════════════════════════════════════════════════

Este documento lista todas as modificações que precisam ser feitas nos 
arquivos do plugin para integrar com o PostgreSQL.

═══════════════════════════════════════════════════════════════════════

## 📄 ARQUIVO: duat_plugin.py

### Adicionar import do módulo de conexão:

```python
# No topo do arquivo, após os outros imports:
from .db_config_qgis import DatabaseHelper, DatabaseConfig

# No método __init__:
def __init__(self, iface):
    self.iface = iface
    self.plugin_dir = os.path.dirname(__file__)
    self.gestor = None
    self.actions = []
    self.menu = '&Sistema DUAT Completo'
    self.toolbar = self.iface.addToolBar('Sistema DUAT')
    self.toolbar.setObjectName('SistemaDUAT')
    
    # ⭐ ADICIONAR: Testar conexão PostgreSQL na inicialização
    self.testar_conexao_bd()

# ⭐ ADICIONAR: Método para testar conexão
def testar_conexao_bd(self):
    """Testa conexão com PostgreSQL na inicialização"""
    try:
        success, message = DatabaseHelper.verificar_conexao()
        if success:
            print("✓ Sistema DUAT: Conexão PostgreSQL OK")
        else:
            print(f"⚠ Sistema DUAT: {message}")
    except Exception as e:
        print(f"⚠ Sistema DUAT: Erro ao testar conexão: {str(e)}")
```

═══════════════════════════════════════════════════════════════════════

## 📄 ARQUIVO: duat_sistema.py

### MODIFICAÇÃO 1: Adicionar imports

```python
# No topo do arquivo, após imports existentes:
from .db_config_qgis import (
    DatabaseHelper, 
    DatabaseConfig,
    GeoDataCache
)
```

### MODIFICAÇÃO 2: Classe GestorProcessosDUAT

Substituir o método `inicializar_sistema()` para usar PostgreSQL:

```python
def inicializar_sistema(self):
    """Inicializa sistema conectando ao PostgreSQL"""
    try:
        # Testar conexão
        success, message = DatabaseHelper.verificar_conexao()
        if not success:
            raise Exception(f"Erro de conexão: {message}")
        
        # Carregar camadas do PostgreSQL
        self.layer_parcelas = DatabaseHelper.carregar_camada_bd(
            'parcelas', 
            geom_column='geom',
            nome_camada='Parcelas_DUAT'
        )
        
        self.layer_processos = DatabaseHelper.carregar_camada_bd(
            'processos_duat',
            geom_column=None,
            nome_camada='Processos_DUAT'
        )
        
        self.layer_titulares = DatabaseHelper.carregar_camada_bd(
            'titulares',
            geom_column=None,
            nome_camada='Titulares_DUAT'
        )
        
        self.layer_titularidade = DatabaseHelper.carregar_camada_bd(
            'titularidade',
            geom_column=None,
            nome_camada='Titularidade'
        )
        
        self.layer_fracoes = DatabaseHelper.carregar_camada_bd(
            'fracoes',
            geom_column=None,
            nome_camada='Frações'
        )
        
        self.layer_caracterizacao = DatabaseHelper.carregar_camada_bd(
            'caracterizacao_urbanistica',
            geom_column=None,
            nome_camada='Caracterização'
        )
        
        # Adicionar camadas ao projeto
        QgsProject.instance().addMapLayer(self.layer_parcelas)
        QgsProject.instance().addMapLayer(self.layer_processos)
        QgsProject.instance().addMapLayer(self.layer_titulares)
        QgsProject.instance().addMapLayer(self.layer_titularidade)
        QgsProject.instance().addMapLayer(self.layer_fracoes)
        QgsProject.instance().addMapLayer(self.layer_caracterizacao)
        
        print("✓ Sistema DUAT inicializado com sucesso")
        print(f"✓ {self.layer_parcelas.featureCount()} parcelas carregadas")
        print(f"✓ {self.layer_titulares.featureCount()} titulares carregados")
        
    except Exception as e:
        raise Exception(f"Erro ao inicializar sistema: {str(e)}")
```

### MODIFICAÇÃO 3: Classe FormularioDUATCompleto

#### 3.1. Modificar método `_setup_localizacao_ui()`:

Substituir o carregamento de camadas locais por busca no PostgreSQL:

```python
def _setup_localizacao_ui(self):
    """Inicializa combos de localização usando PostgreSQL"""
    try:
        # Carregar províncias
        provincias = GeoDataCache.get_provincias()
        self.combo_provincia = QComboBox()
        self.combo_provincia.addItem("-- Selecione --", None)
        for prov in provincias:
            self.combo_provincia.addItem(prov['nome'], prov['id'])
        
        # Conectar sinal para carregar municípios
        self.combo_provincia.currentIndexChanged.connect(
            self._on_provincia_changed
        )
        
        # Inicializar outros combos vazios
        self.combo_municipio = QComboBox()
        self.combo_municipio.addItem("-- Selecione província primeiro --", None)
        
        self.combo_posto = QComboBox()
        self.combo_posto.addItem("-- Selecione município primeiro --", None)
        
        self.combo_bairro = QComboBox()
        self.combo_bairro.addItem("-- Selecione posto primeiro --", None)
        
        self.combo_quarteirao = QComboBox()
        self.combo_quarteirao.addItem("-- Selecione bairro primeiro --", None)
        
    except Exception as e:
        print(f"Erro ao configurar localização: {str(e)}")

def _on_provincia_changed(self, index):
    """Carrega municípios quando província é selecionada"""
    id_provincia = self.combo_provincia.currentData()
    
    if id_provincia:
        municipios = GeoDataCache.get_municipios(id_provincia)
        
        self.combo_municipio.clear()
        self.combo_municipio.addItem("-- Selecione --", None)
        
        for mun in municipios:
            self.combo_municipio.addItem(mun['nome'], mun['id'])
        
        # Conectar sinal
        self.combo_municipio.currentIndexChanged.connect(
            self._on_municipio_changed
        )

def _on_municipio_changed(self, index):
    """Carrega postos quando município é selecionado"""
    id_municipio = self.combo_municipio.currentData()
    
    if id_municipio:
        postos = GeoDataCache.get_postos(id_municipio)
        
        self.combo_posto.clear()
        self.combo_posto.addItem("-- Selecione --", None)
        
        for posto in postos:
            self.combo_posto.addItem(posto['nome'], posto['id'])
        
        self.combo_posto.currentIndexChanged.connect(
            self._on_posto_changed
        )

def _on_posto_changed(self, index):
    """Carrega bairros quando posto é selecionado"""
    id_posto = self.combo_posto.currentData()
    
    if id_posto:
        bairros = GeoDataCache.get_bairros(id_posto)
        
        self.combo_bairro.clear()
        self.combo_bairro.addItem("-- Selecione --", None)
        
        for bairro in bairros:
            self.combo_bairro.addItem(bairro['nome'], bairro['id'])
        
        self.combo_bairro.currentIndexChanged.connect(
            self._on_bairro_changed
        )

def _on_bairro_changed(self, index):
    """Carrega quarteirões quando bairro é selecionado"""
    id_bairro = self.combo_bairro.currentData()
    
    if id_bairro:
        quarteiroes = GeoDataCache.get_quarteiroes(id_bairro)
        
        self.combo_quarteirao.clear()
        self.combo_quarteirao.addItem("-- Selecione --", None)
        
        for quart in quarteiroes:
            self.combo_quarteirao.addItem(quart['nome'], quart['id'])
```

#### 3.2. Modificar combos de ENUMs:

Substituir valores hardcoded por busca no PostgreSQL:

```python
# No método criar_aba_titularidade():

# ANTES:
self.combo_genero = QComboBox()
self.combo_genero.addItems(['Masculino', 'Feminino', 'N/A'])

# DEPOIS:
self.combo_genero = QComboBox()
generos = DatabaseHelper.get_enum_values_from_layer('genero')
self.combo_genero.addItems(generos)

# ANTES:
self.combo_estado_civil = QComboBox()
self.combo_estado_civil.addItems([
    'Solteiro(a)', 'Casado(a)', 'Divorciado(a)', 'Viúvo(a)', 'União de Facto'
])

# DEPOIS:
self.combo_estado_civil = QComboBox()
estados_civis = DatabaseHelper.get_enum_values_from_layer('estado_civil')
self.combo_estado_civil.addItems(estados_civis)

# No método criar_aba_caracterizacao():

# ANTES:
self.combo_uso_terra = QComboBox()
self.combo_uso_terra.addItems([
    '🏠 Habitacional', '🏢 Comercial', '⚙️ Industrial', '🌾 Agrícola'
])

# DEPOIS:
self.combo_uso_terra = QComboBox()
usos = DatabaseHelper.get_enum_values_from_layer('uso_terra')
# Adicionar ícones aos valores
icones_uso = {
    'Habitacional': '🏠',
    'Comercial': '🏢',
    'Serviços': '🏥',
    'Industrial': '⚙️',
    'Misto': '🏘️',
    'Equipamento Social': '🏛️',
    'Reserva': '🌳',
    'Agrícola': '🌾'
}
for uso in usos:
    icone = icones_uso.get(uso, '📍')
    self.combo_uso_terra.addItem(f"{icone} {uso}", uso)

# Aplicar mesma lógica para:
# - combo_tipo_construcao → 'material_construcao'
# - combo_estado_conservacao → 'estado_conservacao'
# - combo_agua → 'fonte_agua'
# - combo_saneamento → 'saneamento'
# - combo_forma_aquisicao → 'forma_aquisicao'
```

#### 3.3. Modificar busca de titulares:

```python
def buscar_titulares(self):
    """Busca titulares no PostgreSQL"""
    criterio = self.combo_busca_titular.currentText()
    valor = self.input_busca_titular.text().strip()
    
    if not valor:
        QMessageBox.warning(self, "Aviso", "Digite um valor para buscar")
        return
    
    # Mapear critério
    criterio_map = {
        'Nome': 'nome',
        'NUIT': 'nuit'
    }
    
    criterio_bd = criterio_map.get(criterio, 'nome')
    
    # Buscar no PostgreSQL
    resultados = DatabaseHelper.buscar_titular(criterio_bd, valor)
    
    # Limpar lista
    self.lista_resultados_titulares.clear()
    
    if not resultados:
        item = QListWidgetItem("❌ Nenhum titular encontrado")
        item.setForeground(QColor('#95a5a6'))
        self.lista_resultados_titulares.addItem(item)
        return
    
    # Mostrar resultados
    for feat in resultados:
        nome = feat['nome_completo']
        nuit = feat['nuit'] or 'Sem NUIT'
        tel = feat['telemovel_principal'] or 'Sem telefone'
        
        item = QListWidgetItem(f"👤 {nome}\n    NUIT: {nuit} | Tel: {tel}")
        item.setData(Qt.UserRole, feat.id())  # Guardar ID da feature
        self.lista_resultados_titulares.addItem(item)
    
    # Mostrar contagem
    info = QListWidgetItem(f"✓ {len(resultados)} titular(es) encontrado(s)")
    info.setForeground(QColor('#27ae60'))
    self.lista_resultados_titulares.insertItem(0, info)
```

#### 3.4. Modificar inserção de novo titular:

```python
def criar_novo_titular(self):
    """Cria novo titular no PostgreSQL"""
    # Validar campos
    nome = self.input_nome_novo.text().strip()
    if not nome:
        QMessageBox.warning(self, "Aviso", "Nome é obrigatório")
        return
    
    # Preparar dados
    dados_titular = {
        'tipo': 'Singular',
        'nome_completo': nome,
        'genero': self.combo_genero.currentText(),
        'data_nascimento': self.input_data_nasc.date().toPyDate(),
        'estado_civil': self.combo_estado_civil.currentText(),
        'nacionalidade': self.input_nacionalidade.text().strip() or 'Moçambique',
        'nuit': self.input_nuit_novo.text().strip(),
        'bi_passaporte': self.input_bi.text().strip(),
        'telemovel_principal': self.input_tel1.text().strip(),
        'telemovel_alternativo': self.input_tel2.text().strip(),
        'email': self.input_email.text().strip(),
        'endereco_residencia': self.input_endereco_titular.toPlainText().strip(),
        'observacoes': None
    }
    
    # Inserir no PostgreSQL
    id_novo = DatabaseHelper.inserir_titular(
        self.gestor.layer_titulares,
        dados_titular
    )
    
    if id_novo:
        QMessageBox.information(
            self,
            "Sucesso",
            f"✓ Titular criado com sucesso!\n\nID: {id_novo}"
        )
        
        # Limpar formulário
        self.limpar_form_novo_titular()
        
        # Atualizar camada
        self.gestor.layer_titulares.reload()
    else:
        QMessageBox.critical(
            self,
            "Erro",
            "❌ Erro ao criar titular.\nVerifique os logs."
        )
```

═══════════════════════════════════════════════════════════════════════

## 📄 RESUMO DAS MUDANÇAS

### Arquivos Novos:
1. ✨ `db_config_qgis.py` - Módulo de conexão PostgreSQL
2. ✨ `test_connection.py` - Script de teste
3. ✨ `INTEGRACAO_POSTGRESQL.md` - Documentação

### Arquivos Modificados:
1. 📝 `duat_plugin.py` - Adicionar teste de conexão
2. 📝 `duat_sistema.py` - Substituir camadas locais por PostgreSQL
3. 📝 `metadata.txt` - Atualizar versão para 2.1

### Benefícios:
- ✅ Dados persistentes no PostgreSQL
- ✅ Compartilhamento multi-usuário
- ✅ Validações da base de dados
- ✅ Auditoria automática (schema historico)
- ✅ ENUMs centralizados
- ✅ Dados geográficos em cascata
- ✅ Performance otimizada com índices
- ✅ Backup e recuperação facilitados

═══════════════════════════════════════════════════════════════════════

## 🔄 MIGRAÇÃO DE DADOS EXISTENTES

Se já tem dados em shapefiles/geopackages:

### Opção 1: Via QGIS (Interface Gráfica)
1. Abrir camada shapefile no QGIS
2. Right-click → Export → Save Features As...
3. Format: PostgreSQL
4. Connection: GCIEPV5
5. Schema: public
6. Table: [nome_tabela]
7. ☑ Append to existing table (se tabela existe)
8. OK

### Opção 2: Via Command Line (ogr2ogr)
```bash
ogr2ogr -f PostgreSQL \
  "PG:host=localhost port=5432 dbname=gciepv5 user=postgres password=Delohacker1" \
  parcelas.shp \
  -nln parcelas \
  -append \
  -t_srs EPSG:32737
```

═══════════════════════════════════════════════════════════════════════

## ✅ PRÓXIMOS PASSOS

1. [ ] Copiar arquivos novos para pasta do plugin
2. [ ] Aplicar modificações em duat_sistema.py
3. [ ] Testar conexão com test_connection.py
4. [ ] Reiniciar QGIS
5. [ ] Ativar plugin
6. [ ] Iniciar Sistema DUAT
7. [ ] Testar criação de parcela
8. [ ] Testar busca de titulares
9. [ ] Testar guardar dados
10. [ ] Verificar dados no PostgreSQL

═══════════════════════════════════════════════════════════════════════

💡 **IMPORTANTE:** 

Mantenha backups regulares da base de dados:
```bash
pg_dump -U postgres -F c -b -v -f "backup_gciepv5_$(date +%Y%m%d).backup" gciepv5
```

═══════════════════════════════════════════════════════════════════════
